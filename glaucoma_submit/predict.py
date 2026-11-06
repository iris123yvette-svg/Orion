import os
import numpy as np
import torch
import torch.nn as nn
import cv2
from PIL import Image
import torchvision.transforms as T
from torchvision import models

# ===================== 配置 =====================
IMG_SIZE = 384
DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")
MODEL_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "model")
WEIGHT_FILES = [
    "b3_384_trainvalid_last.pth",
    "b3_384_trainvalid_1.pth",
]

normalize = T.Compose([
    T.ToTensor(),
    T.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
])


# ===================== 预处理（与训练数据一致）=====================
def crop_black_border(img, tol=7):
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    mask = gray > tol
    mask = cv2.morphologyEx(
        mask.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8))
    rows = np.any(mask, axis=1)
    cols = np.any(mask, axis=0)
    if not rows.any():
        return img
    r0, r1 = np.where(rows)[0][[0, -1]]
    c0, c1 = np.where(cols)[0][[0, -1]]
    return img[r0:r1 + 1, c0:c1 + 1]


def smart_resize(img, size=384):
    h, w = img.shape[:2]
    scale = size / max(h, w)
    new_h, new_w = int(h * scale), int(w * scale)
    img = cv2.resize(img, (new_w, new_h), interpolation=cv2.INTER_AREA)
    pad_h, pad_w = size - new_h, size - new_w
    top, bottom = pad_h // 2, pad_h - pad_h // 2
    left, right = pad_w // 2, pad_w - pad_w // 2
    return cv2.copyMakeBorder(img, top, bottom, left, right,
                              cv2.BORDER_CONSTANT, value=(0, 0, 0))


# ===================== 模型加载（全局一次）=====================
def _build_model(weight_path):
    model = models.efficientnet_b3(weights=None)
    in_features = model.classifier[1].in_features
    model.classifier = nn.Sequential(
        nn.Dropout(p=0.0),
        nn.Linear(in_features, 1),
    )
    model.load_state_dict(torch.load(weight_path, map_location=DEVICE))
    model = model.to(DEVICE)
    model.eval()
    return model


MODELS = [_build_model(os.path.join(MODEL_DIR, wf)) for wf in WEIGHT_FILES]


def warmup(n=10):
    dummy = torch.randn(1, 3, IMG_SIZE, IMG_SIZE, device=DEVICE)
    with torch.no_grad():
        for _ in range(n):
            for m in MODELS:
                m(dummy)
    torch.cuda.synchronize()


# ===================== 单张推理（两模型集成 + TTA水平翻转）=====================
def predict(image_path):
    img_bgr = cv2.imread(image_path)
    img_bgr = crop_black_border(img_bgr, tol=7)
    img_bgr = smart_resize(img_bgr, size=IMG_SIZE)
    img_rgb = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB)
    img_pil = Image.fromarray(img_rgb)

    img_t = normalize(img_pil).unsqueeze(0).to(DEVICE)
    img_flip = torch.flip(img_t, dims=[3])

    probs = []
    with torch.no_grad():
        for model in MODELS:
            p_orig = torch.sigmoid(model(img_t)).item()
            p_flip = torch.sigmoid(model(img_flip)).item()
            probs.append((p_orig + p_flip) / 2.0)

    return float(np.mean(probs))
