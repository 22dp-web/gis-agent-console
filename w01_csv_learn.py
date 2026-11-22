import csv
file_path = "data/poi.csv"
with open(file_path, mode='r', encoding='utf-8') as f:
    reader = csv.DictReader(f)
    rows = list(reader)
    print("--- 前5行数据 ---")
    for row in rows[:5]:
        print(row)
    print(f"\n--- 总行数 ---")
    print(len(rows))