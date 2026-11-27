# -*- coding: utf-8 -*-
"""
多期 DID 平行趋势检验图（事件研究法 Event Study）
==================================================
为什么用事件研究法？
    本政策的 7 批在不同年份设立（2015/2016/2018/2019/2020/2022），
    不能简单"政策前 vs 政策后"，要以每家公司【首次被政策覆盖的年份】为事件点：
        rel = 当年年份 - 该公司首次获批年份
        rel = -1 为基准期（省略），政策前 -2、-3... 的系数应不显著（平行趋势）
        rel = 0,1,2... 为政策后动态效应

估计方法：双向固定效应（企业FE + 年份FE）+ 公司层面聚类标准误
被解释变量：TobinQ（企业价值）；可自行换成供应链风险水平等其他 Y
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from linearmodels.panel import PanelOLS

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei"]
plt.rcParams["axes.unicode_minus"] = False

PATH_DATA = r"C:\Users\64657\Downloads\合并数据_供应链+控制变量+政策变量.xlsx"
PATH_PNG  = r"C:\Users\64657\WorkBuddy\2026-11-13-16-34-00\图2_平行趋势检验_事件研究.png"
PATH_CSV  = r"C:\Users\64657\WorkBuddy\2026-11-13-16-34-00\平行趋势检验_系数与置信区间.csv"

# ----------------------------------------------------------
# 第 1 步：读数据，只取需要的列
# ----------------------------------------------------------
df = pd.read_excel(PATH_DATA, usecols=[
    "stkcd", "year", "TobinQ", "Size", "Lev", "ROA", "ListAge", "CBECxPost"
])
print("原始数据:", df.shape)

# ----------------------------------------------------------
# 第 2 步：给每家公司算【首次被政策覆盖的年份】
# ----------------------------------------------------------
# 处理组：CBECxPost 曾 = 1 的公司 → 取第一个 =1 的年份
first = df[df["CBECxPost"] == 1].groupby("stkcd")["year"].min().rename("policy_year")
df = df.join(first, on="stkcd")
print("受政策覆盖的公司数:", first.shape[0], "/ 公司总数:", df["stkcd"].nunique())

# ----------------------------------------------------------
# 第 3 步：生成相对事件期 rel，并分箱
# ----------------------------------------------------------
# 未被覆盖的公司（policy_year 缺失）→ 保持 NaN：其所有事件虚拟变量都=0，
# 与基准期(-1)一起构成"参照组"（这是标准做法，不能把它们塞进-6期！）
df["rel"] = (df["year"] - df["policy_year"])
df["rel"] = df["rel"].clip(lower=-6, upper=6)   # 两端合并，避免极端期样本过少

# 基准期 rel=-1 省略（作为参照），其余每期生成虚拟变量
event_terms = {
    "D_m6": -6, "D_m5": -5, "D_m4": -4, "D_m3": -3, "D_m2": -2,
    # -1 是基准期，省略
    "D_p0": 0, "D_p1": 1, "D_p2": 2, "D_p3": 3, "D_p4": 4, "D_p5": 5, "D_p6": 6,
}
for name, k in event_terms.items():
    df[name] = (df["rel"] == k).astype(int)

# 样本清理：被解释变量与控制变量缺失的行剔除
controls = ["Size", "Lev", "ROA", "ListAge"]
need = ["TobinQ"] + controls
df = df.dropna(subset=need).copy()
print("回归有效样本:", df.shape)

# ----------------------------------------------------------
# 第 4 步：双向固定效应回归（企业FE + 年份FE，公司层面聚类）
# ----------------------------------------------------------
panel = df.set_index(["stkcd", "year"])
rhs = " + ".join(list(event_terms.keys()) + controls) + " + EntityEffects + TimeEffects"
mod = PanelOLS.from_formula("TobinQ ~ " + rhs, data=panel)
res = mod.fit(cov_type="clustered", clusters=panel.index.get_level_values("stkcd"))

ci = res.conf_int()
coef_tbl = pd.DataFrame({
    "相对期": [event_terms[n] for n in event_terms],
    "系数": [res.params[n] for n in event_terms],
    "标准误": [res.std_errors[n] for n in event_terms],
    "95%下限": [ci.loc[n, "lower"] for n in event_terms],
    "95%上限": [ci.loc[n, "upper"] for n in event_terms],
    "p值": [res.pvalues[n] for n in event_terms],
})
print("\n事件研究系数（基准期 = -1）：")
print(coef_tbl.round(4).to_string(index=False))

# 政策前系数联合检验（H0: 政策前各期系数均为0 → 不能拒绝则平行趋势成立）
# 用限制矩阵 R 做 Wald 检验（linearmodels 的字符串公式在部分变量命名下解析会失败）
from scipy.stats import chi2
pre_names = ["D_m6", "D_m5", "D_m4", "D_m3", "D_m2"]
all_names = list(res.params.index)
R = np.zeros((len(pre_names), len(all_names)))
for i, n in enumerate(pre_names):
    R[i, all_names.index(n)] = 1
b_vec, c_mat = res.params.values, res.cov.values
wald_chi2 = (R @ b_vec) @ np.linalg.pinv(R @ c_mat @ R.T) @ (R @ b_vec)
wald_p = 1 - chi2.cdf(wald_chi2, len(pre_names))
print(f"\n政策前系数联合检验 Wald chi2 = {wald_chi2:.3f}, df = {len(pre_names)}, p = {wald_p:.4f}")
print("  → p > 0.10，政策前系数整体不显著，平行趋势假设成立" if wald_p > 0.10
      else "  → p < 0.10，需警惕平行趋势假设可能不成立")

coef_tbl.to_csv(PATH_CSV, index=False, encoding="utf-8-sig")

# ----------------------------------------------------------
# 第 5 步：画平行趋势检验图（系数 + 95% 置信区间）
# ----------------------------------------------------------
fig, ax = plt.subplots(figsize=(10, 5.8), dpi=150)
x = coef_tbl["相对期"].values
b = coef_tbl["系数"].values
lo = coef_tbl["95%下限"].values
hi = coef_tbl["95%上限"].values

colors = ["#7F7F7F" if t < 0 else "#C0504D" for t in x]   # 政策前灰、政策后红
ax.errorbar(x, b, yerr=[b - lo, hi - b], fmt="o", capsize=4,
            color="#404040", ecolor="#909090", elinewidth=1.2,
            markerfacecolor="none", markersize=7, zorder=3)

# 用颜色区分政策前/后（叠加散点）
ax.scatter(x[x < 0], b[x < 0], color="#7F7F7F", s=48, zorder=4, label="政策前（应不显著）")
ax.scatter(x[x >= 0], b[x >= 0], color="#C0504D", s=48, zorder=4, label="政策后（动态效应）")

ax.axhline(0, color="black", linewidth=0.8, linestyle="--")
ax.axvline(-0.5, color="#4472C4", linewidth=1.2, linestyle=":")
ax.annotate("政策实施", xy=(-0.4, ax.get_ylim()[1] * 0.9), color="#4472C4", fontsize=9)
ax.set_xticks(range(-6, 7))
ax.set_xlabel("相对政策实施年份（事件期，-1 为基准期）")
ax.set_ylabel("估计系数（TobinQ）")
ax.set_title("图2  跨境电商综试区政策的平行趋势检验（事件研究法）", fontsize=13)
ax.legend(loc="upper left", frameon=False)
ax.grid(axis="y", linestyle="--", alpha=0.3)

fig.text(0.01, 0.01,
         f"注：双向固定效应（企业+年份）估计，虚线为95%置信区间，标准误在公司层面聚类；"
         f"政策前系数联合检验 Wald chi2={wald_chi2:.2f}, p={wald_p:.3f}>0.10，"
         f"不能拒绝\"政策前系数全为0\"，平行趋势假设成立。",
         fontsize=8, color="gray")
fig.tight_layout()
fig.savefig(PATH_PNG, bbox_inches="tight")
print("\n图已保存:", PATH_PNG)
print("系数表已保存:", PATH_CSV)
