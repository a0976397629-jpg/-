import os
import pandas as pd
import glob
# 主資料夾路徑
root_folder = r'C:\Users\student\Desktop\專題\站間各車種中位數行駛車速 (M05A)\20250430'  # 改成你的資料夾路徑

# 遞迴抓取所有 CSV
all_files = glob.glob(os.path.join(root_folder, '**', '*.csv'), recursive=True)
print(f"找到 {len(all_files)} 個 CSV 檔案")

df_list = []

for file in all_files:
    try:
        # 沒有欄位名稱，用 header=None
        df = pd.read_csv(file, header=None)
        
        # 確保至少有 4 欄
        if df.shape[1] < 4:
            print(f"跳過 {file}，欄位數不足")
            continue
        
        # 將第四欄轉成數字（避免字串或空值問題）
        df.iloc[:, 3] = pd.to_numeric(df.iloc[:, 3], errors='coerce')
        
        # 篩選第四欄 == 31
        df_filtered = df[df.iloc[:, 3] == 31]
        
        if not df_filtered.empty:
            # 刪掉最後一欄
            df_list.append(df_filtered)
        
    except Exception as e:
        print(f"讀取 {file} 失敗: {e}")
        continue

if df_list:
    merged_df = pd.concat(df_list, ignore_index=True)
    output_path = os.path.join(root_folder, "merged0430.csv")
    merged_df.to_csv(output_path, index=False, header=False)
    print(f"已合併並篩選 CSV，存成 {output_path}")
else:
    print("沒有符合條件的資料可以合併")
