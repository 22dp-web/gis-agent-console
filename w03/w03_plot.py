# -*- coding: utf-8 -*-
"""
W3：画成都边界图
优先读 parquet，读不到就降级读 geojson。

修复的原 BUG：
    gpd.read_GeoDataFrame(pq.read_table(...).to_pandas())   ← geopandas 没有这个方法
真实异常是 AttributeError，但被 except 吞掉后打印成了「环境 DLL 缺失」，
把排查方向带偏了。现在 except 里打印真实异常。
"""

import os
import sys
import time

# 没激活环境时 pyogrio 找不到 GDAL 数据目录，会刷 warning；用 sys.prefix 反推
for _var, _sub in (("GDAL_DATA", ("Library", "share", "gdal")),
                   ("PROJ_LIB", ("Library", "share", "proj"))):
    if not os.environ.get(_var):
        _p = os.path.join(sys.prefix, *_sub)
        if os.path.isdir(_p):
            os.environ[_var] = _p

import geopandas as gpd
import matplotlib.pyplot as plt

plt.rcParams["font.sans-serif"] = ["SimHei"]
plt.rcParams["axes.unicode_minus"] = False

parquet_path = "data/chengdu.parquet"
geojson_path = "data/chengdu.geojson"

print("--- 开始读取数据 ---")
gdf = None

start_time = time.perf_counter()
try:
    print("尝试读取高速 Parquet 文件...")
    gdf = gpd.read_parquet(parquet_path)      # 正确写法就一行
    print("Parquet 读取成功！耗时: %.4f 秒（%d 行）"
          % (time.perf_counter() - start_time, len(gdf)))
except Exception as e:
    # 关键：打印真实异常，绝不自己猜原因
    print("Parquet 读取失败：%s: %s" % (type(e).__name__, e))
    print("准备降级读取 GeoJSON...")
    start_time = time.perf_counter()
    gdf = gpd.read_file(geojson_path, engine="pyogrio")
    print("GeoJSON 读取成功！耗时: %.4f 秒" % (time.perf_counter() - start_time))

if gdf is None:
    print("两种格式都读取失败，程序退出。")
    sys.exit(1)

print("\n正在绘制成都市边界图...")
fig, ax = plt.subplots(figsize=(10, 10))
gdf.plot(ax=ax, color="lightblue", edgecolor="black")
plt.title("成都市行政区划边界", fontsize=20)
plt.grid(True, linestyle="--", alpha=0.5)
plt.tight_layout()

output_path = "data/chengdu_plot.png"
plt.savefig(output_path, dpi=300)
print("画图完成！图片已保存至: %s" % output_path)
