import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# 中文顯示
plt.rcParams['font.sans-serif'] = ['Microsoft JhengHei']
plt.rcParams['axes.unicode_minus'] = False

# 讀取 CSV
df = pd.read_csv('final_merged.csv', parse_dates=['時間'])

# 建立 Hour 欄位
df['Hour'] = df['時間'].dt.hour

# 計算每小時整體平均時速（不分方向）
df_hourly_total = df.groupby('Hour')['時速中位數'].mean().reset_index()

# ===== 各小時壅塞比例直方圖（時速 < 80 km/h） =====
congestion_ratio = df.groupby('Hour')['時速中位數'].apply(lambda x: (x < 80).mean() * 100).reset_index()

plt.figure(figsize=(12, 6))
bars = plt.bar(
    congestion_ratio['Hour'],
    congestion_ratio['時速中位數'],
    color='#5DA5DA',
    edgecolor='black',
    width=0.6
)
for bar, pct in zip(bars, congestion_ratio['時速中位數']):
    plt.text(bar.get_x() + bar.get_width()/2, pct + 0.5, f'{pct:.1f}%', ha='center', va='bottom', fontweight='bold')

plt.title('各小時壅塞比例直方圖（時速<80km/h）', pad=10, fontweight='bold')
plt.xlabel('時間', labelpad=10, fontweight='bold')
plt.ylabel('壅塞比例\n(%)', rotation=0, labelpad=25, fontweight='bold')
plt.xticks(range(0, 24), [f'{h}點' for h in range(24)])
plt.yticks(range(0, 31, 10), [f'{y}%' for y in range(0, 31, 10)])
plt.ylim(0, 30)
plt.grid(axis='y', linestyle='--', alpha=0.5)
plt.show()

# ===== 不同日期類別各小時平均時速折線圖 =====
holidays = pd.to_datetime(['2025-04-03','2025-04-04','2025-04-05','2025-04-06'])
def get_date_type(date):
    if date.normalize() in holidays:
        return '連假'
    elif date.weekday() >= 5:
        return '週末'
    else:
        return '平日'
df['日期類別'] = df['時間'].apply(get_date_type)
df_group = df.groupby(['日期類別','Hour'])['時速中位數'].mean().reset_index()

plt.figure(figsize=(12,6))
sns.lineplot(
    data=df_group, x='Hour', y='時速中位數', hue='日期類別',
    marker='o', linewidth=2.5, palette=['#4E79A7', '#59A14F', '#F28E2B']
)
plt.title('不同日期類別各小時平均時速趨勢圖', fontweight='bold', pad=10)
plt.xlabel('時間', labelpad=10, fontweight='bold')
plt.ylabel('平均時速\n(km/h)', rotation=0, labelpad=30, fontweight='bold')
plt.xticks(range(0,24), [f'{h}點' for h in range(24)])
plt.yticks(range(80, 111, 5), [f'{y} km/h' for y in range(80,111,5)])
plt.ylim(80, 110)
plt.grid(True, linestyle='--', alpha=0.5)
plt.legend(title='日期類別')
plt.show()

# ===== 不同天氣條件各小時平均時速折線圖 =====
df['是否下雨'] = df['是否下雨'].replace({0: '沒雨', 1: '有雨'})
df_weather = df.groupby(['是否下雨', 'Hour'])['時速中位數'].mean().reset_index()

plt.figure(figsize=(12,6))
sns.lineplot(
    data=df_weather, x='Hour', y='時速中位數', hue='是否下雨',
    marker='o', linewidth=2.5, palette=['#4E79A7','#59A14F']
)
plt.title('不同天氣條件各小時平均時速趨勢圖', fontweight='bold', pad=10)
plt.xlabel('時間', labelpad=10, fontweight='bold')
plt.ylabel('平均時速\n(km/h)', rotation=0, labelpad=30, fontweight='bold')
plt.xticks(range(0,24), [f'{h}點' for h in range(24)])
plt.yticks(range(80, 111, 5), [f'{y} km/h' for y in range(80,111,5)])
plt.ylim(80, 110)
plt.grid(True, linestyle='--', alpha=0.5)
plt.legend(title='天氣條件')
plt.show()

# 計算每個路段平均時速
# 可以用「起點→迄點→方向」作為唯一路段標識
df['路段'] = df['起點交流道'] + ' → ' + df['迄點交流道'] + ' (' + df['方向'] + ')'

# 計算平均時速
segment_avg_speed = df.groupby('路段')['時速中位數'].mean().reset_index()

# 排序：從慢到快，最慢的路段在前
segment_avg_speed_sorted = segment_avg_speed.sort_values(by='時速中位數')

# 顯示前 10 個最塞路段
print("最壅塞Top10路段：")
print(segment_avg_speed_sorted.head(10))

# ===== 交通量前10 =====
# 排序交通量
segment_traffic_sorted = df.groupby('路段')['交通量'].sum().reset_index().sort_values(by='交通量', ascending=False)

# 交通量前10
print("\n交通量Top10路段：")
print(segment_traffic_sorted.head(10))