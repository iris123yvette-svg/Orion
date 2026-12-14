"""
糖尿病患者再入院风险预测 — 完整分析pipeline
UCI Dataset #296: Diabetes 130-US hospitals (1999-2008)
二分类：是否再入院（readmitted: YES vs NO）
"""
import os, time
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns
import warnings
warnings.filterwarnings('ignore')

plt.rcParams['font.sans-serif'] = ['DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False
plt.style.use('seaborn-v0_8-whitegrid')

DATADIR = os.path.dirname(os.path.abspath(__file__))
OUTDIR = os.path.join(DATADIR, 'output')
os.makedirs(OUTDIR, exist_ok=True)

# ════════════════════════════════════════════════════════════════
# 1. 数据加载
# ════════════════════════════════════════════════════════════════
print("=" * 70)
print("1. 数据加载")
print("=" * 70)

raw = pd.read_csv(os.path.join(DATADIR, 'diabetes_readmission.csv'),
                  na_values=['?'], dtype_backend='numpy_nullable')
print(f"原始数据: {raw.shape[0]} 行 × {raw.shape[1]} 列")
print(f"目标变量分布:\n{raw['readmitted'].value_counts().to_string()}")

# ════════════════════════════════════════════════════════════════
# 2. 数据预处理
# ════════════════════════════════════════════════════════════════
print("\n" + "=" * 70)
print("2. 数据预处理")
print("=" * 70)

df = raw.copy()

# 2.1 二分类目标
df['target'] = np.where(df['readmitted'] == 'NO', 0, 1)
print(f"\n二分类目标: NO={( df['target']==0).sum()}, YES={(df['target']==1).sum()}, "
      f"正类比例={df['target'].mean():.2%}")

# 2.2 患者去重：同一患者多次就诊，保留最后一次
n0 = len(df)
df = df.sort_values('encounter_id').drop_duplicates('patient_nbr', keep='last')
print(f"患者去重: {n0} → {len(df)} 行")

# 2.3 删除ID列和高缺失列
df = df.drop(columns=['encounter_id', 'patient_nbr', 'readmitted',
                       'weight', 'payer_code', 'medical_specialty'])

# 2.4 删除近常数药物列（>98% 为 No）
all_drugs = ['metformin', 'repaglinide', 'nateglinide', 'chlorpropamide',
             'glimepiride', 'acetohexamide', 'glipizide', 'glyburide',
             'tolbutamide', 'pioglitazone', 'rosiglitazone', 'acarbose',
             'miglitol', 'troglitazone', 'tolazamide', 'examide',
             'citoglipton', 'insulin', 'glyburide-metformin',
             'glipizide-metformin', 'glimepiride-pioglitazone',
             'metformin-rosiglitazone', 'metformin-pioglitazone']
drop_drugs = [c for c in all_drugs if (df[c] == 'No').mean() > 0.98]
keep_drugs = [c for c in all_drugs if c not in drop_drugs]
df = df.drop(columns=drop_drugs)
print(f"保留药物列 ({len(keep_drugs)}): {keep_drugs}")

# 2.5 缺失值处理
df['race'] = df['race'].fillna('Other')
for col in ['diag_1', 'diag_2', 'diag_3']:
    df[col] = df[col].fillna('0')

# 2.6 删除性别异常值
df = df[df['gender'].isin(['Male', 'Female'])]

# 2.7 诊断码分组（ICD-9 → 大类）
def icd9_group(code):
    if pd.isna(code):
        return 'Other'
    s = str(code)
    if s.startswith(('E', 'V')):
        return 'External'
    try:
        n = float(s)
    except ValueError:
        return 'Other'
    if 250 <= n < 251: return 'Diabetes'
    if 390 <= n < 460 or n == 785: return 'Circulatory'
    if 460 <= n < 520 or n == 786: return 'Respiratory'
    if 520 <= n < 580 or n == 787: return 'Digestive'
    if 800 <= n < 1000: return 'Injury'
    if 710 <= n < 740: return 'Musculoskeletal'
    if 580 <= n < 630 or n == 788: return 'Genitourinary'
    if 140 <= n < 240: return 'Neoplasms'
    return 'Other'

for col in ['diag_1', 'diag_2', 'diag_3']:
    df[col] = df[col].apply(icd9_group)
print(f"诊断码分组: diag_1 → {df['diag_1'].nunique()} 类")

# 2.8 编码
age_map = {'[0-10)': 5, '[10-20)': 15, '[20-30)': 25, '[30-40)': 35,
           '[40-50)': 45, '[50-60)': 55, '[60-70)': 65, '[70-80)': 75,
           '[80-90)': 85, '[90-100)': 95}
df['age'] = df['age'].map(age_map)
df['gender'] = (df['gender'] == 'Male').astype(int)

# A1Cresult / max_glu_serum：NaN(未检测)=0
a1c_map = {'Norm': 1, '>7': 2, '>8': 3}
df['A1Cresult'] = df['A1Cresult'].map(a1c_map).fillna(0).astype(int)
glu_map = {'Norm': 1, '>200': 2, '>300': 3}
df['max_glu_serum'] = df['max_glu_serum'].map(glu_map).fillna(0).astype(int)

df['change'] = (df['change'] == 'Ch').astype(int)
df['diabetesMed'] = (df['diabetesMed'] == 'Yes').astype(int)

drug_enc = {'No': 0, 'Steady': 1, 'Down': 2, 'Up': 3}
for col in keep_drugs:
    df[col] = df[col].map(drug_enc).fillna(0).astype(int)

# 2.9 新增聚合特征
df['num_drug_active'] = sum((df[c] > 0).astype(int) for c in keep_drugs)
df['num_drug_changed'] = sum((df[c] >= 2).astype(int) for c in keep_drugs)
df['service_util'] = df['number_outpatient'] + df['number_emergency'] + df['number_inpatient']

# 2.10 One-Hot 编码
cat_cols = ['race', 'diag_1', 'diag_2', 'diag_3']
df = pd.get_dummies(df, columns=cat_cols, drop_first=True, dtype=int)

# 确认无NaN
remaining_nan = df.isna().sum().sum()
if remaining_nan > 0:
    print(f"⚠ 仍有 {remaining_nan} 个 NaN，做 dropna")
    df = df.dropna()

print(f"\n预处理完成: {df.shape[0]} 行 × {df.shape[1]} 列")
print(f"目标: NO={(df['target']==0).sum()}, YES={(df['target']==1).sum()}")

# ════════════════════════════════════════════════════════════════
# 3. 探索性数据分析 (EDA)
# ════════════════════════════════════════════════════════════════
print("\n" + "=" * 70)
print("3. 探索性数据分析")
print("=" * 70)

y = df['target']
X = df.drop(columns=['target'])

# 图1: 目标变量分布
fig, ax = plt.subplots(figsize=(6, 4))
counts = y.value_counts().sort_index()
bars = ax.bar(['NO (Not Readmitted)', 'YES (Readmitted)'], counts.values,
              color=['#4C72B0', '#DD8452'], alpha=0.85, edgecolor='white')
for bar, cnt in zip(bars, counts.values):
    ax.text(bar.get_x() + bar.get_width() / 2., bar.get_height() + 200,
            f'{cnt}\n({cnt/len(y)*100:.1f}%)', ha='center', fontsize=11)
ax.set_ylabel('Sample Count')
ax.set_title('Fig.1: Target Variable Distribution (Binary)', fontsize=14)
ax.set_ylim(0, counts.max() * 1.25)
plt.tight_layout()
plt.savefig(os.path.join(OUTDIR, 'fig1_target_distribution.png'), dpi=150)
plt.close()
print("图1 已保存")

# 图2: 年龄分布
fig, ax = plt.subplots(figsize=(8, 5))
for label, color, name in [(0, '#4C72B0', 'NO'), (1, '#DD8452', 'YES')]:
    ax.hist(df.loc[df['target'] == label, 'age'], bins=10, alpha=0.55,
            color=color, label=name, edgecolor='white', density=True)
ax.set_xlabel('Age (Interval Midpoint)')
ax.set_ylabel('Density')
ax.set_title('Fig.2: Age Distribution by Readmission Status', fontsize=14)
ax.legend(title='Readmitted')
plt.tight_layout()
plt.savefig(os.path.join(OUTDIR, 'fig2_age_distribution.png'), dpi=150)
plt.close()
print("图2 已保存")

# 图3: 相关性热力图
num_feats = ['age', 'time_in_hospital', 'num_lab_procedures', 'num_procedures',
             'num_medications', 'number_outpatient', 'number_emergency',
             'number_inpatient', 'number_diagnoses', 'service_util', 'target']
corr = df[num_feats].corr()
fig, ax = plt.subplots(figsize=(10, 8))
mask = np.triu(np.ones_like(corr, dtype=bool))
sns.heatmap(corr, mask=mask, annot=True, fmt='.2f', cmap='RdBu_r',
            center=0, ax=ax, square=True, linewidths=0.5)
ax.set_title('Fig.3: Numerical Feature Correlation Heatmap', fontsize=14)
plt.tight_layout()
plt.savefig(os.path.join(OUTDIR, 'fig3_correlation_heatmap.png'), dpi=150)
plt.close()
print("图3 已保存")

# 图4: 箱线图
fig, axes = plt.subplots(2, 3, figsize=(15, 10))
box_feats = ['time_in_hospital', 'num_medications', 'num_lab_procedures',
             'number_inpatient', 'number_emergency', 'number_diagnoses']
for ax, feat in zip(axes.ravel(), box_feats):
    data_no = df.loc[df['target'] == 0, feat]
    data_yes = df.loc[df['target'] == 1, feat]
    bp = ax.boxplot([data_no, data_yes], patch_artist=True,
                    boxprops=dict(alpha=0.7))
    ax.set_xticks([1, 2])
    ax.set_xticklabels(['NO', 'YES'])
    bp['boxes'][0].set_facecolor('#4C72B0')
    bp['boxes'][1].set_facecolor('#DD8452')
    ax.set_title(feat)
    ax.set_xlabel('Readmitted')
fig.suptitle('Fig.4: Key Feature Boxplot Comparison', fontsize=14)
plt.tight_layout()
plt.savefig(os.path.join(OUTDIR, 'fig4_feature_boxplots.png'), dpi=150)
plt.close()
print("图4 已保存")

# 图5: 第一诊断分布
diag1_cols = [c for c in df.columns if c.startswith('diag_1_')]
if diag1_cols:
    diag1_sums = df[diag1_cols].sum().sort_values(ascending=False).head(8)
    fig, ax = plt.subplots(figsize=(10, 5))
    diag1_sums.plot(kind='bar', ax=ax, color='#4C72B0', alpha=0.85, edgecolor='white')
    ax.set_xticklabels([c.replace('diag_1_', '') for c in diag1_sums.index],
                       rotation=30, ha='right')
    ax.set_ylabel('Sample Count')
    ax.set_title('Fig.5: Primary Diagnosis Distribution (Top 8)', fontsize=14)
    plt.tight_layout()
    plt.savefig(os.path.join(OUTDIR, 'fig5_diag1_distribution.png'), dpi=150)
    plt.close()
    print("图5 已保存")

# ════════════════════════════════════════════════════════════════
# 4. 数据划分 + SMOTE
# ════════════════════════════════════════════════════════════════
print("\n" + "=" * 70)
print("4. 数据划分与类平衡")
print("=" * 70)

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from imblearn.over_sampling import SMOTE

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y)
print(f"训练集: {len(X_train)}  测试集: {len(X_test)}")
print(f"训练集正类比例: {y_train.mean():.2%}")

feat_names = X.columns.tolist()

scaler = StandardScaler()
X_train_sc = scaler.fit_transform(X_train)
X_test_sc = scaler.transform(X_test)

smote = SMOTE(random_state=42)
X_train_res, y_train_res = smote.fit_resample(X_train_sc, y_train)
print(f"SMOTE 后: {len(X_train_res)} 样本 (NO={( y_train_res==0).sum()}, YES={(y_train_res==1).sum()})")

# ════════════════════════════════════════════════════════════════
# 5. 模型训练
# ════════════════════════════════════════════════════════════════
print("\n" + "=" * 70)
print("5. 模型训练与比较")
print("=" * 70)

from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.neural_network import MLPClassifier
from xgboost import XGBClassifier
from sklearn.metrics import (accuracy_score, precision_score, recall_score,
                             f1_score, roc_auc_score, confusion_matrix,
                             classification_report, roc_curve, auc)

models = {
    'Logistic Regression': LogisticRegression(max_iter=1000, C=1.0, random_state=42),
    'Random Forest': RandomForestClassifier(
        n_estimators=200, max_depth=12, min_samples_split=10, random_state=42, n_jobs=-1),
    'XGBoost': XGBClassifier(
        n_estimators=200, max_depth=6, learning_rate=0.1, subsample=0.8,
        colsample_bytree=0.8, random_state=42, eval_metric='logloss', n_jobs=-1),
    'Gradient Boosting': GradientBoostingClassifier(
        n_estimators=150, max_depth=5, learning_rate=0.1, subsample=0.8, random_state=42),
    'MLP': MLPClassifier(
        hidden_layer_sizes=(128, 64, 32), activation='relu', alpha=0.001,
        max_iter=300, early_stopping=True, random_state=42),
}

results = []
preds = {}
probas = {}

for name, model in models.items():
    print(f"\n训练 {name}...", end=' ', flush=True)
    t0 = time.time()
    model.fit(X_train_res, y_train_res)
    t_train = time.time() - t0

    yp = model.predict(X_test_sc)
    yprob = model.predict_proba(X_test_sc)[:, 1]

    acc  = accuracy_score(y_test, yp)
    prec = precision_score(y_test, yp)
    rec  = recall_score(y_test, yp)
    f1   = f1_score(y_test, yp)
    auc_ = roc_auc_score(y_test, yprob)

    results.append({'Model': name, 'Accuracy': acc, 'Precision': prec,
                    'Recall': rec, 'F1': f1, 'AUC': auc_, 'Time(s)': round(t_train, 1)})
    preds[name] = yp
    probas[name] = yprob
    print(f"Acc={acc:.4f} Prec={prec:.4f} Rec={rec:.4f} F1={f1:.4f} AUC={auc_:.4f} ({t_train:.1f}s)")

res_df = pd.DataFrame(results)
print("\n" + "-" * 95)
print("表1: 五种模型性能对比")
print("-" * 95)
print(res_df.to_string(index=False, float_format='%.4f'))
print("-" * 95)
res_df.to_csv(os.path.join(OUTDIR, 'table1_model_comparison.csv'), index=False)

# ════════════════════════════════════════════════════════════════
# 6. 评估可视化
# ════════════════════════════════════════════════════════════════
print("\n" + "=" * 70)
print("6. 评估可视化")
print("=" * 70)

# 图6: ROC
colors5 = ['#4C72B0', '#DD8452', '#55A868', '#C44E52', '#8172B3']
fig, ax = plt.subplots(figsize=(8, 6))
for (name, yp), c in zip(probas.items(), colors5):
    fpr, tpr, _ = roc_curve(y_test, yp)
    ax.plot(fpr, tpr, color=c, lw=2, label=f'{name} (AUC={auc(fpr,tpr):.4f})')
ax.plot([0, 1], [0, 1], 'k--', lw=1, alpha=0.4)
ax.set(xlabel='False Positive Rate', ylabel='True Positive Rate',
       title='Fig.6: ROC Curve Comparison', xlim=[0, 1], ylim=[0, 1.02])
ax.legend(loc='lower right', fontsize=9)
plt.tight_layout()
plt.savefig(os.path.join(OUTDIR, 'fig6_roc_curves.png'), dpi=150)
plt.close()
print("图6 已保存")

# 图7: 混淆矩阵
fig, axes = plt.subplots(1, 5, figsize=(25, 4.5))
for ax, (name, yp) in zip(axes, preds.items()):
    cm = confusion_matrix(y_test, yp)
    sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', ax=ax,
                xticklabels=['NO', 'YES'], yticklabels=['NO', 'YES'])
    ax.set_title(name, fontsize=11)
    ax.set(xlabel='Predicted', ylabel='Actual')
fig.suptitle('Fig.7: Confusion Matrices', fontsize=14, y=1.05)
plt.tight_layout()
plt.savefig(os.path.join(OUTDIR, 'fig7_confusion_matrices.png'), dpi=150, bbox_inches='tight')
plt.close()
print("图7 已保存")

# 图8: 柱状图
fig, ax = plt.subplots(figsize=(12, 6))
metrics_names = ['Accuracy', 'Precision', 'Recall', 'F1', 'AUC']
x = np.arange(len(res_df))
w = 0.15
for i, (m, c) in enumerate(zip(metrics_names, colors5)):
    vals = res_df[m].values
    bars = ax.bar(x + i * w, vals, w, label=m, color=c, alpha=0.85)
    for b, v in zip(bars, vals):
        ax.text(b.get_x() + b.get_width() / 2., b.get_height() + 0.005,
                f'{v:.3f}', ha='center', va='bottom', fontsize=7, rotation=45)
ax.set_xticks(x + w * 2)
ax.set_xticklabels(res_df['Model'].values, fontsize=9)
ax.set(ylabel='Score', title='Fig.8: Model Performance Comparison', ylim=(0, 1.1))
ax.legend(loc='upper left', fontsize=9)
ax.grid(axis='y', alpha=0.3)
plt.tight_layout()
plt.savefig(os.path.join(OUTDIR, 'fig8_model_comparison_bar.png'), dpi=150)
plt.close()
print("图8 已保存")

# ════════════════════════════════════════════════════════════════
# 7. 最优模型分析
# ════════════════════════════════════════════════════════════════
print("\n" + "=" * 70)
print("7. 最优模型深度分析")
print("=" * 70)

best_name = res_df.loc[res_df['AUC'].idxmax(), 'Model']
print(f"AUC 最优模型: {best_name}")
print(f"\n{best_name} 分类报告:")
print(classification_report(y_test, preds[best_name],
                            target_names=['NO(Not Readmitted)', 'YES(Readmitted)']))

# 图9: 特征重要性
for mname in ['Random Forest', 'XGBoost']:
    imp = pd.Series(models[mname].feature_importances_, index=feat_names)
    top20 = imp.sort_values(ascending=False).head(20)
    fig, ax = plt.subplots(figsize=(10, 8))
    top20.sort_values().plot(kind='barh', ax=ax, color='#4C72B0', alpha=0.85)
    ax.set_xlabel('Feature Importance')
    ax.set_title(f'Fig.9: {mname} Top-20 Feature Importance', fontsize=14)
    plt.tight_layout()
    fname = f'fig9_importance_{mname.lower().replace(" ", "_")}.png'
    plt.savefig(os.path.join(OUTDIR, fname), dpi=150)
    plt.close()
    print(f"特征重要性: {fname}")

# 图10: SHAP
print("\n计算 SHAP 值...", flush=True)
try:
    import shap
    xgb_model = models['XGBoost']
    explainer = shap.TreeExplainer(xgb_model)
    sample_idx = np.random.RandomState(42).choice(len(X_test_sc), size=min(500, len(X_test_sc)), replace=False)
    X_shap = pd.DataFrame(X_test_sc[sample_idx], columns=feat_names)
    shap_values = explainer.shap_values(X_shap)

    fig = plt.figure(figsize=(10, 8))
    shap.summary_plot(shap_values, X_shap, max_display=20, show=False)
    plt.title('Fig.10: SHAP Feature Contribution (XGBoost)', fontsize=14)
    plt.tight_layout()
    plt.savefig(os.path.join(OUTDIR, 'fig10_shap_summary.png'), dpi=150, bbox_inches='tight')
    plt.close()

    fig = plt.figure(figsize=(10, 6))
    shap.summary_plot(shap_values, X_shap, plot_type='bar', max_display=20, show=False)
    plt.title('Fig.10b: SHAP Mean Absolute Contribution (XGBoost)', fontsize=14)
    plt.tight_layout()
    plt.savefig(os.path.join(OUTDIR, 'fig10b_shap_bar.png'), dpi=150, bbox_inches='tight')
    plt.close()
    print("图10 (SHAP) 已保存")
except Exception as e:
    print(f"SHAP 失败: {e}")

# ════════════════════════════════════════════════════════════════
# 8. 统计表格
# ════════════════════════════════════════════════════════════════
print("\n" + "=" * 70)
print("8. 描述性统计")
print("=" * 70)

num_cols = ['age', 'time_in_hospital', 'num_lab_procedures', 'num_procedures',
            'num_medications', 'number_outpatient', 'number_emergency',
            'number_inpatient', 'number_diagnoses']
stats = df[num_cols].describe().T[['mean', 'std', 'min', '25%', '50%', '75%', 'max']]
stats.to_csv(os.path.join(OUTDIR, 'table2_descriptive_stats.csv'))
print(stats.round(2).to_string())

# ════════════════════════════════════════════════════════════════
print("\n" + "=" * 70)
print("全部完成！")
print("=" * 70)
print(f"\n输出目录: {OUTDIR}/")
for f in sorted(os.listdir(OUTDIR)):
    print(f"  {f}")
best_auc = res_df.loc[res_df['AUC'].idxmax(), 'AUC']
print(f"\n最优模型: {best_name} (AUC={best_auc:.4f})")
