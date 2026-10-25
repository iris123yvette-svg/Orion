# 5-Fold Ensemble + TTA 推理
# 5个模型 × 4种TTA变换 = 20次预测取平均
# 在Colab里新开一个cell，确认Drive挂载了，然后粘贴运行

import os, torch, pandas as pd, numpy as np
from PIL import Image
from torch.utils.data import Dataset, DataLoader
import torchvision.transforms as T
from torchvision import models
import torch.nn as nn

data_dir = "/content/glaucoma_data"
test_folder = os.path.join(data_dir, "test")
test_csv = os.path.join(data_dir, "test.csv")

# 大小写兼容
lookup = {f.lower(): f for f in os.listdir(test_folder)}
test_df = pd.read_csv(test_csv)
names = test_df["Image_name"].tolist()
resolved = []
for n in names:
    actual = lookup.get(n.lower())
    resolved.append(actual if actual else n)

print(f"✅ 匹配 {len(resolved)} 张图")

tta_transforms = [
    T.Compose([T.Resize((300,300)), T.ToTensor(),
               T.Normalize([0.485,0.456,0.406],[0.229,0.224,0.225])]),
    T.Compose([T.Resize((300,300)), T.RandomHorizontalFlip(p=1.0), T.ToTensor(),
               T.Normalize([0.485,0.456,0.406],[0.229,0.224,0.225])]),
    T.Compose([T.Resize((300,300)), T.RandomVerticalFlip(p=1.0), T.ToTensor(),
               T.Normalize([0.485,0.456,0.406],[0.229,0.224,0.225])]),
    T.Compose([T.Resize((300,300)), T.RandomHorizontalFlip(p=1.0),
               T.RandomVerticalFlip(p=1.0), T.ToTensor(),
               T.Normalize([0.485,0.456,0.406],[0.229,0.224,0.225])]),
]


class TestDataset(Dataset):
    def __init__(self, folder, filenames, transform):
        self.folder = folder
        self.filenames = filenames
        self.transform = transform
    def __len__(self):
        return len(self.filenames)
    def __getitem__(self, idx):
        img = Image.open(os.path.join(self.folder, self.filenames[idx])).convert("RGB")
        return self.transform(img), idx


device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
n_folds = 5
all_probs = np.zeros(len(resolved))
total_runs = 0

for fold in range(1, n_folds + 1):
    model_path = f"/content/drive/MyDrive/best_model_b3_fold{fold}.pth"
    if not os.path.exists(model_path):
        print(f"⚠️ Fold{fold} 模型不存在，跳过")
        continue

    model = models.efficientnet_b3(weights=None)
    model.classifier = nn.Sequential(
        nn.Dropout(p=0.4),
        nn.Linear(model.classifier[1].in_features, 1),
    )
    model.load_state_dict(torch.load(model_path, map_location=device))
    model = model.to(device)
    model.eval()

    for t_idx, t in enumerate(tta_transforms):
        dataset = TestDataset(test_folder, resolved, t)
        loader = DataLoader(dataset, batch_size=16, shuffle=False, num_workers=2)
        probs = np.zeros(len(resolved))
        with torch.no_grad():
            for imgs, idxs in loader:
                imgs = imgs.to(device)
                logits = model(imgs)
                p = torch.sigmoid(logits.float()).cpu().numpy().flatten()
                for i, idx in enumerate(idxs):
                    probs[idx.item()] = float(p[i])
        all_probs += probs
        total_runs += 1
        print(f"  Fold{fold} TTA{t_idx+1}/4 完成")

all_probs /= total_runs
print(f"\n总计 {total_runs} 次预测取平均（{total_runs//4}模型 × 4TTA）")

submission = pd.DataFrame({
    "Image_name": names,
    "Probability": all_probs,
    "Pred_Label": [1 if p > 0.5 else 0 for p in all_probs],
})

pos_count = submission["Pred_Label"].sum()
print(f"阳性: {pos_count}/{len(submission)} ({pos_count/len(submission)*100:.1f}%)")
submission.to_csv("/content/drive/MyDrive/submission_5fold_tta.csv", index=False)
print("✅ 保存到 /content/drive/MyDrive/submission_5fold_tta.csv")
