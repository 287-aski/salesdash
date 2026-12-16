# -*- coding: utf-8 -*-
"""
上证指数(000001)最近10个交易日收盘点位折线图
数据来源: 公开行情数据 2026-09-08 ~ 2026-09-18
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

# ---------- 1. 准备数据 ----------
dates = ["09-08", "09-09", "09-10", "09-11", "09-14", "09-15", "09-16", "09-17", "09-18"]
close = [3940.55, 3951.51, 3934.40, 3888.11, 3885.33, 3864.28, 3891.60, 3875.60, 3911.87]

# ---------- 2. 中文字体 ----------
for name in ["Microsoft YaHei", "SimHei", "SimSun"]:
    if any(f.name == name for f in font_manager.fontManager.ttflist):
        plt.rcParams["font.sans-serif"] = [name]
        break
plt.rcParams["axes.unicode_minus"] = False

# ---------- 3. 绘图 ----------
fig, ax = plt.subplots(figsize=(10, 5.5), dpi=150)
ax.plot(dates, close, marker="o", markersize=6, linewidth=2.2,
        color="#c0392b", markerfacecolor="white", markeredgewidth=2)

# 标注数值
for x, y in zip(dates, close):
    ax.annotate(f"{y:.2f}", (x, y), textcoords="offset points",
                xytext=(0, 9), ha="center", fontsize=9, color="#333333")

# 高亮最高/最低点
hi, lo = close.index(max(close)), close.index(min(close))
ax.scatter([dates[hi]], [close[hi]], s=130, facecolors="none",
           edgecolors="#e67e22", linewidths=2, zorder=5)
ax.scatter([dates[lo]], [close[lo]], s=130, facecolors="none",
           edgecolors="#2980b9", linewidths=2, zorder=5)

ax.set_title("上证指数（000001）最近 10 个交易日收盘点位", fontsize=15, pad=14)
ax.set_xlabel("交易日", fontsize=11)
ax.set_ylabel("收盘点位", fontsize=11)
ax.grid(True, linestyle="--", alpha=0.35)
ax.set_ylim(min(close) - 30, max(close) + 30)

fig.tight_layout()
fig.savefig("sse_index_10d.png", bbox_inches="tight")
print("已保存: sse_index_10d.png")
print(f"区间涨跌: {close[-1] - close[0]:+.2f} 点, {((close[-1]/close[0])-1)*100:+.2f}%")
