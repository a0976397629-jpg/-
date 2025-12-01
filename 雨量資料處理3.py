import pandas as pd

# === 讀取 CSV ===
input_file = r"rain.csv"  # 改成你的檔案路徑
output_file = r"processed.csv"

df = pd.read_csv(input_file, parse_dates=['DateTime'])

all_stations = []

# 對每個測站處理
for station, g in df.groupby('StationName'):
    # 對數值欄位取平均，字串欄位保留第一筆
    df_num = g.groupby('DateTime', as_index=False)['NOW'].mean()
    df_str = g.groupby('DateTime', as_index=False).first()[['DateTime','StationName','StationLatitude','StationLongitude']]
    g = pd.merge(df_str, df_num, on='DateTime')
    
    # 生成每 5 分鐘完整時間序列
    time_index = pd.date_range(start=g['DateTime'].min(), end=g['DateTime'].max(), freq='5T')
    g = g.set_index('DateTime').reindex(time_index)
    g.index.name = 'DateTime'
    
    # 線性插值 NOW
    g['NOW'] = g['NOW'].interpolate(method='time')
    
    # 判斷 rain_flag：前後 NOW 都 > 0 才算 1
    g['rain_flag'] = 0
    now_values = g['NOW'].values
    for i in range(1, len(now_values)-1):
        if now_values[i-1] > 0 and now_values[i+1] > 0:
            g.iloc[i, g.columns.get_loc('rain_flag')] = 1
    
    # 補字串欄位
    g[['StationName','StationLatitude','StationLongitude']] = g[['StationName','StationLatitude','StationLongitude']].fillna(method='ffill')
    
    # 刪除 NOW
    g = g.drop(columns=['NOW'])
    
    all_stations.append(g)

# 合併所有測站
result = pd.concat(all_stations).reset_index()

# 儲存 CSV
result.to_csv(output_file, index=False)
print(f"處理完成，檔案已儲存至 {output_file}")
