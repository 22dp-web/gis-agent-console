import csv
file_path = "data/poi.csv"
total_rows = 0
with open(file_path, mode='r',encoding='utf-8') as f:
    reader = csv.DictReader(f)
    rows = list(reader)
    print("\n--- 开始筛选景点类 ---")
    spot_count = 0
    for row in rows:
        if row['类别'] == '景点':
            print(f"发现景点:{row['地名']},坐标:{row['lng']},{row['lat']}")
            spot_count += 1
    print(f"\n景点类总数：{spot_count}")
