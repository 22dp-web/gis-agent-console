import geopandas as gpd
import matplotlib.pyplot as plt
import time

plt.rcParams['font.sans-serif'] = ['SimHei']
plt.rcParams['axes.unicode_minus'] = False

parquet_path = "data/chengdu.parquet"
geojson_path = "data/chengdu.geojson"

gdf = None

print("--- 开始读取数据 ---")
start_time = time.time()

try:
    print("尝试读取高速 Parquet 文件...")
    gdf = gpd.read_file(parquet_path)
    print(f"✅ Parquet 读取成功！耗时: {time.time() - start_time:.4f} 秒")
except Exception as e:
    print(f"❌ Parquet 读取失败 (环境 DLL 缺失)，准备降级读取 GeoJSON...")
    
    start_time = time.time()
    gdf = gpd.read_file(geojson_path)
    print(f"✅ GeoJSON 读取成功！耗时: {time.time() - start_time:.4f} 秒")

if gdf is None:
    print("❌ 两种格式都读取失败，程序退出。")
    exit()

print("\n正在绘制成都市边界图...")
fig, ax = plt.subplots(figsize=(10, 10))
gdf.plot(ax=ax, color='lightblue', edgecolor='black')
plt.title("成都市行政区划边界", fontsize=20)
plt.grid(True, linestyle='--', alpha=0.5)
plt.tight_layout()

output_path = "data/chengdu_plot.png"
plt.savefig(output_path, dpi=300)
print(f"✅ 画图完成！图片已保存至: {output_path}")