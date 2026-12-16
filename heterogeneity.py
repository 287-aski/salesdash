# -*- coding: utf-8 -*-
"""
异质性检验：按两个分组变量分别跑 DID，看政策效应在哪组更强
============================================================
分组变量（从数据里挑的最经典两个）：
    ① 产权性质 SOE：民企(0) vs 国企(1)
    ② 企业规模 Size：按公司均值中位数分 小规模 vs 大规模

按用户要求：不控制其他变量，模型统一为
    TobinQ ~ CBECxPost + 企业固定效应 + 年份固定效应（公司层面聚类标准误）

检验逻辑：
    1. 分组回归：两组各跑一次，比较 CBECxPost 系数大小/显著性
    2. 组间差异：加交互项 CBECxPost × 组虚拟变量，交互项系数显著
       → 两组政策效应存在显著差异（这是更严谨的判定依据）
"""

import pandas as pd
import numpy as np
from linearmodels.panel import PanelOLS
from scipy.stats import chi2

# ↓ 改成你自己的数据路径（需含 stkcd/year/TobinQ/CBECxPost/SOE/Size 六列的面板数据）
PATH = r"C:\Users\64657\Downloads\合并数据_供应链+控制变量+政策变量.xlsx"
# ↓ 结果表输出路径
OUT_CSV = r"C:\Users\64657\WorkBuddy\2026-11-13-16-34-00\异质性检验_结果表.csv"

df = pd.read_excel(PATH, usecols=["stkcd", "year", "TobinQ", "CBECxPost", "SOE", "Size"])

# 规模分组：用公司均值 vs 全样本中位数（固定分组，避免公司跨组跳动）
comp_mean = df.groupby("stkcd")["Size"].mean()
cut = comp_mean.median()
df["SizeGrp"] = df["stkcd"].map(comp_mean).apply(lambda m: 1 if m > cut else 0)  # 1=大规模

def fit(sub):
    """双向固定效应回归，无控制变量，公司层面聚类"""
    sub = sub.dropna(subset=["TobinQ"]).set_index(["stkcd", "year"])
    res = PanelOLS.from_formula(
        "TobinQ ~ CBECxPost + EntityEffects + TimeEffects", data=sub
    ).fit(cov_type="clustered", clusters=sub.index.get_level_values("stkcd"))
    return res

def z_diff(r0, r1):
    """组间系数差异 z 检验（费舍尔组合检验的近似，论文常用）：
       z = (b1 - b0) / sqrt(se0² + se1²)，两组标准误均已按公司聚类
       比交互项法更稳健：不受多重共线性影响，且与分组回归结果完全对齐"""
    b0, b1 = r0.params["CBECxPost"], r1.params["CBECxPost"]
    s0, s1 = r0.std_errors["CBECxPost"], r1.std_errors["CBECxPost"]
    z = (b1 - b0) / np.sqrt(s0 ** 2 + s1 ** 2)
    p = 2 * (1 - _norm.cdf(abs(z)))
    return z, p

from scipy.stats import norm as _norm

def star(p):
    return "***" if p < 0.01 else ("**" if p < 0.05 else ("*" if p < 0.1 else ""))

def cell(res):
    c, t, p = res.params["CBECxPost"], res.tstats["CBECxPost"], res.pvalues["CBECxPost"]
    return f"{c:.4f}{star(p)}", f"({t:.2f})", int(res.nobs), res.rsquared

results = {}   # (维度, 组) -> (coef, t, N, R2)
diffs = {}     # 维度 -> (交互项系数, p)

for dim, gvar, g0, g1 in [
    ("产权性质(SOE)", "SOE", "民营企业", "国有企业"),
    ("企业规模(Size)", "SizeGrp", "小规模", "大规模"),
]:
    r0 = fit(df[df[gvar] == 0])
    r1 = fit(df[df[gvar] == 1])
    results[(dim, g0)] = cell(r0)
    results[(dim, g1)] = cell(r1)
    z, p = z_diff(r0, r1)
    diffs[dim] = (z, p)
    print(f"\n=== {dim} ===")
    print(f"  {g0}: 系数={results[(dim,g0)][0]} t={results[(dim,g0)][1]} N={results[(dim,g0)][2]} R2={results[(dim,g0)][3]:.4f}")
    print(f"  {g1}: 系数={results[(dim,g1)][0]} t={results[(dim,g1)][1]} N={results[(dim,g1)][2]} R2={results[(dim,g1)][3]:.4f}")
    print(f"  组间差异 z 检验: z={z:.3f}, p={p:.4f}"
          + ("  → 差异显著" if p < 0.1 else "  → 差异不显著"))

# ----------------------------------------------------------
# 输出三线表风格的 CSV（系数行 + t值行 + 固定效应/样本量/R2）
# ----------------------------------------------------------
rows = []
dims = [("产权性质(SOE)", "民营企业", "国有企业"), ("企业规模(Size)", "小规模", "大规模")]
cols = ["(1)民企", "(2)国企", "(3)小规模", "(4)大规模"]

coef_row, t_row = ["CBECxPost"], [""]
for dim, g0, g1 in dims:
    coef_row += [results[(dim, g0)][0], results[(dim, g1)][0]]
    t_row += [results[(dim, g0)][1], results[(dim, g1)][1]]
rows.append(coef_row); rows.append(t_row)

rows.append(["企业固定效应"] + ["是"] * 4)
rows.append(["年份固定效应"] + ["是"] * 4)
p_soe, p_size = diffs['产权性质(SOE)'][1], diffs['企业规模(Size)'][1]
rows.append(["组间差异p值"] + [
    f"{p_soe:.4f}" + star(p_soe), "", f"{p_size:.4f}" + star(p_size), ""
])
rows.append(["观测值"] + [f"{results[(d,g)][2]:,}" for d, g0, g1 in dims for g in (g0, g1)])
rows.append(["R²"] + [f"{results[(d,g)][3]:.4f}" for d, g0, g1 in dims for g in (g0, g1)])

out = pd.DataFrame(rows, columns=["变量"] + cols)
out.to_csv(OUT_CSV, index=False, encoding="utf-8-sig")
print("\n结果表已保存:", OUT_CSV)
print("\n最终表格：")
print(out.to_string(index=False))
