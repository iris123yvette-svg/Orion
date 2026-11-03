"""
青光眼检测 v3 — CLAHE + 384 + 5-Fold Ensemble
Colab T4 单notebook，路径写死，贴进去直接跑
"""

# ============================================================
# Cell 1: 安装 & 导入
# ============================================================
# !pip install -q scikit-learn

import os, zipfile, glob, time, random
import numpy as np
import pandas as pd
from PIL import Image
import cv2

import torch
import torch.nn as nn
from torch.utils.data import Dataset, DataLoader
from torch.cuda.amp import autocast, GradScaler
import torchvision.transforms as transforms
import torchvision.models as models
from sklearn.model_selection import StratifiedKFold
from sklearn.metrics import roc_auc_score

# ============================================================
# Cell 2: 配置（全部写死）
# ============================================================
class CFG:
    zip_path    = "/content/drive/MyDrive/glaucoma.zip"
    data_root   = "/content/data"
    save_dir    = "/content/drive/MyDrive"
    img_size    = 384          # v3: 用原始384分辨率，不再缩到224
    epochs      = 30
    patience    = 7
    lr          = 1e-4
    weight_decay = 1e-4
    batch_size  = 8            # T4 16GB，384分辨率需要小batch
    accumulation_steps = 3     # 梯度累积，等效batch_size=24
    num_workers = 2
    n_folds     = 5
    seed        = 42
    label_smoothing = 0.1
    dropout     = 0.3
    model_prefix = "b3_age_clahe384_v3"

IMAGENET_MEAN = [0.485, 0.456, 0.406]
IMAGENET_STD  = [0.229, 0.224, 0.225]

def seed_everything(seed):
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    torch.cuda.manual_seed_all(seed)
    torch.backends.cudnn.deterministic = True

seed_everything(CFG.seed)
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
print(f"Device: {device}")

# ============================================================
# Cell 3: 解压数据
# ============================================================
if not os.path.exists(CFG.data_root):
    os.makedirs(CFG.data_root, exist_ok=True)

def find_data_dir(root):
    for csv in glob.glob(os.path.join(root, "**", "train.csv"), recursive=True):
        return os.path.dirname(csv)
    return root

# 解压
if not glob.glob(os.path.join(CFG.data_root, "**", "train.csv"), recursive=True):
    print("解压中...")
    with zipfile.ZipFile(CFG.zip_path, 'r') as z:
        z.extractall(CFG.data_root)
    print("解压完成")

DATA_DIR = find_data_dir(CFG.data_root)
print(f"数据目录: {DATA_DIR}")

# ============================================================
# Cell 4: 加载标签 & 年龄标准化
# ============================================================
train_csv = pd.read_csv(os.path.join(DATA_DIR, "train.csv"))
print(f"原始列名: {list(train_csv.columns)}")

# 统一列名
if 'True_Label' in train_csv.columns:
    train_csv = train_csv.rename(columns={'True_Label': 'label', 'Image_name': 'id'})
elif 'Label' in train_csv.columns:
    train_csv = train_csv.rename(columns={'Label': 'label', 'Image_name': 'id'})

# 年龄处理
age_median = train_csv['Age'].median()
train_csv['Age'] = train_csv['Age'].fillna(age_median)
age_mean = train_csv['Age'].mean()
age_std  = train_csv['Age'].std()
train_csv['age_norm'] = (train_csv['Age'] - age_mean) / age_std

print(f"训练样本: {len(train_csv)}")
print(f"阳性比例: {train_csv['label'].mean():.4f}")
print(f"Age: mean={age_mean:.1f}, std={age_std:.1f}, median={age_median:.0f}")

# ============================================================
# Cell 5: CLAHE + Dataset + Model
# ============================================================

# --- CLAHE 预处理 ---
_clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))

def apply_clahe(pil_img):
    """对PIL图像做CLAHE光照均衡化"""
    img_np = np.array(pil_img)
    lab = cv2.cvtColor(img_np, cv2.COLOR_RGB2LAB)
    lab[:, :, 0] = _clahe.apply(lab[:, :, 0])
    img_np = cv2.cvtColor(lab, cv2.COLOR_LAB2RGB)
    return Image.fromarray(img_np)

# --- Transforms ---
train_transform = transforms.Compose([
    transforms.RandomResizedCrop(CFG.img_size, scale=(0.8, 1.0)),
    transforms.RandomHorizontalFlip(),
    transforms.RandomRotation(15),
    transforms.ColorJitter(0.2, 0.2, 0.2, 0.1),
    transforms.ToTensor(),
    transforms.Normalize(IMAGENET_MEAN, IMAGENET_STD),
])

val_transform = transforms.Compose([
    transforms.Resize((CFG.img_size, CFG.img_size)),
    transforms.ToTensor(),
    transforms.Normalize(IMAGENET_MEAN, IMAGENET_STD),
])

# --- Dataset ---
class GlaucomaDataset(Dataset):
    def __init__(self, df, img_dir, transform=None, use_clahe=True):
        self.df = df.reset_index(drop=True)
        self.img_dir = img_dir
        self.transform = transform
        self.use_clahe = use_clahe

    def __len__(self):
        return len(self.df)

    def __getitem__(self, idx):
        row = self.df.iloc[idx]
        img_path = os.path.join(self.img_dir, row['id'])
        if not os.path.splitext(img_path)[1]:
            img_path += '.jpg'
        img = Image.open(img_path).convert('RGB')

        # CLAHE
        if self.use_clahe:
            img = apply_clahe(img)

        if self.transform:
            img = self.transform(img)

        age = torch.tensor([row['age_norm']], dtype=torch.float32)

        if 'label' in row:
            label = torch.tensor(row['label'], dtype=torch.long)
            return img, age, label
        return img, age

# --- Model ---
class GlaucomaNet(nn.Module):
    def __init__(self, num_classes=2, dropout=0.3):
        super().__init__()
        backbone = models.efficientnet_b3(weights="IMAGENET1K_V1")
        self.features = backbone.features
        self.pool = nn.AdaptiveAvgPool2d(1)
        self.classifier = nn.Sequential(
            nn.Dropout(dropout),
            nn.Linear(1536 + 1, num_classes),
        )

    def forward(self, img, age):
        x = self.features(img)
        x = self.pool(x).flatten(1)
        x = torch.cat([x, age], dim=1)
        return self.classifier(x)

# ============================================================
# Cell 6: 5-Fold 训练
# ============================================================
train_img_dir = os.path.join(DATA_DIR, "train")
if not os.path.isdir(train_img_dir):
    train_img_dir = DATA_DIR

skf = StratifiedKFold(n_splits=CFG.n_folds, shuffle=True, random_state=CFG.seed)
fold_results = []

for fold, (train_idx, val_idx) in enumerate(skf.split(train_csv, train_csv['label'])):
    print(f"\n{'='*60}")
    print(f"Fold {fold} / {CFG.n_folds - 1}")
    print(f"{'='*60}")

    train_df = train_csv.iloc[train_idx]
    val_df   = train_csv.iloc[val_idx]
    print(f"Train: {len(train_df)} | Val: {len(val_df)} | Val阳性: {val_df['label'].mean():.4f}")

    train_ds = GlaucomaDataset(train_df, train_img_dir, train_transform, use_clahe=True)
    val_ds   = GlaucomaDataset(val_df,   train_img_dir, val_transform,   use_clahe=True)

    train_loader = DataLoader(train_ds, batch_size=CFG.batch_size, shuffle=True,
                              num_workers=CFG.num_workers, pin_memory=True, drop_last=True)
    val_loader   = DataLoader(val_ds,   batch_size=CFG.batch_size * 2, shuffle=False,
                              num_workers=CFG.num_workers, pin_memory=True)

    model = GlaucomaNet(dropout=CFG.dropout).to(device)
    optimizer = torch.optim.AdamW(model.parameters(), lr=CFG.lr, weight_decay=CFG.weight_decay)
    scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(optimizer, T_max=CFG.epochs)
    criterion = nn.CrossEntropyLoss(label_smoothing=CFG.label_smoothing)
    scaler = GradScaler()

    best_auc = 0
    patience_counter = 0
    save_path = os.path.join(CFG.save_dir, f"{CFG.model_prefix}_fold{fold}.pt")

    for epoch in range(CFG.epochs):
        # --- Train ---
        model.train()
        train_loss, train_correct, train_total = 0, 0, 0
        optimizer.zero_grad()

        for step, (imgs, ages, labels) in enumerate(train_loader):
            imgs, ages, labels = imgs.to(device), ages.to(device), labels.to(device)

            with torch.amp.autocast('cuda'):
                outputs = model(imgs, ages)
                loss = criterion(outputs, labels) / CFG.accumulation_steps

            scaler.scale(loss).backward()

            if (step + 1) % CFG.accumulation_steps == 0:
                scaler.step(optimizer)
                scaler.update()
                optimizer.zero_grad()

            train_loss += loss.item() * CFG.accumulation_steps * imgs.size(0)
            train_correct += (outputs.argmax(1) == labels).sum().item()
            train_total += imgs.size(0)

        # 处理最后不足accumulation_steps的梯度
        if (step + 1) % CFG.accumulation_steps != 0:
            scaler.step(optimizer)
            scaler.update()
            optimizer.zero_grad()

        scheduler.step()

        # --- Validate ---
        model.eval()
        val_loss, val_correct, val_total = 0, 0, 0
        val_probs, val_labels = [], []

        with torch.no_grad():
            for imgs, ages, labels in val_loader:
                imgs, ages, labels = imgs.to(device), ages.to(device), labels.to(device)

                with torch.amp.autocast('cuda'):
                    outputs = model(imgs, ages)
                    loss = criterion(outputs, labels)

                val_loss += loss.item() * imgs.size(0)
                val_correct += (outputs.argmax(1) == labels).sum().item()
                val_total += imgs.size(0)

                probs = torch.softmax(outputs, dim=1)[:, 1]
                val_probs.extend(probs.cpu().numpy())
                val_labels.extend(labels.cpu().numpy())

        val_auc = roc_auc_score(val_labels, val_probs)

        print(f"Epoch {epoch+1:02d}/{CFG.epochs} | "
              f"tr_loss {train_loss/train_total:.4f} acc {train_correct/train_total:.4f} | "
              f"val_loss {val_loss/val_total:.4f} acc {val_correct/val_total:.4f} "
              f"AUC {val_auc:.4f} | {int(time.time())}")

        # --- Early Stopping ---
        if val_auc > best_auc:
            best_auc = val_auc
            patience_counter = 0
            torch.save({
                'fold': fold,
                'epoch': epoch + 1,
                'model_state': model.state_dict(),
                'val_auc': val_auc,
                'img_size': CFG.img_size,
                'lr': CFG.lr,
                'age_mean': age_mean,
                'age_std': age_std,
                'age_median': age_median,
                'use_clahe': True,
            }, save_path)
            print(f"  ★ Best AUC: {val_auc:.4f} → saved {save_path}")
        else:
            patience_counter += 1
            if patience_counter >= CFG.patience:
                print(f"  Early stopping at epoch {epoch+1}")
                break

    print(f"Fold {fold} best AUC: {best_auc:.4f}")
    fold_results.append({'fold': fold, 'best_auc': best_auc})

print(f"\n{'='*60}")
print("5-Fold 训练完成")
for r in fold_results:
    print(f"  Fold {r['fold']}: {r['best_auc']:.4f}")
print(f"  Mean AUC: {np.mean([r['best_auc'] for r in fold_results]):.4f}")
print(f"{'='*60}")

# ============================================================
# Cell 7: Ensemble 推理 + 生成提交文件
# ============================================================
print("\n开始 Ensemble 推理...")

test_csv_path = os.path.join(DATA_DIR, "test.csv")
test_img_dir  = os.path.join(DATA_DIR, "test")
if not os.path.isdir(test_img_dir):
    test_img_dir = DATA_DIR

# 读测试集
if os.path.exists(test_csv_path):
    test_df = pd.read_csv(test_csv_path)
    if 'Image_name' in test_df.columns:
        test_df = test_df.rename(columns={'Image_name': 'id'})
    test_df['Age'] = test_df['Age'].fillna(age_median)
    test_df['age_norm'] = (test_df['Age'] - age_mean) / age_std
else:
    test_files = sorted(glob.glob(os.path.join(test_img_dir, "*.jpg")))
    test_df = pd.DataFrame({
        'id': [os.path.basename(f) for f in test_files],
        'Age': [age_median] * len(test_files),
        'age_norm': [0.0] * len(test_files),
    })

print(f"测试样本: {len(test_df)}")

test_ds = GlaucomaDataset(test_df, test_img_dir, val_transform, use_clahe=True)
test_loader = DataLoader(test_ds, batch_size=CFG.batch_size * 2, shuffle=False,
                         num_workers=CFG.num_workers, pin_memory=True)

all_fold_probs = []

for fold in range(CFG.n_folds):
    ckpt_path = os.path.join(CFG.save_dir, f"{CFG.model_prefix}_fold{fold}.pt")
    if not os.path.exists(ckpt_path):
        print(f"  Fold {fold} checkpoint不存在，跳过")
        continue

    ckpt = torch.load(ckpt_path, map_location=device)
    print(f"  Fold {fold}: epoch={ckpt['epoch']}, val_auc={ckpt['val_auc']:.4f}")

    model = GlaucomaNet(dropout=0.0).to(device)
    model.load_state_dict(ckpt['model_state'])
    model.eval()

    fold_probs = []
    with torch.no_grad():
        for batch in test_loader:
            imgs, ages = batch[0].to(device), batch[1].to(device)
            with torch.amp.autocast('cuda'):
                outputs = model(imgs, ages)
            probs = torch.softmax(outputs, dim=1)[:, 1]
            fold_probs.extend(probs.cpu().numpy())

    all_fold_probs.append(fold_probs)
    print(f"  Fold {fold} 推理完成")

# Ensemble: 平均
final_probs = np.mean(all_fold_probs, axis=0)
final_preds = (final_probs >= 0.5).astype(int)

# 生成提交CSV
submit_df = pd.DataFrame({
    'Image_name': test_df['id'],
    'Probability': final_probs,
    'Pred_Label': final_preds,
})

submit_path = os.path.join(CFG.save_dir, f"submit_{CFG.model_prefix}_ensemble.csv")
submit_df.to_csv(submit_path, index=False, encoding='utf-8')

print(f"\n提交文件: {submit_path}")
print(f"样本数: {len(submit_df)}")
print(f"Probability 范围: {final_probs.min():.4f} ~ {final_probs.max():.4f}")
print(f"Pred_Label=1 比例: {final_preds.mean():.4f}")
print(f"使用 {len(all_fold_probs)} 个fold的ensemble")
print("Done!")
