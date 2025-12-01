import pandas as pd

# 讀取原始氣象資料 CSV
weather_df = pd.read_csv("rain_20250401.csv")

# 篩選 StationName 以「國一N」或「國一S」開頭
weather_filtered = weather_df[
    weather_df['StationName'].str.startswith(('國一N','國一S'))
]

# 保留指定欄位
weather_filtered = weather_filtered[['StationName', 'StationLatitude', 'StationLongitude', 'DateTime', 'NOW']]

# 新增 rain_flag 欄位：NOW > 0 為下雨，0 為未下雨
weather_filtered['rain_flag'] = weather_filtered['NOW'].astype(float).apply(lambda x: 1 if x > 0 else 0)

# 依 StationName 與 DateTime 排序
weather_filtered = weather_filtered.sort_values(by=['StationName','DateTime']).reset_index(drop=True)

# 存成新的 CSV
weather_filtered.to_csv("rain_0401.csv", index=False)
