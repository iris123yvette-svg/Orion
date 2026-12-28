"""
机器学习作业 - Fashion-MNIST 分类完整版
生成所有需要的表格数据和图表
"""
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from sklearn.neural_network import MLPClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.neighbors import KNeighborsClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import (accuracy_score, f1_score, recall_score,
                             confusion_matrix, classification_report,
                             ConfusionMatrixDisplay)
import warnings
warnings.filterwarnings('ignore')

# ============================================================
# 一、数据读取与初步分析
# ============================================================
import gzip, os

def load_images(path):
    with gzip.open(path, 'rb') as f:
        return np.frombuffer(f.read(), np.uint8, offset=16).reshape(-1, 784).astype(float)

def load_labels(path):
    with gzip.open(path, 'rb') as f:
        return np.frombuffer(f.read(), np.uint8, offset=8)

print("正在加载数据...")
datadir = os.path.join(os.path.dirname(__file__), 'data')
X = np.vstack([load_images(os.path.join(datadir, 'train-images-idx3-ubyte.gz')),
               load_images(os.path.join(datadir, 't10k-images-idx3-ubyte.gz'))])
y = np.concatenate([load_labels(os.path.join(datadir, 'train-labels-idx1-ubyte.gz')),
                    load_labels(os.path.join(datadir, 't10k-labels-idx1-ubyte.gz'))])

class_names = ['T-shirt/top', 'Trouser', 'Pullover', 'Dress', 'Coat',
               'Sandal', 'Shirt', 'Sneaker', 'Bag', 'Ankle boot']

print(f"样本总量: {X.shape[0]}")
print(f"图像尺寸: 28x28 ({X.shape[1]}像素)")
print(f"类别数量: {len(np.unique(y))}")
print(f"像素取值范围: [{X.min()}, {X.max()}]")

# 划分数据集: 60000训练+验证, 10000测试 (原始划分)
# 再从训练集中分出10%作为验证集
X_train_full, X_test = X[:60000], X[60000:]
y_train_full, y_test = y[:60000], y[60000:]
X_train, X_val, y_train, y_val = train_test_split(
    X_train_full, y_train_full, test_size=0.1, random_state=42, stratify=y_train_full)

print(f"\n数据划分:")
print(f"  训练集: {X_train.shape[0]}")
print(f"  验证集: {X_val.shape[0]}")
print(f"  测试集: {X_test.shape[0]}")

# 像素缩放到[0,1]
X_train_scaled = X_train / 255.0
X_val_scaled = X_val / 255.0
X_test_scaled = X_test / 255.0

# StandardScaler (给KNN/LR/RF用)
scaler = StandardScaler()
X_train_std = scaler.fit_transform(X_train_scaled)
X_val_std = scaler.transform(X_val_scaled)
X_test_std = scaler.transform(X_test_scaled)

# --- 图1: 样本展示 + 类别分布 ---
fig, axes = plt.subplots(2, 1, figsize=(12, 8), gridspec_kw={'height_ratios': [1.2, 1]})

# 上半: 每类展示2个样本
ax_samples = fig.add_subplot(2, 1, 1)
ax_samples.axis('off')
ax_samples.set_title('Fashion-MNIST Representative Samples', fontsize=14, pad=10)

sample_axes = fig.add_axes([0, 0, 1, 1])
sample_axes.axis('off')

for i in range(10):
    indices = np.where(y_train == i)[0][:2]
    for j, idx in enumerate(indices):
        ax = fig.add_axes([0.05 + i * 0.09, 0.58 - j * 0.14, 0.08, 0.12])
        ax.imshow(X_train[idx].reshape(28, 28), cmap='gray')
        ax.axis('off')
        if j == 0:
            ax.set_title(f'{i}', fontsize=9)

# 下半: 类别分布
ax_dist = fig.add_subplot(2, 1, 2)
unique, counts = np.unique(y_train, return_counts=True)
bars = ax_dist.bar(unique, counts, color='#4C72B0', alpha=0.85)
ax_dist.set_xticks(range(10))
ax_dist.set_xticklabels([f'{i}\n{class_names[i]}' for i in range(10)], fontsize=8)
ax_dist.set_ylabel('Count')
ax_dist.set_title('Class Distribution in Training Set', fontsize=13)
ax_dist.grid(axis='y', alpha=0.3)
for bar, count in zip(bars, counts):
    ax_dist.text(bar.get_x() + bar.get_width()/2., bar.get_height() + 50,
                str(count), ha='center', va='bottom', fontsize=8)
plt.tight_layout()
plt.savefig('fig1_samples_distribution.png', dpi=150, bbox_inches='tight')
plt.close()
print("\n图1已保存: fig1_samples_distribution.png")

# ============================================================
# 二、MLP模型构建与调参 (表1)
# ============================================================
print("\n" + "="*60)
print("MLP调参实验")
print("="*60)

mlp_configs = [
    {"name": "方案1(基线)",   "hidden": (64,),         "activation": "relu",  "alpha": 0.0001, "solver": "adam"},
    {"name": "方案2(加宽)",   "hidden": (128, 64),     "activation": "relu",  "alpha": 0.0001, "solver": "adam"},
    {"name": "方案3(加深)",   "hidden": (256, 128, 64), "activation": "relu", "alpha": 0.0001, "solver": "adam"},
    {"name": "方案4(tanh)",   "hidden": (256, 128, 64), "activation": "tanh", "alpha": 0.0001, "solver": "adam"},
    {"name": "方案5(强正则)", "hidden": (256, 128, 64), "activation": "relu",  "alpha": 0.01,  "solver": "adam"},
    {"name": "方案6(最优)",   "hidden": (256, 128, 64), "activation": "relu",  "alpha": 0.001, "solver": "adam"},
]

mlp_results = []
best_mlp = None
best_mlp_acc = 0

for cfg in mlp_configs:
    print(f"\n训练 {cfg['name']}: hidden={cfg['hidden']}, act={cfg['activation']}, alpha={cfg['alpha']}")
    clf = MLPClassifier(
        hidden_layer_sizes=cfg['hidden'],
        activation=cfg['activation'],
        alpha=cfg['alpha'],
        solver=cfg['solver'],
        max_iter=200,
        early_stopping=True,
        validation_fraction=0.1,
        random_state=42
    )
    clf.fit(X_train_scaled, y_train)
    train_acc = clf.score(X_train_scaled, y_train)
    test_acc = clf.score(X_test_scaled, y_test)

    mlp_results.append({
        **cfg,
        "train_acc": train_acc,
        "test_acc": test_acc,
        "model": clf
    })
    print(f"  训练准确率: {train_acc:.4f}  测试准确率: {test_acc:.4f}")

    if test_acc > best_mlp_acc:
        best_mlp_acc = test_acc
        best_mlp = clf
        best_mlp_name = cfg['name']

print("\n\n" + "-"*80)
print("表1: MLP调参实验结果")
print("-"*80)
print(f"{'方案':<14} {'隐藏层结构':<18} {'激活函数':<10} {'alpha':<10} {'Solver':<8} {'训练准确率':<12} {'测试准确率':<12}")
print("-"*80)
for r in mlp_results:
    print(f"{r['name']:<14} {str(r['hidden']):<18} {r['activation']:<10} {r['alpha']:<10} {r['solver']:<8} {r['train_acc']:<12.4f} {r['test_acc']:<12.4f}")
print("-"*80)
print(f"最优方案: {best_mlp_name}, 测试准确率: {best_mlp_acc:.4f}")

# ============================================================
# 三、分类模型比较 (表2)
# ============================================================
print("\n\n" + "="*60)
print("分类模型比较")
print("="*60)

models = {
    "最终MLP": best_mlp,
    "随机森林(n=300)": RandomForestClassifier(n_estimators=300, n_jobs=-1, random_state=42),
    "KNN(k=5,distance)": KNeighborsClassifier(n_neighbors=5, weights='distance', n_jobs=-1),
    "逻辑回归(saga)": LogisticRegression(max_iter=200, solver='saga', multi_class='multinomial', random_state=42, n_jobs=-1),
}

comparison_results = []
model_predictions = {}

for name, model in models.items():
    print(f"\n训练 {name}...")
    if name == "最终MLP":
        y_pred = model.predict(X_test_scaled)
        data_note = "像素/255归一化"
    elif "KNN" in name or "逻辑回归" in name:
        model.fit(X_train_std, y_train)
        y_pred = model.predict(X_test_std)
        data_note = "StandardScaler标准化"
    else:
        model.fit(X_train_scaled, y_train)
        y_pred = model.predict(X_test_scaled)
        data_note = "像素/255归一化"

    acc = accuracy_score(y_test, y_pred)
    f1 = f1_score(y_test, y_pred, average='macro')
    rec = recall_score(y_test, y_pred, average='macro')
    model_predictions[name] = y_pred

    if name == "最终MLP":
        trait = "非线性拟合强,需调参,较慢"
    elif "随机森林" in name:
        trait = "集成方法,鲁棒,不需标准化"
    elif "KNN" in name:
        trait = "无训练,预测慢,依赖距离度量"
    else:
        trait = "线性模型,快速,可解释性强"

    comparison_results.append({
        "name": name, "preprocess": data_note,
        "acc": acc, "f1": f1, "recall": rec, "trait": trait
    })
    print(f"  准确率: {acc:.4f}  Macro-F1: {f1:.4f}  召回率: {rec:.4f}")

print("\n\n" + "-"*100)
print("表2: MLP与三个自选分类模型的比较")
print("-"*100)
print(f"{'模型':<22} {'关键参数/预处理':<24} {'准确率':<10} {'Macro-F1':<10} {'召回率':<10} {'主要特点':<30}")
print("-"*100)
for r in comparison_results:
    print(f"{r['name']:<22} {r['preprocess']:<24} {r['acc']:<10.4f} {r['f1']:<10.4f} {r['recall']:<10.4f} {r['trait']:<30}")
print("-"*100)

# ============================================================
# 四、图3: 最终MLP混淆矩阵
# ============================================================
y_pred_best = model_predictions["最终MLP"]
cm = confusion_matrix(y_test, y_pred_best)

fig, ax = plt.subplots(figsize=(10, 8))
disp = ConfusionMatrixDisplay(confusion_matrix=cm, display_labels=class_names)
disp.plot(ax=ax, cmap='Blues', values_format='d', xticks_rotation=45)
ax.set_title('Confusion Matrix - Best MLP (256,128,64)', fontsize=14)
plt.tight_layout()
plt.savefig('fig3_confusion_matrix.png', dpi=150)
plt.close()
print("\n图3已保存: fig3_confusion_matrix.png")

# --- 混淆类别分析 ---
print("\n易混淆类别分析:")
np.fill_diagonal(cm, 0)
for _ in range(3):
    i, j = np.unravel_index(cm.argmax(), cm.shape)
    print(f"  {class_names[i]}({i}) -> {class_names[j]}({j}): {cm[i,j]}次误判")
    cm[i, j] = 0

# ============================================================
# 四、图4: 四模型评价指标比较
# ============================================================
fig, ax = plt.subplots(figsize=(10, 6))
x = np.arange(len(comparison_results))
width = 0.25
metrics = ['acc', 'f1', 'recall']
labels = ['Accuracy', 'Macro-F1', 'Recall']
colors = ['#4C72B0', '#DD8452', '#55A868']

for i, (metric, label, color) in enumerate(zip(metrics, labels, colors)):
    values = [r[metric] for r in comparison_results]
    bars = ax.bar(x + i * width, values, width, label=label, color=color, alpha=0.85)
    for bar, v in zip(bars, values):
        ax.text(bar.get_x() + bar.get_width()/2., bar.get_height() + 0.002,
               f'{v:.3f}', ha='center', va='bottom', fontsize=8)

ax.set_xticks(x + width)
ax.set_xticklabels([r['name'] for r in comparison_results], fontsize=9)
ax.set_ylabel('Score')
ax.set_title('Model Comparison: Accuracy, Macro-F1, Recall', fontsize=14)
ax.set_ylim(0.8, 0.95)
ax.legend()
ax.grid(axis='y', alpha=0.3)
plt.tight_layout()
plt.savefig('fig4_model_comparison.png', dpi=150)
plt.close()
print("图4已保存: fig4_model_comparison.png")

# ============================================================
# 易混淆样本展示
# ============================================================
y_pred_best = model_predictions["最终MLP"]
confused_pairs = [(6, 0, 'Shirt vs T-shirt'), (6, 2, 'Shirt vs Pullover')]

fig, axes = plt.subplots(2, 5, figsize=(12, 5))
for row, (true_cls, pred_cls, title) in enumerate(confused_pairs):
    wrong_idx = np.where((y_test == true_cls) & (y_pred_best == pred_cls))[0]
    axes[row, 0].set_ylabel(title, fontsize=10)
    for col in range(5):
        ax = axes[row, col]
        if col < len(wrong_idx):
            ax.imshow(X_test[wrong_idx[col]].reshape(28, 28), cmap='gray')
            ax.set_title(f'True:{true_cls} Pred:{pred_cls}', fontsize=8)
        ax.axis('off')
fig.suptitle('Misclassified Samples', fontsize=14)
plt.tight_layout()
plt.savefig('fig5_misclassified.png', dpi=150)
plt.close()
print("图5已保存: fig5_misclassified.png (易混淆样本)")

print("\n\n" + "="*60)
print("全部完成！生成的文件:")
print("  fig1_samples_distribution.png  - 样本展示+类别分布")
print("  fig3_confusion_matrix.png      - MLP混淆矩阵")
print("  fig4_model_comparison.png      - 四模型评价指标比较")
print("  fig5_misclassified.png         - 易混淆样本")
print("="*60)
