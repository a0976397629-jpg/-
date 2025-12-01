import pandas as pd
import numpy as np

# === 讀取兩個 CSV 檔案 ===
traffic_file = r"merged.csv"  # 第一筆：交通資料
rain_file = r"processed_rain.csv"  # 第二筆：降雨資料
output_file = r"final_merged.csv"  # 輸出檔

# 讀取交通資料
df_traffic = pd.read_csv(traffic_file, encoding='utf-8-sig')

# 讀取降雨資料
df_rain = pd.read_csv(rain_file)

# === 轉換時間格式 ===
df_traffic['時間'] = pd.to_datetime(df_traffic['時間'], format='%Y/%m/%d %H:%M')
df_rain['DateTime'] = pd.to_datetime(df_rain['DateTime'])

# === 計算兩點間的歐幾里得距離 ===
def calculate_distance(lat1, lon1, lat2, lon2):
    return np.sqrt((lat1 - lat2)**2 + (lon1 - lon2)**2)

# === 為每筆交通資料找最近的測雨站並判斷是否下雨 ===
rain_status = []

for idx, traffic_row in df_traffic.iterrows():
    traffic_time = traffic_row['時間']
    traffic_lat = traffic_row['中點緯度']
    traffic_lon = traffic_row['中點經度']
    
    # 篩選出相同時間的降雨資料
    rain_same_time = df_rain[df_rain['DateTime'] == traffic_time]
    
    if len(rain_same_time) == 0:
        # 如果沒有對應時間的降雨資料，設為 0（不下雨）
        rain_status.append(0)
    else:
        # 計算每個測雨站與交通中點的距離
        distances = rain_same_time.apply(
            lambda row: calculate_distance(
                traffic_lat, traffic_lon,
                row['StationLatitude'], row['StationLongitude']
            ),
            axis=1
        )
        
        # 找出最近的測雨站
        nearest_idx = distances.idxmin()
        nearest_rain_flag = rain_same_time.loc[nearest_idx, 'rain_flag']
        
        # 添加該測雨站的 rain_flag (1=下雨, 0=不下雨)
        rain_status.append(nearest_rain_flag)
    
    # 每處理 1000 筆就印出進度
    if (idx + 1) % 1000 == 0:
        print(f"已處理 {idx + 1} 筆資料...")

# === 將是否下雨欄位加入交通資料 ===
df_traffic['是否下雨'] = rain_status

# === 保留原有欄位 + 是否下雨 ===
df_final = df_traffic[['時間', '起點交流道', '迄點交流道', '方向', '時速中位數', '交通量', '中點緯度', '中點經度', '是否下雨']]

# === 輸出 ===
df_final.to_csv(output_file, index=False, encoding='utf-8-sig')
print(f"\n✅ 合併完成，輸出檔案：{output_file}")
print(f"總共處理 {len(df_final)} 筆資料")
print("\n前 10 筆資料預覽：")
print(df_final.head(10))