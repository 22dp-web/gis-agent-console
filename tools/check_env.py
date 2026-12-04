# -*- coding: utf-8 -*-
"""
环境自检 —— 出问题时先跑这个，它会告诉你「到底用的哪个 Python」。
用法：  python tools/check_env.py
"""

import sys
import os
import platform
import importlib
import traceback

LINE = "=" * 62

print(LINE)
print("解释器 :", sys.executable)
print("版本   :", sys.version.replace("\n", " "))
print("平台   :", platform.platform())
print(LINE)

for k in ("CONDA_PREFIX", "CONDA_DEFAULT_ENV", "GDAL_DATA", "PROJ_LIB"):
    print("%-18s %s" % (k + ":", os.environ.get(k, "(未设置)")))

print("-" * 62)
print("%-10s %-10s %s" % ("模块", "状态", "版本 / 报错"))
print("-" * 62)

MODS = ["numpy", "pandas", "geopandas", "shapely", "pyproj",
        "pyogrio", "fiona", "pyarrow", "duckdb"]

bad = []
for m in MODS:
    try:
        mod = importlib.import_module(m)
        ver = getattr(mod, "__version__", "?")
        print("%-10s %-10s %s" % (m, "OK", ver))
    except Exception as e:
        bad.append(m)
        print("%-10s %-10s %s: %s" % (m, "FAIL", type(e).__name__, str(e)[:140]))
        # 只打印最后两行栈，够定位是哪个 DLL
        for line in traceback.format_exc().strip().splitlines()[-2:]:
            print("%-22s %s" % ("", line.strip()))

print("-" * 62)

# 关键判断
if "pyarrow" in bad:
    print("结论：这台解释器 import pyarrow 失败 —— 这正是 to_parquet 报 DLL 的原因。")
    print("     根治办法（二选一）：")
    print("       1) 换成 gis 环境的 python 跑（D:\\Miniforge3\\envs\\gis\\python.exe）")
    print("       2) 用 duckdb 链路，彻底不依赖 pyarrow：python tools/w03_read_duckdb.py")
elif bad:
    print("结论：以下模块有问题 ->", "、".join(bad))
else:
    print("结论：核心模块全部可用。若仍报错，问题不在环境，贴完整报错再看。")

print(LINE)
