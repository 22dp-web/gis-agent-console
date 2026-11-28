import csv

all_data = []
with open('eval/geo_eval.csv', mode='r', encoding='utf-8') as f:
    reader = csv.DictReader(f)
    for row in reader:
        all_data.append(row)

with open('eval/geo_gold.csv', mode='w', newline='', encoding='utf-8') as f:
    writer = csv.writer(f)
    writer.writerow(["地名", "lon", "lat"])
    for row in all_data:
        writer.writerow([row['地名'], row['经度'], row['纬度']])

print(f"✅ 已将 {len(all_data)} 条高德真实结果转为金标准！")