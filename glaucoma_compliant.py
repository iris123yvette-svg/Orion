"""
青光眼检测 — 合规版
只用train.csv训练，固定epoch，提交last checkpoint
验证集仅用于观察指标，不参与任何模型选择
"""

import os, random, time
import numpy as np
import torch
import pandas as pd
from PIL import Image
from torch.utils.data import Dataset, DataLoader
import torchvision.transforms as T
from torchvision import models
import torch.nn as nn
import torch.optim as optim
from torch.amp import autocast, GradScaler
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
data_dir = "/content/data/glaucoma_first"
save_dir = "/content/drive/MyDrive"
batch_size = 8
img_size = 384
epochs = 15
pos_weight_value = 30.0
lr = 3e-4

save_path = os.path.join(save_dir, f"b3_{img_size}_compliant_last.pth")

# ===================== 读取数据（严格分开）=====================
train_csv = pd.read_csv(os.path.join(data_dir, "train.csv"))
train_csv["_folder"] = "train"
val_csv = pd.read_csv(os.path.join(data_dir, "valid.csv"))
val_csv["_folder"] = "valid"

print(f"训练集: {len(train_csv)} 张 | 阳性率: {train_csv['True_Label'].mean():.4f}")
print(f"验证集: {len(val_csv)} 张 | 阳性率: {val_csv['True_Label'].mean():.4f}")


# ===================== Dataset =====================
class GlaucomaDataset(Dataset):
    def __init__(self, df, data_dir, transform=None):
        self.df = df.reset_index(drop=True)
        self.data_dir = data_dir
        self.transform = transform
        self.file_index = {}
        for folder in ["train", "valid", "test"]:
            fd = os.path.join(data_dir, folder)
            if os.path.isdir(fd):
                for f in os.listdir(fd):
                    self.file_index[f.lower()] = os.path.join(fd, f)

    def __len__(self):
        return len(self.df)

    def _find_image(self, img_name, folder):
        p = os.path.join(self.data_dir, folder, img_name)
        if os.path.exists(p):
            return p
        key = img_name.lower()
        if key in self.file_index:
            return self.file_index[key]
        base = os.path.splitext(img_name)[0]
        for ext in [".jpg", ".JPG", ".jpeg", ".JPEG", ".png", ".PNG"]:
            alt = os.path.join(self.data_dir, folder, base + ext)
            if os.path.exists(alt):
                return alt
        return None

    def __getitem__(self, idx):
        row = self.df.iloc[idx]
        label = row["True_Label"]
        folder = row["_folder"]

        img_path = self._find_image(row["Image_name"], folder)
        if img_path is None:
            raise FileNotFoundError(
                f"找不到图片: {row['Image_name']} (folder={folder})")

        image = Image.open(img_path).convert("RGB")
        if self.transform:
            image = self.transform(image)
        return image, torch.tensor(label, dtype=torch.float32)


# ===================== 数据增强 =====================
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

# ===================== DataLoader =====================
train_ds = GlaucomaDataset(train_csv, data_dir, train_transform)
val_ds = GlaucomaDataset(val_csv, data_dir, val_transform)

train_loader = DataLoader(train_ds, batch_size=batch_size, shuffle=True,
                          num_workers=2, pin_memory=True, drop_last=True)
val_loader = DataLoader(val_ds, batch_size=batch_size * 2, shuffle=False,
                        num_workers=2, pin_memory=True)

# ===================== Model =====================
model = models.efficientnet_b3(weights=models.EfficientNet_B3_Weights.DEFAULT)
in_features = model.classifier[1].in_features
model.classifier = nn.Sequential(
    nn.Dropout(p=0.4),
    nn.Linear(in_features, 1),
)
model = model.to(device)

# ===================== Loss + Optimizer =====================
pos_weight = torch.tensor([pos_weight_value]).to(device)
criterion = nn.BCEWithLogitsLoss(pos_weight=pos_weight)
optimizer = optim.AdamW(model.parameters(), lr=lr, weight_decay=1e-4)
scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(optimizer, T_max=epochs, eta_min=1e-6)
scaler = GradScaler("cuda")

# ===================== 训练循环（固定epoch，只提交last）=====================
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

    # --- Validate（仅观察，不用于任何选择）---
    model.eval()
    val_loss = 0.0
    all_preds, all_labels = [], []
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

# ===================== 只保存最后一个epoch =====================
torch.save(model.state_dict(), save_path)

print(f"\n{'='*60}")
print(f"训练完成（固定 {epochs} epochs，提交 last checkpoint）")
print(f"模型: {save_path}")
print(f"最终 AUROC: {val_auroc:.4f} | AUPRC: {val_auprc:.4f}")
print(f"{'='*60}")
