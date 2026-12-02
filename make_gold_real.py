import csv

base_places = []
with open('data/poi.csv', mode='r', encoding='utf-8') as f:
    reader = csv.DictReader(f)
    for row in reader:
        base_places.append(row['地名'])

suffixes = ["","地铁站","公交站","停车场","1号","2号","东门","西门","南门","北门"]
addresses = set()

for p in base_places:
    for s in suffixes:
        addresses.add(p + s)
        if len(addresses) >= 200:
            break
    if len(addresses) >= 200:
        break

import os
os.makedirs('eval', exist_ok=True)

with open('eval/gold_to_check.txt', mode='w', encoding='utf-8', newline='') as f:
    for addr in addresses:
        f.write(addr + '\n')

print("✅ 生成完毕！请去 eval/gold_to_check.txt 里查看这 200 条待核对地址。")