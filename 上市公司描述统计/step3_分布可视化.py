# -*- coding: utf-8 -*-
r"""
第 3 步：变量分布可视化（直方图 + 箱线图）
================================
作用：数字表格只能告诉我们"平均值多少"，画图才能看出"分布长什么样"。
本脚本画两张大图，每张图里有 12 个关键变量的子图：

  图 1 直方图（histogram）：把数值切成很多小区间，数每个区间里有多少家公司，
        用柱子高度表示。柱子形状 = 变量的分布形状
        - 像钟形 → 接近正态分布，很理想
        - 歪一边 → 分布偏斜（比如资产规模天然右偏，很正常）
        - 出现"孤岛柱" → 可能有极端值没缩尾干净

  图 2 箱线图（boxplot）：每个变量画一个"盒子"
        - 盒子中间的横线 = 中位数
        - 盒子上下边 = 25% 和 75% 分位数（盒子高度 = 四分位距，体现集中程度）
        - 盒子外的须和散点 = 尾部和极端值
        箱线图最适合快速比较"哪些变量波动大、哪些有离群点"

原理小课堂：
  - 为什么看分布？描述统计只报告均值和标准差，但如果分布是双峰、极端偏斜，
    均值会骗人。回归前看一眼分布图，是数据分析的好习惯。
  - 这份数据已经"缩尾"（winsorize，把 1% 和 99% 分位之外的值截断），
    所以理论上不应该看到离谱的极端值，画图正是用来验证这一点。

怎么运行：
  "C:\Users\64657\.workbuddy\binaries\python\envs\default\Scripts\python.exe" step3_分布可视化.py

输出：
  - 变量分布_直方图.png
  - 变量分布_箱线图.png
  - 分布检查报告.txt（每个变量偏度、峰度、极端值提示）
"""

import io
import sys

import pandas as pd
import matplotlib
matplotlib.use("Agg")  # 不弹窗，直接把图存成文件
import matplotlib.pyplot as plt

# ---- 0. 让图里能显示中文、负号不乱码 ----
plt.rcParams["font.sans-serif"] = ["Microsoft YaHei"]  # 用微软雅黑字体
plt.rcParams["axes.unicode_minus"] = False             # 修复负号显示

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

DATA_PATH = r"C:\Users\64657\Desktop\上市公司 控制变量_剔除金融剔除ST或PT已缩尾\上市公司 控制变量_剔除金融剔除ST或PT已缩尾.dta"
OUT_DIR = r"C:\Users\64657\Desktop\上市公司 控制变量_剔除金融剔除ST或PT已缩尾"

print("正在读取数据……")
df = pd.read_stata(DATA_PATH)
print("读取完成！\n")

# ---- 1. 挑 12 个最常用的控制变量来画图 ----
# 选择标准：实证研究里出场率最高的变量，量纲不同也能各自成图
key_vars = ["Size", "Lev", "ROA", "ROE", "ATO", "TobinQ",
            "Cashflow", "Growth", "Top1", "INST", "ListAge", "Pay"]
# 中文名对照，图里显示中文更友好
cn_names = {
    "Size": "公司规模(总资产对数)", "Lev": "资产负债率", "ROA": "总资产收益率",
    "ROE": "净资产收益率", "ATO": "资产周转率", "TobinQ": "托宾Q值",
    "Cashflow": "经营现金流/资产", "Growth": "营收增长率", "Top1": "第一大股东持股",
    "INST": "机构持股比例", "ListAge": "上市年限(对数)", "Pay": "高管薪酬(对数)",
}

lines = []


def say(text=""):
    print(text)
    lines.append(text)


say("=" * 70)
say("第 3 步：分布检查报告")
say("=" * 70)

# ---- 2. 画直方图：3 行 4 列共 12 个子图 ----
fig, axes = plt.subplots(3, 4, figsize=(18, 11))
fig.suptitle("关键变量直方图（n=59,241，2001-2024）", fontsize=16)

for ax, var in zip(axes.flat, key_vars):        # zip 把 12 个子图和 12 个变量一一配对
    data = df[var].dropna()                      # 去掉缺失值再画
    ax.hist(data, bins=50, color="#4C72B0", edgecolor="white", linewidth=0.3)
    ax.set_title(cn_names[var], fontsize=11)
    ax.axvline(data.mean(), color="red", linestyle="--", linewidth=1)  # 红虚线=均值位置
    ax.tick_params(labelsize=8)

fig.tight_layout(rect=[0, 0, 1, 0.96])
hist_path = OUT_DIR + r"\变量分布_直方图.png"
fig.savefig(hist_path, dpi=150)
plt.close(fig)
say(f"【1】直方图已保存：{hist_path}")

# ---- 3. 画箱线图 ----
fig, axes = plt.subplots(3, 4, figsize=(18, 11))
fig.suptitle("关键变量箱线图（红菱形=均值）", fontsize=16)

for ax, var in zip(axes.flat, key_vars):
    data = df[var].dropna()
    ax.boxplot(data, vert=False, widths=0.6, showmeans=True,
               meanprops={"marker": "D", "markerfacecolor": "red", "markeredgecolor": "red", "markersize": 5})
    ax.set_title(cn_names[var], fontsize=11)
    ax.set_yticks([])                            # 纵轴没有实际含义，隐藏
    ax.tick_params(labelsize=8)

fig.tight_layout(rect=[0, 0, 1, 0.96])
box_path = OUT_DIR + r"\变量分布_箱线图.png"
fig.savefig(box_path, dpi=150)
plt.close(fig)
say(f"【2】箱线图已保存：{box_path}")

# ---- 4. 偏度、峰度与极端值检查 ----
# 偏度 skew：>1 或 <-1 说明明显偏斜；峰度 kurtosis：衡量尾部厚薄
# 极端值检查：数一下超出 [均值±4个标准差] 的样本（已缩尾的数据应该极少）
say("\n【3】偏度 / 峰度 / 极端值检查：")
say(f"{'变量':<12}{'偏度':>8}{'峰度':>8}{'±4σ外样本数':>12}  判断")
for var in key_vars:
    s = df[var].dropna()
    skew, kurt = s.skew(), s.kurt()
    n_out = ((s - s.mean()).abs() > 4 * s.std()).sum()
    judge = "分布正常" if abs(skew) <= 1 else ("右偏" if skew > 0 else "左偏")
    if n_out > 0:
        judge += f"，有 {n_out} 个极端值(±4σ外)"
    say(f"{var:<12}{skew:>8.2f}{kurt:>8.2f}{n_out:>12}  {judge}")

txt_path = OUT_DIR + r"\分布检查报告.txt"
with open(txt_path, "w", encoding="utf-8") as f:
    f.write("\n".join(lines))
say(f"\n报告已保存：{txt_path}")
say("第 3 步完成！打开两张 PNG 图片查看分布形状。")
