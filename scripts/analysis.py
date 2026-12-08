# -*- coding: utf-8 -*-
"""
数据分析 + 可视化：独角兽公司
复现 DataCamp "Analyzing Unicorn Companies" 项目，并做扩展分析。

核心问题（复现原题）：
  找出 2019-2021 年产生新独角兽最多的 3 个行业，
  统计每个行业每年的新独角兽数量与平均估值（十亿美元）。

扩展分析：
  - 全球独角兽数量随时间的增长趋势
  - 估值分布（Top 公司 / 分位）
  - 地理分布（国家 / 大洲）
  - 头部投资机构
"""
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

# 中文字体
for f in ["Microsoft YaHei", "SimHei"]:
    if f in {x.name for x in font_manager.fontManager.ttflist}:
        plt.rcParams["font.sans-serif"] = [f]
        break
plt.rcParams["axes.unicode_minus"] = False
plt.rcParams["figure.dpi"] = 110

DATA = "data/clean_unicorns.csv"
FIG = "figures/"
df = pd.read_csv(DATA, parse_dates=["date_joined"])

print("=" * 60)
print("【核心问题】2019-2021 年 TOP3 独角兽行业")
print("=" * 60)

# ---- 1. 找出 2019-2021 产生独角兽最多的 3 个行业 ----
mask = df["year_joined"].isin([2019, 2020, 2021])
recent = df[mask]
top3 = (
    recent.groupby("industry")["company_name"]
    .count()
    .sort_values(ascending=False)
    .head(3)
)
top3_industries = top3.index.tolist()
print("2019-2021 产生独角兽最多的 3 个行业:")
for ind, cnt in top3.items():
    print(f"  - {ind}: {cnt} 家")

# ---- 2. 每年每行业的新独角兽数量 + 平均估值 ----
sub = recent[recent["industry"].isin(top3_industries)]
result = (
    sub.groupby(["industry", "year_joined"])
    .agg(
        num_unicorns=("company_name", "count"),
        avg_valuation_billions=("valuation_billions", "mean"),
    )
    .reset_index()
    .rename(columns={"year_joined": "year"})
)
result["avg_valuation_billions"] = result["avg_valuation_billions"].round(2)
result = result.sort_values(["year", "num_unicorns"], ascending=[True, False])
print("\n结果表 (industry / year / num_unicorns / avg_valuation_billions):")
print(result.to_string(index=False))

# 保存核心结果
result.to_csv("data/core_result.csv", index=False, encoding="utf-8-sig")

# =========================================================
# 图表 1：TOP3 行业每年新独角兽数量（分组柱状图）
# =========================================================
fig, ax = plt.subplots(figsize=(9, 5))
industries_plot = top3_industries
years = [2019, 2020, 2021]
x = np.arange(len(years))
width = 0.26
colors = ["#e74c3c", "#3498db", "#2ecc71"]
for i, ind in enumerate(industries_plot):
    vals = []
    for y in years:
        v = result[(result["industry"] == ind) & (result["year"] == y)]["num_unicorns"]
        vals.append(v.iloc[0] if len(v) else 0)
    ax.bar(x + (i - 1) * width, vals, width, label=ind, color=colors[i])
    for j, v in enumerate(vals):
        ax.text(x[j] + (i - 1) * width, v + 0.3, str(v),
                ha="center", va="bottom", fontsize=9)
ax.set_xticks(x)
ax.set_xticklabels([str(y) for y in years])
ax.set_xlabel("年份")
ax.set_ylabel("新独角兽数量")
ax.set_title("2019-2021 年 TOP3 行业新独角兽数量")
ax.legend()
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)
plt.tight_layout()
plt.savefig(FIG + "fig1_top3_industries_count.png", bbox_inches="tight")
plt.close()

# =========================================================
# 图表 2：TOP3 行业平均估值趋势（折线图）
# =========================================================
fig, ax = plt.subplots(figsize=(9, 5))
for ind, c in zip(industries_plot, colors):
    vals = []
    for y in years:
        v = result[(result["industry"] == ind) & (result["year"] == y)]["avg_valuation_billions"]
        vals.append(v.iloc[0] if len(v) else np.nan)
    ax.plot(years, vals, marker="o", linewidth=2, label=ind, color=c)
ax.set_xlabel("年份")
ax.set_ylabel("平均估值 (十亿美元)")
ax.set_title("2019-2021 年 TOP3 行业平均估值趋势")
ax.legend()
ax.grid(alpha=0.3)
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)
plt.tight_layout()
plt.savefig(FIG + "fig2_top3_avg_valuation.png", bbox_inches="tight")
plt.close()

# =========================================================
# 图表 3：全球独角兽数量随时间增长（累计）
# =========================================================
yearly = df.groupby("year_joined")["company_name"].count().sort_index()
yearly_cum = yearly.cumsum()
fig, ax = plt.subplots(figsize=(9, 5))
ax.bar(yearly.index, yearly.values, color="#3498db", alpha=0.85, label="每年新增")
ax2 = ax.twinx()
ax2.plot(yearly_cum.index, yearly_cum.values, color="#e74c3c", marker="o",
         linewidth=2, label="累计数量")
ax.set_xlabel("加入独角兽俱乐部的年份")
ax.set_ylabel("每年新增数量", color="#3498db")
ax2.set_ylabel("累计数量", color="#e74c3c")
ax.set_title("全球独角兽数量增长趋势 (2011-2022)")
ax.spines["top"].set_visible(False)
ax2.spines["top"].set_visible(False)
plt.tight_layout()
plt.savefig(FIG + "fig3_unicorn_growth.png", bbox_inches="tight")
plt.close()

# =========================================================
# 图表 4：估值分布 Top 15 公司（水平条形图）
# =========================================================
top15 = df.nlargest(15, "valuation_billions")[["company_name", "valuation_billions"]]
top15 = top15.sort_values("valuation_billions")
fig, ax = plt.subplots(figsize=(9, 6))
ax.barh(top15["company_name"], top15["valuation_billions"], color="#8e44ad")
for i, v in enumerate(top15["valuation_billions"]):
    ax.text(v + 1, i, f"${v:.0f}B", va="center", fontsize=9)
ax.set_xlabel("估值 (十亿美元)")
ax.set_title("全球估值最高的 15 家独角兽")
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)
plt.tight_layout()
plt.savefig(FIG + "fig4_top15_valuation.png", bbox_inches="tight")
plt.close()

# =========================================================
# 图表 5：行业分布（Top 12 行业独角兽数量）
# =========================================================
ind_count = df["industry"].value_counts().head(12).sort_values()
fig, ax = plt.subplots(figsize=(9, 6))
ax.barh(ind_count.index, ind_count.values, color="#16a085")
for i, v in enumerate(ind_count.values):
    ax.text(v + 2, i, str(v), va="center", fontsize=9)
ax.set_xlabel("独角兽数量")
ax.set_title("全球独角兽行业分布 (Top 12)")
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)
plt.tight_layout()
plt.savefig(FIG + "fig5_industry_distribution.png", bbox_inches="tight")
plt.close()

# =========================================================
# 图表 6：国家分布（Top 10 国家）
# =========================================================
country_count = df["country"].value_counts().head(10).sort_values()
fig, ax = plt.subplots(figsize=(9, 6))
ax.barh(country_count.index, country_count.values, color="#e67e22")
for i, v in enumerate(country_count.values):
    ax.text(v + 2, i, str(v), va="center", fontsize=9)
ax.set_xlabel("独角兽数量")
ax.set_title("全球独角兽国家分布 (Top 10)")
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)
plt.tight_layout()
plt.savefig(FIG + "fig6_country_distribution.png", bbox_inches="tight")
plt.close()

# =========================================================
# 图表 7：头部投资机构（Top 15）
# =========================================================
investors = (
    df["select_investors"]
    .str.split(",")
    .explode()
    .str.strip()
)
investors = investors[investors != "Undisclosed"]
vc_count = investors.value_counts().head(15).sort_values()
fig, ax = plt.subplots(figsize=(9, 6))
ax.barh(vc_count.index, vc_count.values, color="#c0392b")
for i, v in enumerate(vc_count.values):
    ax.text(v + 1, i, str(v), va="center", fontsize=9)
ax.set_xlabel("投资的独角兽数量")
ax.set_title("投资独角兽最多的机构 (Top 15)")
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)
plt.tight_layout()
plt.savefig(FIG + "fig7_top_investors.png", bbox_inches="tight")
plt.close()

print("\n[完成] 所有图表已保存至 figures/ 目录")
print("\n=== 关键统计摘要 ===")
print(f"独角兽总数: {len(df)}")
print(f"估值中位数: ${df['valuation_billions'].median():.1f}B")
print(f"估值均值: ${df['valuation_billions'].mean():.1f}B")
print(f"国家数量: {df['country'].nunique()}, 行业数量: {df['industry'].nunique()}")
print(f"Top1 国家: {df['country'].value_counts().idxmax()} ({df['country'].value_counts().max()} 家)")
print(f"Top1 行业: {df['industry'].value_counts().idxmax()} ({df['industry'].value_counts().max()} 家)")
print(f"Top1 投资机构: {investors.value_counts().idxmax()} ({investors.value_counts().max()} 家)")
