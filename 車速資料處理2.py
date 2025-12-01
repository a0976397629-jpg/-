import pandas as pd
import glob
import os

folder_path = r'C:\Users\student\Desktop\專題\每日時速資料'
csv_files = glob.glob(os.path.join(folder_path, '*.csv'))

merged_df = pd.DataFrame()

for file in csv_files:
    # 不使用欄位名稱
    df = pd.read_csv(file, header=None)
    merged_df = pd.concat([merged_df, df], ignore_index=True)

# 輸出合併後的 CSV
merged_df.to_csv(os.path.join(folder_path, 'freeway1.csv'), index=False, header=False)

print(f"共合併 {len(csv_files)} 個 CSV 檔案。")