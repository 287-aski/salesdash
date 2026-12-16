# -*- coding: utf-8 -*-
r"""
第 2 步：基础描述统计
================================
作用：对数据里的数值型变量做"体检报告"，包括：
  1) 总体描述统计：均值、标准差、最小值、四分位数、中位数、最大值、样本数
  2) 分年度样本量：每年有多少家公司，判断是不是平衡面板
  3) 结果自动保存为 CSV（Excel 可直接打开）和 txt 两个文件

原理小课堂：
  - 均值(mean)：平均水平；标准差(std)：波动大小，越大越分散
  - 最小/最大值：用来配合"缩尾"检查极端值（这份数据已缩尾，两端值不会太离谱）
  - 中位数(50%)：一半样本比它小。若均值和中位数差很多，说明分布偏斜
  - 观测数(count)：有多少个有效样本，和缺失占比对照着看

怎么运行：
  "C:\Users\64657\.workbuddy\binaries\python\envs\default\Scripts\python.exe" step2_描述统计.py
"""

import io
import sys

import pandas as pd

# ---- 0. 设置输出编码，防止中文乱码 ----
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

DATA_PATH = r"C:\Users\64657\Desktop\上市公司 控制变量_剔除金融剔除ST或PT已缩尾\上市公司 控制变量_剔除金融剔除ST或PT已缩尾.dta"
OUT_DIR = r"C:\Users\64657\Desktop\上市公司 控制变量_剔除金融剔除ST或PT已缩尾"

print("正在读取数据……")
df = pd.read_stata(DATA_PATH)
print("读取完成！\n")

lines = []


def say(text=""):
    print(text)
    lines.append(text)


say("=" * 70)
say("第 2 步：基础描述统计")
say("=" * 70)

# ---- 1. 挑出要统计的变量 ----
# 不统计的：stkcd(股票代码) 是编号不是数值；year 是年份单独看；
# 证券代码/行业代码/省份/城市/Industry 是文字；
# "知行数据分析"是数据商的广告列，"是否发生ST或ST或PT"是 0/1 虚拟变量单独统计
skip = ["stkcd", "year", "证券代码", "行业代码", "省份", "所属城市",
        "Industry", "知行数据分析"]
num_cols = [c for c in df.columns if c not in skip and pd.api.types.is_numeric_dtype(df[c])]

say(f"\n【1】本次统计 {len(num_cols)} 个数值变量")
say("均值 / 标准差 / 最小值 / 四分位数 / 中位数 / 最大值 如下表：")
desc = df[num_cols].describe().T  # .T 是"转置"：变量排成一行，更好看
desc["count"] = desc["count"].astype(int)
desc = desc[["count", "mean", "std", "min", "25%", "50%", "75%", "max"]].round(4)
say(desc.to_string())

# 0/1 虚拟变量：均值就是"取 1 的样本占比"
dummies = [c for c in num_cols if df[c].dropna().isin([0, 1]).all()]
if dummies:
    say("\n【2】0/1 虚拟变量（均值 = 取 1 的比例，如 SOE 均值 0.4 表示 40% 是国企）")
    say(df[dummies].mean().round(4).to_string())

# ---- 3. 分年度样本量 ----
say("\n【3】分年度样本量：")
yearly = df.groupby("year").size()
say(f"年份范围：{df['year'].min()} - {df['year'].max()}")
say(yearly.to_string())
say(f"\n每年观测数是否完全一样（是否平衡面板）：{'是' if yearly.nunique() == 1 else '否（不平衡面板，属正常现象）'}")

# ---- 4. 保存结果 ----
desc_path = OUT_DIR + r"\描述统计结果.csv"
desc.to_csv(desc_path, encoding="utf-8-sig")  # utf-8-sig 让 Excel 打开不乱码
yearly_path = OUT_DIR + r"\分年度样本量.csv"
yearly.rename("观测数").to_csv(yearly_path, encoding="utf-8-sig", header=True)
txt_path = OUT_DIR + r"\描述统计报告.txt"
with open(txt_path, "w", encoding="utf-8") as f:
    f.write("\n".join(lines))

say("\n结果已保存：")
say(f"  {desc_path}")
say(f"  {yearly_path}")
say(f"  {txt_path}")
say("第 2 步完成！")
