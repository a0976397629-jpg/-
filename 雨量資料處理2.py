import pandas as pd
import os
import glob

# 資料夾路徑（改成你的資料夾路徑）
folder_path = r"C:\Users\student\Desktop\每日雨量資料"

# 找到資料夾內所有 CSV
all_files = glob.glob(os.path.join(folder_path, "*.csv"))

# 讀取並合併所有 CSV
df_list = []
for file in all_files:
    df = pd.read_csv(file)
    df_list.append(df)

merged_df = pd.concat(df_list, ignore_index=True)

# 存成新的 CSV
merged_df.to_csv(os.path.join(folder_path, "total_rain_data.csv"), index=False)

print("全部 CSV 已合併完成！")
