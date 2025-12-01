import pandas as pd
import chardet

# === 檔案路徑 ===
speed_file = r"freeway2.csv"  # 時速資料
mapping_file = r"門架座標對應.csv"  # 門架對照表
output_file = r"merged.csv"  # 輸出檔

# === 自動偵測編碼函式 ===
def read_csv_auto(file_path, header=None):
    with open(file_path, 'rb') as f:
        raw = f.read(100000)
    enc = chardet.detect(raw)['encoding']
    try:
        return pd.read_csv(file_path, header=header, encoding=enc)
    except UnicodeDecodeError:
        # 若偵測失敗就用 big5 讀
        return pd.read_csv(file_path, header=header, encoding='big5', errors='ignore')

# === 讀取第一個 CSV：時速資料 ===
df_speed = read_csv_auto(speed_file, header=None)
df_speed.columns = ["時間", "起點門架", "終點門架", "車種", "時速中位數", "交通量"]
df_speed = df_speed.drop(columns=["車種"])  # 刪除第4欄

# === 讀取第二個 CSV：門架對照表 ===
df_map = read_csv_auto(mapping_file, header=None)
# 手動指定欄位名稱（依你提供的範例）
map_columns = ["起點交流道", "迄點交流道", "設定收費區代碼", "方向", "收費區設定里程", "緯度", "經度"]
df_map.columns = map_columns

# 轉換經緯度為數值型態
df_map["緯度"] = pd.to_numeric(df_map["緯度"], errors='coerce')
df_map["經度"] = pd.to_numeric(df_map["經度"], errors='coerce')

# 保留需要的欄位（包含經緯度）
df_map = df_map[["設定收費區代碼", "起點交流道", "迄點交流道", "方向", "緯度", "經度"]]

# === 對應起點門架 → 起點交流道 + 經緯度 ===
df_merge = df_speed.merge(
    df_map.rename(columns={
        "設定收費區代碼": "起點門架",
        "起點交流道": "起點交流道_名稱",
        "方向": "方向_起點",
        "緯度": "起點緯度",
        "經度": "起點經度"
    }),
    on="起點門架",
    how="left"
)

# === 對應終點門架 → 迄點交流道 + 經緯度 ===
df_merge = df_merge.merge(
    df_map.rename(columns={
        "設定收費區代碼": "終點門架",
        "迄點交流道": "迄點交流道_名稱",
        "方向": "方向_終點",
        "緯度": "終點緯度",
        "經度": "終點經度"
    }),
    on="終點門架",
    how="left"
)

# === 計算中點經緯度 ===
df_merge["中點緯度"] = (df_merge["起點緯度"] + df_merge["終點緯度"]) / 2
df_merge["中點經度"] = (df_merge["起點經度"] + df_merge["終點經度"]) / 2

# === 整理欄位（只保留需要的） ===
df_final = df_merge[[
    "時間", 
    "起點交流道_名稱", 
    "迄點交流道_名稱", 
    "方向_起點", 
    "時速中位數",
    "交通量",
    "中點緯度",
    "中點經度"
]]

df_final.columns = [
    "時間", 
    "起點交流道", 
    "迄點交流道", 
    "方向", 
    "時速中位數",
    "交通量",
    "中點緯度",
    "中點經度"
]

# === 排序：S 在前、N 在後，依時間排序 ===
df_final["方向排序"] = df_final["方向"].map({"S": 0, "N": 1})
df_final = df_final.sort_values(["方向排序", "時間"]).drop(columns="方向排序")

# === 輸出 ===
df_final.to_csv(output_file, index=False, encoding="utf-8-sig")
print("✅ 合併完成，輸出檔案：", output_file)
print(df_final.head())