import geopandas as gpd

gpd = gpd.read_file('data/chengdu.geojson')
print(f"原始坐标系(CRS): {gpd.crs}")

gpd_meters = gpd.to_crs(32648)
area_sq_meters = gpd_meters.area
area_aq_km = area_sq_meters / 1e6

print(f"\n--- 面积测算报告 ---")
print(f"成都市总面积:{area_aq_km[0]:.2f}平方公里")