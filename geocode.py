import requests
import os
import time
import csv
from dotenv import load_dotenv

load_dotenv()
AMAP_KEY = os.getenv("AMAP_KEY")

def geocode_one(addr):
    url = f"https://restapi.amap.com/v3/geocode/geo?address={addr}&city=成都&key={AMAP_KEY}"
 
    try:
        response = requests.get(url, timeout=5)
        data = response.json()
        if data['status'] == '1' and len(data['geocodes']) > 0:
            location = data['geocodes'][0]['location']
            lng, lat = location.split(',')
            print(f"√ 成功: {addr} => 经纬度: {lng}, {lat}")
            return lng, lat
        else:
            raise Exception(f"查询无结果，高德提示:{data.get('info', '未知')}")

    except Exception as e:
        print(f"× 失败: {addr} -> 错误: {e}")
        return None, None
    
if __name__ == "__main__":
    addresses = ["天府广场", "锦里", "宽窄巷子", "春熙路", "武侯祠", "杜甫草堂", "成都博物馆", "成都东站", "双流国际机场", "人民公园","12345"]

    success_count = 0

    print("--- 开始批量查询 ---")

    with open("data/geocode_results.csv", mode='w', newline='', encoding='utf-8') as f_csv,\
            open("error.log", mode='w', encoding='utf-8') as f_log:

        writer = csv.writer(f_csv)
        writer.writerow(["地名", "经度", "纬度","crs"])
    
        for addr in addresses:
            lng, lat = geocode_one(addr)

            if lng and lat:
                writer.writerow([addr, lng, lat,"GCJ-02"])
                success_count += 1
            else:
                f_log.write(f"地名：{addr} | 状态：查询失败\n")

            time.sleep(0.3) 

print(f"\n批量查询完成！总计查询 {len(addresses)} 个地址，成功获取 {success_count} 个经纬度。")
