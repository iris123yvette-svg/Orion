# ===================== Cell 1: 挂载Drive + 解压数据 =====================
# 和之前一样，先跑这个cell

from google.colab import drive
drive.mount('/content/drive')

import zipfile
import os

zip_path = "/content/drive/MyDrive/glaucoma_first_resized300.zip"
extract_path = "/content/glaucoma_data"

if not os.path.exists(extract_path):
    print("解压中...")
    with zipfile.ZipFile(zip_path, 'r') as z:
        z.extractall(extract_path)
    print("解压完成！")
else:
    print("数据已存在，跳过解压")

# ===================== Cell 2: 5-Fold训练 =====================

import os
import torch
import pandas as pd
import numpy as np
from PIL import Image
from torch.utils.data import Dataset, DataLoader, Subset
import torchvision.transforms as T
from torchvision import models
import torch.nn as nn
import torch.optim as optim
from torch.optim.lr_scheduler import CosineAnnealingWarmRestarts
from torch.amp import autocast, GradScaler
from sklearn.metrics import roc_auc_score, average_precision_score
from sklearn.model_selection import KFold


class GlaucomaDataset(Dataset):
    def __init__(self, df, data_dir, img_folder, transform=None):
        self.df = df
        self.data_dir = data_dir
        self.img_folder = img_folder
        self.transform = transform

    def __len__(self):
        return len(self.df)

    def __getitem__(self, idx):
        row = self.df.iloc[idx]
        img_name = row["Image_name"]
        label = row["True_Label"]
        img_path = os.path.join(self.data_dir, self.img_folder, img_name)
        try:
            image = Image.open(img_path).convert("RGB")
            if self.transform is not None:
                image = self.transform(image)
            return image, torch.tensor(label, dtype=torch.float32)
        except Exception as e:
            print(f"图片读取失败：{img_path}, {e}")
            return self.__getitem__((idx + 1) % len(self))


data_dir = "/content/glaucoma_data"
img_size = 300
batch_size = 8
epochs = 25
pos_weight_value = 30.0
lr = 3e-4
n_splits = 5
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
print(f"设备: {device}")

# 合并train和valid为一个大数据集
train_df = pd.read_csv(os.path.join(data_dir, "train.csv"))
val_df = pd.read_csv(os.path.join(data_dir, "valid.csv"))
all_df = pd.concat([train_df, val_df], ignore_index=True)
print(f"总样本数: {len(all_df)}（train {len(train_df)} + valid {len(val_df)}）")

# 把所有图片统一放到train文件夹的逻辑：用lookup找图片实际位置
def find_image(img_name, data_dir):
    for folder in ["train", "valid"]:
        path = os.path.join(data_dir, folder, img_name)
        if os.path.exists(path):
            return folder
    return "train"


class FlexDataset(Dataset):
    def __init__(self, df, data_dir, transform=None):
        self.df = df
        self.data_dir = data_dir
        self.transform = transform
        self.folder_cache = {}
        for _, row in df.iterrows():
            name = row["Image_name"]
            if name not in self.folder_cache:
                self.folder_cache[name] = find_image(name, data_dir)

    def __len__(self):
        return len(self.df)

    def __getitem__(self, idx):
        row = self.df.iloc[idx]
        img_name = row["Image_name"]
        folder = self.folder_cache[img_name]
        img_path = os.path.join(self.data_dir, folder, img_name)
        try:
            image = Image.open(img_path).convert("RGB")
            if self.transform is not None:
                image = self.transform(image)
            return image, torch.tensor(row["True_Label"], dtype=torch.float32)
        except Exception as e:
            print(f"图片读取失败：{img_path}, {e}")
            return self.__getitem__((idx + 1) % len(self))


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

# 5-Fold交叉验证
kf = KFold(n_splits=n_splits, shuffle=True, random_state=42)
fold_results = []

for fold, (train_idx, val_idx) in enumerate(kf.split(all_df)):
    print(f"\n{'='*50}")
    print(f"Fold {fold+1}/{n_splits}")
    print(f"{'='*50}")

    train_fold_df = all_df.iloc[train_idx].reset_index(drop=True)
    val_fold_df = all_df.iloc[val_idx].reset_index(drop=True)

    train_dataset = FlexDataset(train_fold_df, data_dir, transform=train_transform)
    val_dataset = FlexDataset(val_fold_df, data_dir, transform=val_transform)

    print(f"训练: {len(train_dataset)} | 验证: {len(val_dataset)}")

    train_loader = DataLoader(train_dataset, batch_size=batch_size, shuffle=True, num_workers=2, pin_memory=True)
    val_loader = DataLoader(val_dataset, batch_size=batch_size, shuffle=False, num_workers=2, pin_memory=True)

    model = models.efficientnet_b3(weights=models.EfficientNet_B3_Weights.DEFAULT)
    in_features = model.classifier[1].in_features
    model.classifier = nn.Sequential(
        nn.Dropout(p=0.4),
        nn.Linear(in_features, 1),
    )
    model = model.to(device)

    pos_weight = torch.tensor([pos_weight_value]).to(device)
    criterion = nn.BCEWithLogitsLoss(pos_weight=pos_weight)
    optimizer = optim.AdamW(model.parameters(), lr=lr, weight_decay=1e-4)
    scheduler = CosineAnnealingWarmRestarts(optimizer, T_0=5, T_mult=2, eta_min=1e-6)
    scaler = GradScaler("cuda")

    best_auroc = 0
    patience = 5
    no_improve = 0
    save_path = f"/content/drive/MyDrive/best_model_b3_fold{fold+1}.pth"

    for epoch in range(epochs):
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

        model.eval()
        val_loss = 0.0
        all_preds = []
        all_labels = []
        with torch.no_grad():
            for imgs, labels in val_loader:
                imgs = imgs.to(device, non_blocking=True)
                labels = labels.to(device, non_blocking=True).unsqueeze(1)
                with autocast("cuda"):
                    logits = model(imgs)
                    loss = criterion(logits, labels)
                val_loss += loss.item()
                probs = torch.sigmoid(logits.float()).cpu().numpy()
                all_preds.extend(probs.flatten())
                all_labels.extend(labels.cpu().numpy().flatten())

        val_loss /= len(val_loader)
        val_auroc = roc_auc_score(all_labels, all_preds)
        current_lr = optimizer.param_groups[0]['lr']
        print(f"  Epoch [{epoch+1}/{epochs}] LR:{current_lr:.6f} Train:{train_loss:.4f} Val:{val_loss:.4f} AUROC:{val_auroc:.4f}")

        if val_auroc > best_auroc:
            best_auroc = val_auroc
            no_improve = 0
            torch.save(model.state_dict(), save_path)
            print(f"  >> 保存 Fold{fold+1} 最佳 AUROC:{val_auroc:.4f}")
        else:
            no_improve += 1
            if no_improve >= patience:
                print(f"  Early stopping at epoch {epoch+1}")
                break

    fold_results.append(best_auroc)
    print(f"Fold {fold+1} 最佳 AUROC: {best_auroc:.4f}")

print(f"\n{'='*50}")
print(f"5-Fold 平均 AUROC: {np.mean(fold_results):.4f} ± {np.std(fold_results):.4f}")
print(f"各fold: {[f'{x:.4f}' for x in fold_results]}")
print(f"模型已保存到 Drive: best_model_b3_fold1~5.pth")
