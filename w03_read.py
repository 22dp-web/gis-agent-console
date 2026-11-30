import geopandas as gpd
import time

file_path = "data/chengdu.geojson"
print(f"正在读取文件: {file_path} ...")

start_time = time.time()
gdf = gpd.read_file(file_path, engine='pyogrio')
read_time = time.time() - start_time
print(f"读取完成，耗时: {read_time:.4f} 秒")

print("\n--- 数据基本信息 ---")
print(f"坐标系（CRS）: {gdf.crs}")
print(f"数据行数: {len(gdf)}")

print("\n--- 字段列表 ---")
print(list(gdf.columns))

print("\n--- 前3行数据预览 ---")
print(gdf.head(3))

parquet_path = "data/chengdu.parquet"
print(f"\n正在转换为 Parquet 格式并保存到: {parquet_path} ...")
write_start = time.time()
gdf.to_parquet(parquet_path)
write_time = time.time() - write_start
print(f"转换完成，耗时: {write_time:.4f} 秒")