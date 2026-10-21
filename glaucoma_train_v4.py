import os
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
from sklearn.metrics import roc_auc_score, average_precision_score


class GlaucomaDataset(Dataset):
    def __init__(self, csv_path, data_dir, img_folder, transform=None):
        self.df = pd.read_csv(csv_path)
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
            print(f"图片读取失败，跳过：{img_path}, 错误: {e}")
            return self.__getitem__((idx + 1) % len(self))


if __name__ == '__main__':
    # ===================== 配置 =====================
    data_dir = r"C:\Users\34390\Desktop\glaucoma_first\glaucoma_first"
    train_csv_path = os.path.join(data_dir, "train.csv")
    val_csv_path = os.path.join(data_dir, "valid.csv")

    batch_size = 8          # B3更大，显存不够就改成4
    img_size = 300          # B3原生分辨率
    epochs = 25
    pos_weight_value = 30.0
    lr = 3e-4

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"使用设备: {device}")

    # ===================== 数据增强 =====================
    train_transform = T.Compose([
        T.Resize((img_size, img_size)),
        T.RandomHorizontalFlip(p=0.5),
        T.RandomVerticalFlip(p=0.5),
        T.RandomRotation(20),
        T.RandomAffine(degrees=0, translate=(0.1, 0.1), scale=(0.9, 1.1)),
        T.ColorJitter(brightness=0.3, contrast=0.3, saturation=0.2, hue=0.05),
        T.RandomErasing(p=0.2, scale=(0.02, 0.15)),  # 放ToTensor后面
        T.ToTensor(),
        T.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
        T.RandomErasing(p=0.2, scale=(0.02, 0.15)),
    ])

    val_transform = T.Compose([
        T.Resize((img_size, img_size)),
        T.ToTensor(),
        T.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
    ])

    # ===================== Dataset + DataLoader =====================
    train_dataset = GlaucomaDataset(train_csv_path, data_dir, "train", transform=train_transform)
    val_dataset = GlaucomaDataset(val_csv_path, data_dir, "valid", transform=val_transform)

    train_loader = DataLoader(train_dataset, batch_size=batch_size, shuffle=True, num_workers=2, pin_memory=True)
    val_loader = DataLoader(val_dataset, batch_size=batch_size, shuffle=False, num_workers=2, pin_memory=True)

    # ===================== EfficientNet-B3 =====================
    model = models.efficientnet_b3(weights=models.EfficientNet_B3_Weights.DEFAULT)
    in_features = model.classifier[1].in_features  # 1536 for B3
    model.classifier = nn.Sequential(
        nn.Dropout(p=0.4),
        nn.Linear(in_features, 1),
    )
    model = model.to(device)

    # ===================== 损失 + 优化器 + 调度器 =====================
    pos_weight = torch.tensor([pos_weight_value]).to(device)
    criterion = nn.BCEWithLogitsLoss(pos_weight=pos_weight)
    optimizer = optim.AdamW(model.parameters(), lr=lr, weight_decay=1e-4)
    scheduler = CosineAnnealingWarmRestarts(optimizer, T_0=5, T_mult=2, eta_min=1e-6)
    scaler = GradScaler("cuda")

    # ===================== 训练 =====================
    best_auroc = 0
    patience = 5
    no_improve = 0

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

        # -------- Validation --------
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
        val_auprc = average_precision_score(all_labels, all_preds)
        current_lr = optimizer.param_groups[0]['lr']
        print(f"Epoch [{epoch+1}/{epochs}] | LR:{current_lr:.6f} | Train Loss:{train_loss:.4f} | Val Loss:{val_loss:.4f} | AUROC:{val_auroc:.4f} | AUPRC:{val_auprc:.4f}")

        if val_auroc > best_auroc:
            best_auroc = val_auroc
            no_improve = 0
            torch.save(model.state_dict(), "best_model_b3.pth")
            print(f"  >> 保存最佳模型 AUROC:{val_auroc:.4f}")
        else:
            no_improve += 1
            if no_improve >= patience:
                print(f"Early stopping at epoch {epoch+1}")
                break

    print(f"训练完成，最佳 AUROC: {best_auroc:.4f}")
