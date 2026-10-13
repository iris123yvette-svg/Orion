import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('TkAgg')
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LinearRegression, Ridge, Lasso
from sklearn.linear_model import LogisticRegression
from sklearn.svm import LinearSVC
from sklearn.metrics import (r2_score, mean_absolute_error, mean_squared_error,
                             accuracy_score, recall_score, f1_score)

plt.rcParams['font.sans-serif'] = ['SimHei']
plt.rcParams['axes.unicode_minus'] = False

# ========== 一、数据加载与探索 ==========
df = pd.read_csv(r"C:\Users\34390\Downloads\北京空气质量_东四站.csv")
print("原始数据行列：", df.shape)
print(df.head())

# 缺失率
miss_ratio = (df.isnull().sum() / len(df) * 100).round(2)
print("\n各字段缺失率(%)：")
print(miss_ratio)

miss_ratio.plot(kind='barh', figsize=(10, 6))
plt.title("各字段缺失占比(%)")
plt.tight_layout()
plt.savefig("fig_missing.png", dpi=150)
plt.show()

# 构造时间列
df['datetime'] = pd.to_datetime(df[['year', 'month', 'day', 'hour']])
print(f"\n时间范围：{df['datetime'].min()} 至 {df['datetime'].max()}")

# ========== 二、数据处理与划分 ==========
# 预测目标：PM2.5
# 10个输入特征
feature_cols = ['PM10', 'SO2', 'NO2', 'CO', 'O3', 'TEMP', 'PRES', 'DEWP', 'RAIN', 'WSPM']
target_col = 'PM2.5'
use_cols = feature_cols + [target_col]

print(f"\n目标变量：{target_col}")
print(f"输入特征({len(feature_cols)}个)：{feature_cols}")

# (1) 排除原始PM2.5缺失的记录
df_model = df.dropna(subset=[target_col]).copy()
print(f"\n排除PM2.5缺失后：{len(df_model)} 条")

# 再删除建模字段仍有缺失的行
df_model = df_model.dropna(subset=feature_cols)
print(f"排除特征缺失后：{len(df_model)} 条（最终建模数据）")

# (2) 按时间顺序 80/20 拆分（不打乱）
df_model = df_model.sort_values('datetime').reset_index(drop=True)
split_idx = int(len(df_model) * 0.8)

train_df = df_model.iloc[:split_idx]
test_df = df_model.iloc[split_idx:]

print(f"\n训练集：{len(train_df)} 条，{train_df['datetime'].min()} ~ {train_df['datetime'].max()}")
print(f"测试集：{len(test_df)} 条，{test_df['datetime'].min()} ~ {test_df['datetime'].max()}")

X_train = train_df[feature_cols].values
X_test = test_df[feature_cols].values
y_train = train_df[target_col].values
y_test = test_df[target_col].values

# (3) StandardScaler：只在训练集fit，测试集transform
scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)   # fit + transform
X_test_scaled = scaler.transform(X_test)          # 只 transform，避免数据泄漏

print("\nStandardScaler：训练集fit_transform，测试集仅transform")
print("这样做是因为：测试集模拟未来未知数据，不能参与统计量计算，否则会造成数据泄漏。")

# ========== 三、回归模型 ==========
models_reg = {
    'LinearRegression': LinearRegression(),
    'Ridge(α=10)':      Ridge(alpha=10),
    'Lasso(α=0.5)':     Lasso(alpha=0.5),
}

reg_results = {}
reg_predictions = {}

for name, model in models_reg.items():
    model.fit(X_train_scaled, y_train)
    y_pred = model.predict(X_test_scaled)
    r2   = r2_score(y_test, y_pred)
    mae  = mean_absolute_error(y_test, y_pred)
    rmse = np.sqrt(mean_squared_error(y_test, y_pred))
    reg_results[name] = {'R²': round(r2, 4), 'MAE': round(mae, 2), 'RMSE': round(rmse, 2)}
    reg_predictions[name] = y_pred

# 表1
print("\n表1 三种回归模型实验结果")
reg_df = pd.DataFrame(reg_results).T
print(reg_df)

# 系数对比
print("\n各模型系数对比：")
for name, model in models_reg.items():
    coefs = pd.Series(model.coef_, index=feature_cols)
    print(f"\n{name}:")
    print(coefs.round(4))

# 图2：真实值 vs 预测值对比（取前200个点看趋势）
show_n = 200
plt.figure(figsize=(14, 5))
plt.plot(range(show_n), y_test[:show_n], 'k-', label='真实值', linewidth=1.5)
for name, y_pred in reg_predictions.items():
    plt.plot(range(show_n), y_pred[:show_n], '--', label=name, alpha=0.7)
plt.xlabel("样本序号")
plt.ylabel("PM2.5")
plt.title("图2 真实值与三种回归模型预测值对比（前200个测试样本）")
plt.legend()
plt.tight_layout()
plt.savefig("fig_regression_compare.png", dpi=150)
plt.show()

# ========== 四、分类模型 ==========
# PM2.5 >= 100 标记为1，否则为0
y_train_cls = (y_train >= 100).astype(int)
y_test_cls = (y_test >= 100).astype(int)
print(f"\n分类标签分布（测试集）：\n  高值(1): {y_test_cls.sum()}, 正常(0): {(y_test_cls == 0).sum()}")

models_cls = {
    'LogisticRegression': LogisticRegression(max_iter=1000),
    'LinearSVC(C=1.0)':   LinearSVC(C=1.0, max_iter=5000),
}

cls_results = {}
for name, model in models_cls.items():
    model.fit(X_train_scaled, y_train_cls)
    y_pred_cls = model.predict(X_test_scaled)
    acc    = accuracy_score(y_test_cls, y_pred_cls)
    recall = recall_score(y_test_cls, y_pred_cls)
    f1     = f1_score(y_test_cls, y_pred_cls)
    cls_results[name] = {
        'Accuracy': round(acc, 4),
        'Recall':   round(recall, 4),
        'F1':       round(f1, 4),
    }

# 表2
print("\n表2 两种线性分类模型实验结果")
cls_df = pd.DataFrame(cls_results).T
print(cls_df)

# 图3：分类指标对比柱状图
cls_df.plot(kind='bar', figsize=(8, 5))
plt.title("图3 两种线性分类模型评价指标对比")
plt.ylabel("分数")
plt.xticks(rotation=0)
plt.ylim(0, 1)
plt.legend(loc='lower right')
plt.tight_layout()
plt.savefig("fig_classification_compare.png", dpi=150)
plt.show()

print("\n===== 完成 =====")
