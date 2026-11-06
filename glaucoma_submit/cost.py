import os
import sys
import time
import random
import numpy as np
import torch
import pandas as pd

random.seed(42)
np.random.seed(42)
torch.manual_seed(42)
torch.cuda.manual_seed_all(42)
torch.backends.cudnn.deterministic = True

from predict import predict, warmup

# ===================== 命令行参数 =====================
path_submission = sys.argv[1]
path_pictures_100 = sys.argv[2]
path_pictures_5 = sys.argv[3]

# ===================== 预热（用pictures_5，不计时）=====================
warmup_files = sorted([f for f in os.listdir(path_pictures_5)
                        if f.lower().endswith(('.jpg', '.jpeg', '.png'))])
for fname in warmup_files:
    predict(os.path.join(path_pictures_5, fname))
torch.cuda.synchronize()

# ===================== 正式测试100张，3轮 =====================
img_files = sorted([f for f in os.listdir(path_pictures_100)
                     if f.lower().endswith(('.jpg', '.jpeg', '.png'))])

all_times = {i: [] for i in range(len(img_files))}
all_probs = {i: [] for i in range(len(img_files))}

for round_idx in range(3):
    for i, fname in enumerate(img_files):
        path = os.path.join(path_pictures_100, fname)
        torch.cuda.synchronize()
        t0 = time.perf_counter()

        prob = predict(path)

        torch.cuda.synchronize()
        t1 = time.perf_counter()

        all_times[i].append((t1 - t0) * 1000)
        all_probs[i].append(prob)

# ===================== 耗时统计 =====================
per_img_avg_time = [sum(all_times[i]) / 3 for i in range(len(img_files))]
final_avg_time = sum(per_img_avg_time) / len(per_img_avg_time)

print("=" * 60)
print("耗时统计")
print("=" * 60)
print(f"单张平均耗时: {final_avg_time:.2f} ms")
print(f"最大: {max(per_img_avg_time):.2f} ms")
print(f"最小: {min(per_img_avg_time):.2f} ms")
print(f"是否 ≤100ms: {'是' if final_avg_time <= 100 else '否'}")

# ===================== 一致性比对 =====================
sub_df = pd.read_csv(path_submission)
sub_probs = dict(zip(sub_df["Image_name"], sub_df["Probability"]))

label_mismatch = 0
max_abs_diff = 0.0

cost_names = []
cost_probs = []
sub_probs_matched = []

for i, fname in enumerate(img_files):
    avg_prob = sum(all_probs[i]) / 3

    if fname not in sub_probs:
        continue

    cost_names.append(fname)
    cost_probs.append(avg_prob)
    sub_probs_matched.append(sub_probs[fname])

    diff = abs(avg_prob - sub_probs[fname])
    max_abs_diff = max(max_abs_diff, diff)

    pred_now = int(avg_prob >= 0.5)
    pred_sub = int(sub_probs[fname] >= 0.5)
    if pred_now != pred_sub:
        label_mismatch += 1

# 排序一致性
cost_rank = np.argsort(np.argsort([-p for p in cost_probs]))
sub_rank = np.argsort(np.argsort([-p for p in sub_probs_matched]))
rank_mismatch = int((cost_rank != sub_rank).sum())

print("\n" + "=" * 60)
print("一致性比对")
print("=" * 60)
print(f"二值判定不一致: {label_mismatch} 张（须为 0）")
print(f"概率排序不一致: {rank_mismatch} 张（须为 0）")
print(f"概率最大绝对误差: {max_abs_diff:.6f}（≤0.001 视为正常）")

# ===================== 模型文件大小 =====================
model_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "model")
total_size = 0
print("\n" + "=" * 60)
print("模型文件大小")
print("=" * 60)
if os.path.isdir(model_dir):
    for f in sorted(os.listdir(model_dir)):
        fpath = os.path.join(model_dir, f)
        if os.path.isfile(fpath):
            sz = os.path.getsize(fpath) / (1024 * 1024)
            total_size += sz
            print(f"  {f}: {sz:.1f} MB")
print(f"模型合计: {total_size:.1f} MB（≤500MB: {'是' if total_size <= 500 else '否'}）")
