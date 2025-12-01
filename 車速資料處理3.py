import csv
import pandas as pd
import io

# === 檔案設定 ===
input_file = "freeway1.csv"    # 原始檔案
output_file = "freeway2.csv"   # 最終輸出檔案

# === 第一階段：初步篩選 ===
buffer = io.StringIO()  # 暫存在記憶體中
writer = csv.writer(buffer)

count_total = 0
count_keep = 0

with open(input_file, "r", encoding="utf-8") as infile:
    reader = csv.reader(infile)
    for row in reader:
        if len(row) < 5:
            continue  # 跳過欄位不足的行
        count_total += 1

        col2, col3 = row[1].strip(), row[2].strip()
        last_col = row[-1].strip()

        # 條件：最後一欄不為0 且 第二、三欄都以01F開頭
        if last_col != "0" and col2.startswith("01F") and col3.startswith("01F"):
            writer.writerow(row)
            count_keep += 1

print(f"✅ 初步篩選完成：保留 {count_keep} 筆，移除 {count_total - count_keep} 筆")

# === 第二階段：方向一致性檢查 ===
buffer.seek(0)
df = pd.read_csv(buffer, header=None)

# 取第二、三欄的方向字母（S 或 N）
df['from_dir'] = df[1].str[-1]
df['to_dir'] = df[2].str[-1]

# 保留正確方向：S→S 或 N→N
correct = df[((df['from_dir'] == 'S') & (df['to_dir'] == 'S')) |
             ((df['from_dir'] == 'N') & (df['to_dir'] == 'N'))]

print("✅ 保留正確方向的筆數：", len(correct))
print("📉 移除異常筆數：", len(df) - len(correct))

# 移除臨時欄位後輸出最終檔案
correct = correct.drop(columns=['from_dir', 'to_dir'])
correct.to_csv(output_file, index=False, header=False, encoding="utf-8")

print(f"🎯 全部清理完成，最終輸出檔案：{output_file}")
