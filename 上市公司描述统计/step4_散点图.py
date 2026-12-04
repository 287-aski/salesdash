# -*- coding: utf-8 -*-
r"""
第 4 步：散点图（变量关系初探）
================================
作用：描述统计只能看"单个变量长什么样"，散点图能看"两个变量之间有没有关系"。
本脚本画"资产负债率(Lev) — 总资产收益率(ROA)"散点图：
  - 每个点 = 一家公司某一年
  - 横轴 = 负债率，纵轴 = 资产收益率
  - 蓝色直线 = 最小二乘拟合线（最贴合这些点的一条直线，原理同 OLS 回归）
  - 右上角 r = 皮尔逊相关系数（-1 到 1，绝对值越大关系越强，正负号代表方向）

原理小课堂：
  59,241 个点画在同一张图上会大量重叠，所以每个点画得很小、半透明，
  颜色越深的地方代表点越密集——这是大样本散点图的标准画法。

怎么运行：
  "C:\Users\64657\.workbuddy\binaries\python\envs\default\Scripts\python.exe" step4_散点图.py

输出：散点图_Lev与ROA.png
"""

import io
import sys

import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")  # 不弹窗，直接把图存成文件
import matplotlib.pyplot as plt

# ---- 0. 中文字体与负号显示 ----
plt.rcParams["font.sans-serif"] = ["Microsoft YaHei"]
plt.rcParams["axes.unicode_minus"] = False

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

DATA_PATH = r"C:\Users\64657\Desktop\上市公司 控制变量_剔除金融剔除ST或PT已缩尾\上市公司 控制变量_剔除金融剔除ST或PT已缩尾.dta"
OUT_PATH = r"C:\Users\64657\Desktop\上市公司 控制变量_剔除金融剔除ST或PT已缩尾\散点图_Lev与ROA.png"

print("正在读取数据……")
df = pd.read_stata(DATA_PATH)
d = df[["Lev", "ROA"]].dropna()   # 两个变量都无缺失的样本才能成对画点
print(f"可用于画散点图的观测：{len(d):,}\n")

# ---- 1. 相关系数与拟合线 ----
# corr() 计算皮尔逊相关系数；polyfit(deg=1) 就是一次拟合（最小二乘直线）
r = d["Lev"].corr(d["ROA"])
k, b = np.polyfit(d["Lev"], d["ROA"], 1)   # 返回斜率和截距
print(f"皮尔逊相关系数 r = {r:.3f}")
print(f"拟合线：ROA = {k:.4f} x Lev + {b:.4f}")

# ---- 2. 画散点图 ----
fig, ax = plt.subplots(figsize=(8, 6))
ax.scatter(d["Lev"], d["ROA"], s=4, alpha=0.25, color="#4C72B0", edgecolors="none")
x_line = np.linspace(d["Lev"].min(), d["Lev"].max(), 100)
ax.plot(x_line, k * x_line + b, color="#C44E52", linewidth=2,
        label=f"拟合线：ROA = {k:.3f}×Lev {'+' if b >= 0 else ''}{b:.3f}")
ax.set_xlabel("资产负债率 Lev", fontsize=12)
ax.set_ylabel("总资产收益率 ROA", fontsize=12)
ax.set_title(f"资产负债率与总资产收益率散点图（n={len(d):,}，r = {r:.3f}）", fontsize=13)
ax.legend(fontsize=10)
ax.grid(alpha=0.3)

fig.tight_layout()
fig.savefig(OUT_PATH, dpi=150)
plt.close(fig)
print(f"\n散点图已保存：{OUT_PATH}")
print("第 4 步完成！")
