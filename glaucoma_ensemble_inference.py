"""
青光眼检测 — Ensemble推理 + TTA
两版对比：5折加权 vs 3折精选
Colab T4，贴进去直接跑
"""

import os, glob, numpy as np, pandas as pd
import torch
import torch.nn as nn
from PIL import Image
from torch.utils.data import Dataset, DataLoader
import torchvision.transforms as T
from torchvision import models

device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
print(f"设备: {device}")

# ===================== 配置 =====================
data_dir = "/content/glaucoma_data/glaucoma_first"  # 384数据目录，改成你的
save_dir = "/content/drive/MyDrive"
img_size = 384
batch_size = 8

# 各fold验证AUROC（用来算加权）
fold_aurocs = {
    0: 0.9864,
    1: 0.9876,
    2: 0.9854,
    3: 0.9836,
    4: 0.9825,
}

# checkpoint文件名模板，改成你实际保存的名字
ckpt_template = os.path.join(save_dir, "b3_384_fold{fold}.pth")

# ===================== Transform =====================
val_transform = T.Compose([
    T.Resize((img_size, img_size)),
    T.ToTensor(),
    T.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
])

tta_hflip_transform = T.Compose([
    T.Resize((img_size, img_size)),
    T.RandomHorizontalFlip(p=1.0),
    T.ToTensor(),
    T.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
])

# ===================== Dataset（兼容jpg/JPG）=====================
class TestDataset(Dataset):
    def __init__(self, df, img_dir, transform):
        self.df = df.reset_index(drop=True)
        self.img_dir = img_dir
        self.transform = transform
        self._build_index()

    def _build_index(self):
        self.file_map = {}
        for root, _, files in os.walk(self.img_dir):
            for f in files:
                self.file_map[f.lower()] = os.path.join(root, f)

    def _find_image(self, name):
        for ext in [name, name.replace(".jpg", ".JPG"), name.replace(".JPG", ".jpg")]:
            if ext.lower() in self.file_map:
                return self.file_map[ext.lower()]
        return os.path.join(self.img_dir, name)

    def __len__(self):
        return len(self.df)

    def __getitem__(self, idx):
        img_name = self.df.iloc[idx]["Image_name"]
        img_path = self._find_image(img_name)
        image = Image.open(img_path).convert("RGB")
        if self.transform:
            image = self.transform(image)
        return image

# ===================== 读测试集 =====================
test_csv_path = os.path.join(data_dir, "test.csv")
test_df = pd.read_csv(test_csv_path)
if "Image_name" not in test_df.columns:
    test_df = test_df.rename(columns={test_df.columns[0]: "Image_name"})

test_img_dir = os.path.join(data_dir, "test")
if not os.path.isdir(test_img_dir):
    test_img_dir = data_dir

print(f"测试样本: {len(test_df)}")

# ===================== 单模型推理（带TTA）=====================
def load_model(ckpt_path):
    model = models.efficientnet_b3(weights=None)
    in_features = model.classifier[1].in_features
    model.classifier = nn.Sequential(
        nn.Dropout(p=0.0),
        nn.Linear(in_features, 1),
    )
    model.load_state_dict(torch.load(ckpt_path, map_location=device))
    model = model.to(device)
    model.eval()
    return model

def infer_one_fold(model, test_df, img_dir):
    ds_orig = TestDataset(test_df, img_dir, val_transform)
    ds_flip = TestDataset(test_df, img_dir, tta_hflip_transform)

    loader_orig = DataLoader(ds_orig, batch_size=batch_size * 2, shuffle=False,
                             num_workers=2, pin_memory=True)
    loader_flip = DataLoader(ds_flip, batch_size=batch_size * 2, shuffle=False,
                             num_workers=2, pin_memory=True)

    probs_orig = []
    probs_flip = []

    with torch.no_grad():
        for imgs in loader_orig:
            logits = model(imgs.to(device).float())
            probs_orig.extend(torch.sigmoid(logits.float()).cpu().numpy().flatten())

        for imgs in loader_flip:
            logits = model(imgs.to(device).float())
            probs_flip.extend(torch.sigmoid(logits.float()).cpu().numpy().flatten())

    return (np.array(probs_orig) + np.array(probs_flip)) / 2.0

# ===================== 阈值搜索 =====================
def find_threshold(probs, target_rate=0.032):
    best_thresh = 0.5
    for t in np.arange(0.05, 0.95, 0.005):
        pred_rate = (probs >= t).mean()
        if abs(pred_rate - target_rate) < abs((probs >= best_thresh).mean() - target_rate):
            best_thresh = t
    return best_thresh

# ===================== 生成提交文件 =====================
def make_submission(probs, test_df, name, save_dir):
    thresh = find_threshold(probs)
    preds = (probs >= thresh).astype(int)
    pred_rate = preds.mean()

    submit_df = pd.DataFrame({
        "Image_name": test_df["Image_name"],
        "Probability": probs,
        "Pred_Label": preds,
    })
    path = os.path.join(save_dir, f"submit_{name}.csv")
    submit_df.to_csv(path, index=False, encoding="utf-8")

    print(f"\n--- {name} ---")
    print(f"阈值: {thresh:.3f}")
    print(f"阳性率: {pred_rate:.4f} ({preds.sum()}/{len(preds)})")
    print(f"Probability: {probs.min():.4f} ~ {probs.max():.4f}")
    print(f"均值: {probs.mean():.4f} | 中位数: {np.median(probs):.4f}")
    print(f"文件: {path}")
    return path

# ===================== 方案一：5折加权 + TTA =====================
print("\n" + "="*60)
print("方案一：5折加权 + TTA")
print("="*60)

fold_probs_all = {}
folds_5 = [0, 1, 2, 3, 4]

for fold in folds_5:
    ckpt_path = ckpt_template.format(fold=fold)
    if not os.path.exists(ckpt_path):
        print(f"  Fold {fold} 不存在: {ckpt_path}，跳过")
        continue
    print(f"  Fold {fold} (AUROC={fold_aurocs[fold]:.4f}) 推理中...")
    model = load_model(ckpt_path)
    fold_probs_all[fold] = infer_one_fold(model, test_df, test_img_dir)
    del model
    torch.cuda.empty_cache()
    print(f"  Fold {fold} 完成")

available_folds = sorted(fold_probs_all.keys())
print(f"\n可用fold: {available_folds}")

if len(available_folds) > 0:
    weights = np.array([fold_aurocs[f] for f in available_folds])
    weights = weights / weights.sum()
    print(f"权重: {dict(zip(available_folds, [f'{w:.4f}' for w in weights]))}")

    weighted_probs = np.zeros(len(test_df))
    for i, fold in enumerate(available_folds):
        weighted_probs += weights[i] * fold_probs_all[fold]

    path_5fold = make_submission(weighted_probs, test_df, "5fold_weighted_tta", save_dir)

# ===================== 方案二：3折精选（0,1,2）+ TTA =====================
print("\n" + "="*60)
print("方案二：3折精选 (fold 0,1,2) + TTA")
print("="*60)

folds_3 = [0, 1, 2]
available_3 = [f for f in folds_3 if f in fold_probs_all]

if len(available_3) > 0:
    mean_probs_3 = np.mean([fold_probs_all[f] for f in available_3], axis=0)
    path_3fold = make_submission(mean_probs_3, test_df, "3fold_select_tta", save_dir)

# ===================== 对比 =====================
if len(available_folds) > 0 and len(available_3) > 0:
    print("\n" + "="*60)
    print("两版对比")
    print("="*60)
    diff = np.abs(weighted_probs - mean_probs_3)
    print(f"概率差异: 均值={diff.mean():.4f} | 最大={diff.max():.4f}")
    agree = ((weighted_probs >= 0.5) == (mean_probs_3 >= 0.5)).mean()
    print(f"预测一致率(0.5阈值): {agree:.4f}")
    print(f"\n选概率分布更合理、阳性率更接近3.2%的那个提交！")

print("\nDone!")
