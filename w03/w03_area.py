# -*- coding: utf-8 -*-
"""
W3：算成都总面积
修复点：原来用 gpd 同时当模块名和变量名（gpd = gpd.read_file(...)），
      后面 gpd.to_crs() 能跑纯属「方法名恰好一样」的巧合，再加一行模块调用就会崩。
"""

import os
import sys

for _var, _sub in (("GDAL_DATA", ("Library", "share", "gdal")),
                   ("PROJ_LIB", ("Library", "share", "proj"))):
    if not os.environ.get(_var):
        _p = os.path.join(sys.prefix, *_sub)
        if os.path.isdir(_p):
            os.environ[_var] = _p

import geopandas as gpd

gdf = gpd.read_file("data/chengdu.geojson", engine="pyogrio")
print("原始坐标系(CRS): %s" % gdf.crs.to_string())

# 4326 算面积出来是平方度，必须先投到等面积/等距投影；32648 = UTM 48N，成都适用
gdf_meters = gdf.to_crs(32648)
area_km2 = gdf_meters.area / 1e6

print("\n--- 面积测算报告 ---")
print("成都市总面积: %.2f 平方公里" % area_km2.sum())

# 附一句自查：成都实际约 1.43 万 km²，数量级不对就说明投影选错了
if not (10000 < area_km2.sum() < 20000):
    print("注意：结果超出 1.0~2.0 万 km² 的合理区间，检查投影是否正确")
