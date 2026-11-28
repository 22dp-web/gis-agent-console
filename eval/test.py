import csv
import math

def haversine(lon1, lat1, lon2, lat2):
    lon1, lat1, lon2, lat2 = map(math.radians, [float(lon1), float(lat1), float(lon2), float(lat2)])
    dlon = lon2 - lon1
    dlat = lat2 - lat1
    a = math.sin(dlat/2)**2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon/2)**2
    c = 2 * math.asin(math.sqrt(a))
    return c * 6371000

def evaluate():
    gold_data = {}
    with open('eval/geo_gold.csv', mode='r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            gold_data[row['地名']] = (row['lon'], row['lat'])

    eval_results = []
    with open('eval/geo_eval.csv', mode='r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            addr = row['地名']
            if addr in gold_data:
                gold_lon, gold_lat = gold_data[addr]
                amap_lon, amap_lat = row['经度'], row['纬度']
                dist = haversine(gold_lon, gold_lat, amap_lon, amap_lat)
                eval_results.append(dist)

    if not eval_results:
        print("没有匹配数据")
        return

    total = len(eval_results)
    hits = sum(1 for d in eval_results if d < 100)
    hit_rate = (hits / total) * 100

    eval_results.sort()
    median = eval_results[total // 2]

    print(f"共比对 {total} 条")
    print(f"命中率: {hit_rate:.2f}%")
    print(f"中位数: {median:.2f} 米")

if __name__ == "__main__":
    evaluate()