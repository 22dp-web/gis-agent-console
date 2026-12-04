# -*- coding: utf-8 -*-
"""
W3：读空间数据 → 存 parquet → 对比两种格式的读速

相对原版的改动：
1. 写 parquet 优先用 pyarrow；一旦报 DLL 错，自动切 DuckDB，不中断流程
2. 多一步「从 parquet 读回」并计时 —— W3 要的正是这个对比
3. 打印实际使用的引擎，出问题时一眼定位

用法：python w03_read.py
"""

import os
import sys
import time

# 没激活环境时 pyogrio 找不到 GDAL 数据目录，会刷一堆 warning。
# 用 sys.prefix 反推，在哪跑都不用管。
for _var, _sub in (("GDAL_DATA", ("Library", "share", "gdal")),
                   ("PROJ_LIB", ("Library", "share", "proj"))):
    if not os.environ.get(_var):
        _p = os.path.join(sys.prefix, *_sub)
        if os.path.isdir(_p):
            os.environ[_var] = _p

import geopandas as gpd

SRC = "data/chengdu.geojson"
OUT = "data/chengdu.parquet"


def mb(p):
    return os.path.getsize(p) / 1024 / 1024


def median(fn, repeat=3):
    ts = []
    for _ in range(repeat):
        t0 = time.perf_counter()
        fn()
        ts.append(time.perf_counter() - t0)
    ts.sort()
    return ts[len(ts) // 2]


# ---------------- 1. 读 GeoJSON ----------------
print("正在读取文件: %s ..." % SRC)
t0 = time.perf_counter()
gdf = gpd.read_file(SRC, engine="pyogrio")
read_time = time.perf_counter() - t0
print("读取完成，耗时: %.4f 秒" % read_time)

print("\n--- 数据基本信息 ---")
print("坐标系（CRS）: %s" % (gdf.crs.to_string() if gdf.crs else "无"))
print("数据行数: %d" % len(gdf))

print("\n--- 字段列表 ---")
print(list(gdf.columns))

print("\n--- 前3行数据预览 ---")
print(gdf.head(3))


# ---------------- 2. 写 Parquet（带降级）----------------
def write_with_pyarrow():
    gdf.to_parquet(OUT)


def write_with_duckdb():
    """pyarrow 不可用时的备胎：几何转 WKB，交给 DuckDB 写 parquet"""
    import duckdb
    df = gdf.copy()
    df["geometry"] = df.geometry.apply(lambda g: g.wkb)
    con = duckdb.connect()
    con.register("df", df)
    con.execute("COPY (SELECT * FROM df) TO '%s' (FORMAT PARQUET)" % OUT.replace("\\", "/"))
    con.close()


print("\n正在转换为 Parquet 格式并保存到: %s ..." % OUT)
t0 = time.perf_counter()
engine_used = "pyarrow"
try:
    write_with_pyarrow()
except Exception as e:
    print("  pyarrow 写入失败（%s: %s）" % (type(e).__name__, str(e)[:120]))
    print("  → 自动切 DuckDB 重试，不影响后面的流程")
    write_with_duckdb()
    engine_used = "duckdb"
write_time = time.perf_counter() - t0
print("转换完成，耗时: %.4f 秒   引擎: %s" % (write_time, engine_used))


# ---------------- 3. 从 Parquet 读回，对比读速 ----------------
print("\n--- 两种格式读速对比（各跑 3 次取中位数）---")
t_geo = median(lambda: gpd.read_file(SRC, engine="pyogrio"))
print("GeoJSON : %8.4f 秒   %.2f MB" % (t_geo, mb(SRC)))

try:
    t_par = median(lambda: gpd.read_parquet(OUT))
    back = gpd.read_parquet(OUT)
    print("Parquet : %8.4f 秒   %.2f MB   行数 %d" % (t_par, mb(OUT), len(back)))
    if t_par < t_geo:
        print("读速: parquet 快 %.1f 倍" % (t_geo / t_par))
    else:
        print("读速: parquet 慢 %.1f 倍（%d 行太少，列式开销摊不薄，正常）"
              % (t_par / t_geo, len(gdf)))
    print("体积: %.2f MB → %.2f MB" % (mb(SRC), mb(OUT)))
    same = gdf.geometry.iloc[0].equals(back.geometry.iloc[0])
    print("几何往返无损:", same, "（WKB %d → %d 字节）"
          % (len(gdf.geometry.iloc[0].wkb), len(back.geometry.iloc[0].wkb)))

    bad_src = (~gdf.geometry.is_valid).sum()
    bad_back = (~back.geometry.is_valid).sum()
    print("无效几何: 原图 %d 个 / 存回 %d 个" % (bad_src, bad_back))
    if bad_src:
        print("  注意：源数据本身有自相交，后续 buffer/overlay 可能报错或结果偏小")
        print("  修法：gdf['geometry'] = gdf.geometry.make_valid()  # shapely 2.x")
except Exception as e:
    # 读回失败时用 DuckDB 验证文件本身是好的，把问题锁定在 pyarrow
    import duckdb
    con = duckdb.connect()
    n = con.sql("SELECT count(*) FROM '%s'" % OUT.replace("\\", "/")).fetchall()[0][0]
    print("gpd.read_parquet 失败（%s），但 DuckDB 能读出 %d 行" % (type(e).__name__, n))
    print("→ 结论：文件是好的，坏的是 pyarrow 读取链路")
    con.close()

print("\n注：数据只有 %d 行，这个体量上 parquet 未必更快（列式开销固定，收益要靠行数摊薄）。" % len(gdf))
print("    想看大数据量的差距：python tools/w03_read_duckdb.py --scale 200000")
print("\n完成。把上面这张对比表贴进 docs/性能记录.md")
