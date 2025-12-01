import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.ensemble import ExtraTreesClassifier, RandomForestClassifier
from sklearn.metrics import accuracy_score, f1_score, classification_report
import time
import lightgbm as lgb

# === 1️.中文顯示設定 ===
plt.rcParams['font.sans-serif'] = ['Microsoft JhengHei']  # Windows 中文字體
plt.rcParams['axes.unicode_minus'] = False

# === 2.讀取資料 ===
df = pd.read_csv("final_merged.csv", parse_dates=["時間"])

# 衍生特徵
df["Hour"] = df["時間"].dt.hour
df["Date"] = df["時間"].dt.date
df["Weekday"] = df["時間"].dt.weekday

def date_category(x):
    if pd.to_datetime("2025-04-03").date() <= x <= pd.to_datetime("2025-04-06").date():
        return "連假"
    elif x.weekday() >= 5:
        return "週末"
    else:
        return "平日"

df["日期類別"] = df["Date"].apply(date_category)

# 壅塞程度 3 類
def congestion_level(speed):
    if speed < 40:
        return 0
    elif speed < 80:
        return 1
    else:
        return 2

df["壅塞程度"] = df["時速中位數"].apply(congestion_level)

# === 3️.特徵欄位 & Label Encoding ===
features = ["是否下雨","Hour","方向","起點交流道","迄點交流道","日期類別","交通量","Weekday","中點緯度","中點經度"]

encoder = LabelEncoder()
for col in ["方向","起點交流道","迄點交流道","日期類別"]:
    df[col] = encoder.fit_transform(df[col])

X = df[features]
y = df["壅塞程度"]

# === 4.訓練/測試集 ===
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, stratify=y, random_state=42)

# === 5.模型訓練與統一輸出函式 ===
def print_model_results(name, model, X_train, y_train, X_test, y_test):
    start = time.time()
    model.fit(X_train, y_train)
    end = time.time()
    
    y_pred = model.predict(X_test)
    acc = accuracy_score(y_test, y_pred)
    f1 = f1_score(y_test, y_pred, average="weighted")
    
    print("\n==============================")
    if name == "ExtraTrees":
        print("🌳 ExtraTreesClassifier 成果")
    elif name == "RandomForest":
        print("🌲 RandomForestClassifier 成果")
    else:
        print("💡 LightGBM 成果")
    print("==============================")
    print(f"訓練時間: {end-start:.2f} 秒")
    print("✅ 準確率:", acc)
    print("✅ F1-score:", f1)
    print("\n✅ Classification Report:\n", classification_report(y_test, y_pred))
    
    return y_pred

# === 6.ExtraTreesClassifier ===
et_model = ExtraTreesClassifier(
    n_estimators=300, min_samples_split=200, max_depth=None,
    random_state=42,
    class_weight="balanced"
)
et_pred = print_model_results("ExtraTrees", et_model, X_train, y_train, X_test, y_test)

# ExtraTrees 特徵重要性圖表
importances = pd.DataFrame({
    "Feature": X.columns,
    "Importance": et_model.feature_importances_
}).sort_values(by="Importance", ascending=False)

plt.figure(figsize=(10,5))
sns.barplot(x="Importance", y="Feature", data=importances)
plt.title("ExtraTrees 特徵重要性", fontweight='bold', pad=10)
plt.xlabel("特徵重要性分數", fontweight='bold')
plt.ylabel("特徵名稱", fontweight='bold')
plt.yticks(rotation=0)
plt.show()

# === 7.RandomForestClassifier ===
rf_model = RandomForestClassifier(
    n_estimators=300, min_samples_split=200, max_depth=None,
    random_state=42,
    class_weight="balanced"
)
rf_pred = print_model_results("RandomForest", rf_model, X_train, y_train, X_test, y_test)

# === 8.LightGBM ===
lgb_model = lgb.LGBMClassifier(
    n_estimators=300,
    learning_rate=0.05,
    max_depth=5,
    num_leaves=31,
    min_child_samples=10,
    random_state=42,
    class_weight="balanced"
)
lgb_pred = print_model_results("LightGBM", lgb_model, X_train, y_train, X_test, y_test)
