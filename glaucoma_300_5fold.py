"""
青光眼检测 — 300 resize + 5-Fold Ensemble
基于0.9826最高分代码，只加了5折交叉验证
Colab T4，贴进去直接跑
"""

# ============================================================
# Cell 1: 挂载Drive + 解压（和原来一样）
# ============================================================
# from google.colab import drive
# drive.mount('/content/drive')
# import zipfile
# with zipfile.ZipFile('/content/drive/MyDrive/glaucoma_first_resized300.zip') as z:
#     z.extractall('/content/glaucoma_data')

# ============================================================
# Cell 2: 5-Fold 训练
# ============================================================
import os, random, time, glob
import numpy as np
import torch
import pandas as pd
from PIL import Image
from torch.utils.data import Dataset, DataLoader
import torchvision.transforms as T
from torchvision import models
import torch.nn as nn
import torch.optim as optim
from torch.optim.lr_scheduler import CosineAnnealingWarmRestarts
from torch.amp import autocast, GradScaler
from sklearn.model_selection import StratifiedKFold
from sklearn.metrics import roc_auc_score, average_precision_score

def seed_everything(seed=42):
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    torch.cuda.manual_seed_all(seed)
    torch.backends.cudnn.deterministic = True

seed_everything(42)
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
print(f"设备: {device}")

# ===================== 配置 =====================
data_dir = "/content/glaucoma_data/glaucoma_first_resized300"
save_dir = "/content/drive/MyDrive"

batch_size = 8
img_size = 300
epochs = 25
pos_weight_value = 30.0
lr = 3e-4
n_folds = 5
patience = 5

# ===================== 合并 train + valid =====================
train_csv = pd.read_csv(os.path.join(data_dir, "train.csv"))
train_csv["_folder"] = "train"
val_csv = pd.read_csv(os.path.join(data_dir, "valid.csv"))
val_csv["_folder"] = "valid"

all_df = pd.concat([train_csv, val_csv], ignore_index=True)
print(f"合并数据: {len(all_df)} 张 | 阳性率: {all_df['True_Label'].mean():.4f}")

# ===================== Dataset =====================
class GlaucomaDataset(Dataset):
    def __init__(self, df, data_dir, transform=None):
        self.df = df.reset_index(drop=True)
        self.data_dir = data_dir
        self.transform = transform

    def __len__(self):
        return len(self.df)

    def __getitem__(self, idx):
        row = self.df.iloc[idx]
        img_name = row["Image_name"].replace(".jpg", ".JPG")
        label = row["True_Label"]
        folder = row["_folder"]

        img_path = os.path.join(self.data_dir, folder, img_name)
        if not os.path.exists(img_path):
            for f in ["train", "valid"]:
                alt = os.path.join(self.data_dir, f, img_name)
                if os.path.exists(alt):
                    img_path = alt
                    break

        image = Image.open(img_path).convert("RGB")
        if self.transform:
            image = self.transform(image)
        return image, torch.tensor(label, dtype=torch.float32)

# ===================== 数据增强（和原来完全一样）=====================
train_transform = T.Compose([
    T.Resize((img_size, img_size)),
    T.RandomHorizontalFlip(p=0.5),
    T.RandomVerticalFlip(p=0.5),
    T.RandomRotation(20),
    T.RandomAffine(degrees=0, translate=(0.1, 0.1), scale=(0.9, 1.1)),
    T.ColorJitter(brightness=0.3, contrast=0.3, saturation=0.2, hue=0.05),
    T.ToTensor(),
    T.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
    T.RandomErasing(p=0.2, scale=(0.02, 0.15)),
])

val_transform = T.Compose([
    T.Resize((img_size, img_size)),
    T.ToTensor(),
    T.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
])

# ===================== 5-Fold 训练 =====================
skf = StratifiedKFold(n_splits=n_folds, shuffle=True, random_state=42)
fold_results = []

for fold, (train_idx, val_idx) in enumerate(skf.split(all_df, all_df["True_Label"])):
    print(f"\n{'='*60}")
    print(f"Fold {fold} / {n_folds - 1}")
    print(f"{'='*60}")

    train_df = all_df.iloc[train_idx]
    val_df = all_df.iloc[val_idx]
    print(f"Train: {len(train_df)} | Val: {len(val_df)} | Val阳性: {val_df['True_Label'].mean():.4f}")

    train_ds = GlaucomaDataset(train_df, data_dir, train_transform)
    val_ds = GlaucomaDataset(val_df, data_dir, val_transform)

    train_loader = DataLoader(train_ds, batch_size=batch_size, shuffle=True,
                              num_workers=2, pin_memory=True, drop_last=True)
    val_loader = DataLoader(val_ds, batch_size=batch_size * 2, shuffle=False,
                            num_workers=2, pin_memory=True)

    # --- Model ---
    model = models.efficientnet_b3(weights=models.EfficientNet_B3_Weights.DEFAULT)
    in_features = model.classifier[1].in_features
    model.classifier = nn.Sequential(
        nn.Dropout(p=0.4),
        nn.Linear(in_features, 1),
    )
    model = model.to(device)

    # --- Loss + Optimizer ---
    pos_weight = torch.tensor([pos_weight_value]).to(device)
    criterion = nn.BCEWithLogitsLoss(pos_weight=pos_weight)
    optimizer = optim.AdamW(model.parameters(), lr=lr, weight_decay=1e-4)
    scheduler = CosineAnnealingWarmRestarts(optimizer, T_0=5, T_mult=2, eta_min=1e-6)
    scaler = GradScaler("cuda")

    best_auroc = 0
    no_improve = 0
    save_path = os.path.join(save_dir, f"b3_300_fold{fold}.pth")

    for epoch in range(epochs):
        # --- Train ---
        model.train()
        train_loss = 0.0
        for imgs, labels in train_loader:
            imgs = imgs.to(device, non_blocking=True)
            labels = labels.to(device, non_blocking=True).unsqueeze(1)

            optimizer.zero_grad()
            with autocast("cuda"):
                logits = model(imgs)
                loss = criterion(logits, labels)
            scaler.scale(loss).backward()
            scaler.unscale_(optimizer)
            torch.nn.utils.clip_grad_norm_(model.parameters(), max_norm=1.0)
            scaler.step(optimizer)
            scaler.update()

            train_loss += loss.item()

        scheduler.step()
        train_loss /= len(train_loader)

        # --- Validate ---
        model.eval()
        val_loss = 0.0
        all_preds = []
        all_labels = []
        with torch.no_grad():
            for imgs, labels in val_loader:
                imgs = imgs.to(device, non_blocking=True)
                labels = labels.to(device, non_blocking=True).unsqueeze(1)
                logits = model(imgs.float())
                loss = criterion(logits, labels)
                val_loss += loss.item()
                probs = torch.sigmoid(logits.float()).cpu().numpy()
                all_preds.extend(probs.flatten())
                all_labels.extend(labels.cpu().numpy().flatten())

        val_loss /= len(val_loader)
        val_auroc = roc_auc_score(all_labels, all_preds)
        val_auprc = average_precision_score(all_labels, all_preds)
        current_lr = optimizer.param_groups[0]['lr']

        print(f"Epoch [{epoch+1:02d}/{epochs}] | LR:{current_lr:.6f} | "
              f"Train Loss:{train_loss:.4f} | Val Loss:{val_loss:.4f} | "
              f"AUROC:{val_auroc:.4f} | AUPRC:{val_auprc:.4f}")

        if val_auroc > best_auroc:
            best_auroc = val_auroc
            no_improve = 0
            torch.save(model.state_dict(), save_path)
            print(f"  >> Fold {fold} Best AUROC: {val_auroc:.4f} → {save_path}")
        else:
            no_improve += 1
            if no_improve >= patience:
                print(f"  Early stopping at epoch {epoch+1}")
                break

    print(f"Fold {fold} best AUROC: {best_auroc:.4f}")
    fold_results.append({"fold": fold, "best_auroc": best_auroc})

print(f"\n{'='*60}")
print("5-Fold 训练完成")
for r in fold_results:
    print(f"  Fold {r['fold']}: {r['best_auroc']:.4f}")
print(f"  Mean AUC: {np.mean([r['best_auroc'] for r in fold_results]):.4f}")
print(f"{'='*60}")


# ============================================================
# Cell 3: Ensemble 推理 + 提交
# ============================================================
print("\n开始 Ensemble 推理...")

test_csv_path = os.path.join(data_dir, "test.csv")
test_df = pd.read_csv(test_csv_path)
if "Image_name" not in test_df.columns:
    test_df = test_df.rename(columns={test_df.columns[0]: "Image_name"})

test_img_dir = os.path.join(data_dir, "test")
if not os.path.isdir(test_img_dir):
    test_img_dir = data_dir

print(f"测试样本: {len(test_df)}")

class TestDataset(Dataset):
    def __init__(self, df, img_dir, transform):
        self.df = df.reset_index(drop=True)
        self.img_dir = img_dir
        self.transform = transform

    def __len__(self):
        return len(self.df)

    def __getitem__(self, idx):
        img_name = self.df.iloc[idx]["Image_name"].replace(".jpg", ".JPG")
        img_path = os.path.join(self.img_dir, img_name)
        image = Image.open(img_path).convert("RGB")
        if self.transform:
            image = self.transform(image)
        return image

test_ds = TestDataset(test_df, test_img_dir, val_transform)
test_loader = DataLoader(test_ds, batch_size=batch_size * 2, shuffle=False,
                         num_workers=2, pin_memory=True)

all_fold_probs = []

for fold in range(n_folds):
    ckpt_path = os.path.join(save_dir, f"b3_300_fold{fold}.pth")
    if not os.path.exists(ckpt_path):
        print(f"  Fold {fold} checkpoint不存在，跳过")
        continue

    model = models.efficientnet_b3(weights=None)
    in_features = model.classifier[1].in_features
    model.classifier = nn.Sequential(
        nn.Dropout(p=0.0),
        nn.Linear(in_features, 1),
    )
    model.load_state_dict(torch.load(ckpt_path, map_location=device))
    model = model.to(device)
    model.eval()

    fold_probs = []
    with torch.no_grad():
        for imgs in test_loader:
            imgs = imgs.to(device)
            logits = model(imgs.float())
            probs = torch.sigmoid(logits.float()).cpu().numpy()
            fold_probs.extend(probs.flatten())

    all_fold_probs.append(fold_probs)
    print(f"  Fold {fold} 推理完成")

final_probs = np.mean(all_fold_probs, axis=0)

# 用验证集找的最优阈值，或者直接扫
best_thresh = 0.5
for t in np.arange(0.10, 0.90, 0.01):
    pred_rate = (final_probs >= t).mean()
    if abs(pred_rate - 0.032) < abs((final_probs >= best_thresh).mean() - 0.032):
        best_thresh = t

final_preds = (final_probs >= best_thresh).astype(int)
pred_rate = final_preds.mean()

submit_df = pd.DataFrame({
    "Image_name": test_df["Image_name"],
    "Probability": final_probs,
    "Pred_Label": final_preds,
})

submit_path = os.path.join(save_dir, "submit_300_5fold.csv")
submit_df.to_csv(submit_path, index=False, encoding="utf-8")

print(f"\n阈值: {best_thresh:.2f}")
print(f"阳性率: {pred_rate:.4f} ({final_preds.sum()}/{len(final_preds)})")
print(f"Probability 范围: {final_probs.min():.4f} ~ {final_probs.max():.4f}")
print(f"使用 {len(all_fold_probs)} 个fold")
print(f"提交文件: {submit_path}")
print("Done!")
