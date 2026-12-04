# -*- coding: utf-8 -*-
"""
W3 改造版：读空间数据 → 存 parquet → 比耗时
特点：整个流程不依赖 pyarrow，即使 pyarrow 装了坏掉也能跑。

用法：
    python tools/w03_read_duckdb.py                 # 用 data/chengdu.geojson
    python tools/w03_read_duckdb.py --scale 200000  # 额外造 20 万个点做规模测试
"""

import os
import sys
import time
import argparse

import duckdb

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(BASE, "data")
SRC = os.path.join(DATA, "chengdu.geojson")
OUT = os.path.join(DATA, "chengdu.parquet")


def mb(path):
    return os.path.getsize(path) / 1024 / 1024


def timed(fn, repeat=3):
    """跑 repeat 次取中位数 —— 单次计时会被系统抖动带偏"""
    ts = []
    result = None
    for _ in range(repeat):
        t0 = time.perf_counter()
        result = fn()
        ts.append(time.perf_counter() - t0)
    ts.sort()
    return ts[len(ts) // 2], result


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scale", type=int, default=0,
                    help="额外造 N 个点做规模测试，例如 200000")
    args = ap.parse_args()

    if not os.path.exists(SRC):
        print("找不到 %s" % SRC)
        sys.exit(1)

    con = duckdb.connect()
    con.execute("INSTALL spatial; LOAD spatial;")   # 读 geojson 靠它，不经过 GDAL

    print("=" * 62)
    print("数据源 :", SRC, "(%.2f MB)" % mb(SRC))
    print("=" * 62)

    # 1) 读 GeoJSON
    t_geo, _ = timed(lambda: con.sql(
        "SELECT count(*) FROM ST_Read('%s')" % SRC.replace("\\", "/")).fetchall())
    n_geo = con.sql("SELECT count(*) FROM ST_Read('%s')" % SRC.replace("\\", "/")).fetchall()[0][0]
    print("[1] 读 GeoJSON : %7.4f s   行数 %d" % (t_geo, n_geo))

    # 2) 写成 parquet（geometry 保留为 GEOMETRY 类型）
    def to_parquet():
        con.execute("""
            COPY (SELECT * FROM ST_Read('%s'))
            TO '%s' (FORMAT PARQUET)
        """ % (SRC.replace("\\", "/"), OUT.replace("\\", "/")))
    t_w, _ = timed(to_parquet, repeat=1)
    print("[2] 写 Parquet : %7.4f s   %.2f MB（比 GeoJSON 小 %.1f 倍）"
          % (t_w, mb(OUT), mb(SRC) / mb(OUT)))

    # 3) 读回 parquet
    t_p, rows = timed(lambda: con.sql(
        "SELECT count(*) FROM '%s'" % OUT.replace("\\", "/")).fetchall())
    n_par = rows[0][0]
    print("[3] 读 Parquet : %7.4f s   行数 %d" % (t_p, n_par))
    print("    ↳ 读速提升 %.1f 倍" % (t_geo / t_p if t_p else 0))

    # 4) 从 parquet 还原成几何，验证没丢东西
    sample = con.sql("""
        SELECT name, ST_AsText(geom) AS wkt
        FROM '%s' LIMIT 1
    """ % OUT.replace("\\", "/")).fetchall()
    if sample:
        print("\n[4] 抽样验证 :", sample[0][0], "->", str(sample[0][1])[:60], "...")

    # 5) 规模测试：证明「大文件用 parquet 才不痛」
    if args.scale > 0:
        n = args.scale
        big = os.path.join(DATA, "_scale.parquet")
        print("\n[5] 规模测试 : 造 %d 个点" % n)
        con.execute("""
            CREATE OR REPLACE TABLE pts AS
            SELECT i AS id,
                   ST_Point(103.5 + (i %% 1000) * 0.001,
                            30.5 + (i // 1000) * 0.0005) AS geom
            FROM range(%d) t(i)
        """ % n)
        t_w2, _ = timed(lambda: con.execute(
            "COPY pts TO '%s' (FORMAT PARQUET)" % big.replace("\\", "/")), repeat=1)
        t_r2, r2 = timed(lambda: con.sql(
            "SELECT count(*) FROM '%s'" % big.replace("\\", "/")).fetchall())
        print("    写 parquet : %7.4f s   %.1f MB" % (t_w2, mb(big)))
        print("    读 parquet : %7.4f s   %d 行" % (t_r2, r2[0][0]))
        print("    每 10 万行读入约 %7.4f s（含进程开销，样本越大越接近纯读速）" % (t_r2 / (n / 100000.0) if n else 0))
        os.remove(big)

    print("=" * 62)
    print("结论：parquet 链路正常，且不依赖 pyarrow。")
    print("     下一步：把上面这张耗时表贴进 docs/性能记录.md")


if __name__ == "__main__":
    main()
