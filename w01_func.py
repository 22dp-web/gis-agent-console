import csv
def count_cat(rows):
    category_count = {}
    for row in rows:
        cat = row['类别']
        if cat in category_count:
            category_count[cat] += 1
        else:
            category_count[cat] = 1
    return category_count
if __name__ == "__main__":
    file_path = "data/poi.csv"
    with open(file_path, mode='r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        rows = list(reader)
        result_dict = count_cat(rows)

        print("---类别计算结果 (两列展示) ---")
        for key, value in result_dict.items():
            print(f"类别: {key:<10} 数量:{value}")