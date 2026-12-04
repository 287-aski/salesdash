# -*- coding: utf-8 -*-
r"""
第 1 步：查看数据长什么样
================================
作用：把 .dta 文件读进 Python，告诉你：
  1) 这份数据有多少行（观测）、多少列（变量）
  2) 每个变量的名字、含义（Stata 里的变量标签）和数据类型
  3) 前 5 行长什么样（让你对数据有直观感觉）
  4) 每个变量有多少缺失值（缺失太多会影响统计）

怎么运行：双击本文件夹里的 运行分析.bat，或在本文件夹打开命令行输入：
  "C:\Users\64657\.workbuddy\binaries\python\envs\default\Scripts\python.exe" step1_查看数据.py

输出：屏幕打印结果，并保存 数据概览.txt 方便回看
"""

import io
import sys

# pandas 是 Python 里处理表格数据最常用的工具库，我们给它起个短名字 pd
import pandas as pd

# ---- 0. 设置输出编码，防止中文乱码 ----
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

# ---- 1. 数据文件路径（就是这份 .dta 文件在哪里）----
DATA_PATH = r"C:\Users\64657\Desktop\上市公司 控制变量_剔除金融剔除ST或PT已缩尾\上市公司 控制变量_剔除金融剔除ST或PT已缩尾.dta"
OUT_PATH = r"C:\Users\64657\Desktop\上市公司 控制变量_剔除金融剔除ST或PT已缩尾\数据概览.txt"

# ---- 2. 读取数据 ----
# pd.read_stata() 是 pandas 自带的函数，专门读取 Stata 的 .dta 文件
print("正在读取数据，请稍等……")
df = pd.read_stata(DATA_PATH)
print("读取完成！\n")

lines = []  # 把所有结果先攒起来，最后同时打印和存文件


def say(text=""):
    """既打印到屏幕，也存进列表"""
    print(text)
    lines.append(text)


say("=" * 70)
say("第 1 步：数据概览")
say("=" * 70)

# ---- 3. 数据有多少行、多少列 ----
# 行数 = 样本量（比如每行是一家公司某一年的数据）
# 列数 = 变量个数
say(f"\n【1】数据规模：共 {df.shape[0]:,} 行（观测），{df.shape[1]} 列（变量）")

# ---- 4. 变量名、类型、缺失值 ----
# isna() 判断是否缺失，sum() 按列加总缺失个数；% 是缺失占比
miss = df.isna().sum()
miss_pct = (miss / len(df) * 100).round(2)

say("\n【2】变量清单（变量名 / 类型 / 缺失个数 / 缺失占比%）")
info = pd.DataFrame({
    "类型": df.dtypes.astype(str),
    "缺失个数": miss,
    "缺失占比%": miss_pct,
})
say(info.to_string())

# ---- 5. 前 5 行，直观感受数据 ----
# to_string() 让所有列都显示出来，不被省略号折叠
say("\n【3】前 5 行预览：")
say(df.head(5).to_string())

# ---- 6. 把结果保存成 txt，以后随时可以打开回看 ----
with open(OUT_PATH, "w", encoding="utf-8") as f:
    f.write("\n".join(lines))

say(f"\n结果已保存到：{OUT_PATH}")
say("第 1 步完成！")
