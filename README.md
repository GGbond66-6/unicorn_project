# 独角兽公司行业趋势与估值分析

复现 DataCamp《Analyzing Unicorn Companies》项目，面向投资机构研究高增长公司的行业趋势与估值水平。

## 项目背景与分析目标

**独角兽（Unicorn）** 指估值超过 10 亿美元的未上市初创公司。本项目的核心问题：

> 在 2019–2021 年间，哪些行业产生了最多的新独角兽？这些行业的估值水平如何随时间变化？

围绕该问题展开四类分析：行业趋势、增长速率、估值分布、地理与资本分布。

## 数据来源

| 项目 | 说明 |
|------|------|
| 原始来源 | CB Insights《The Complete List Of Unicorn Companies》 |
| 获取方式 | 公开镜像数据集（GitHub `erikgregorywebb/data`），抓取日期 2022-06-06 |
| 规模 | 1141 家公司、47 个国家、17 个行业 |

字段：`company_id`、`company_name`、`valuation_billions`（估值，十亿美元）、`date_joined`、`year_joined`、`country`、`city`、`industry`、`select_investors`。

> 相对 DataCamp 原题的数据缺口：原题另含 `funding`（累计融资额）与 `year_founded`（成立年份）字段，公开榜单未披露，详见报告第八节。

## 目录结构

```
unicorn_project/
├── data/        原始数据 + 清洗后数据 + 核心结果表
├── scripts/     clean_data.py（清洗）+ analysis.py（分析+绘图）
├── figures/     7 张可视化图表
└── report/      分析报告.md + 简历改写.md
```

## 复现方法

```bash
# 依赖：Python 3.8+、pandas、matplotlib
pip install pandas matplotlib

python scripts/clean_data.py   # 数据清洗
python scripts/analysis.py     # 分析 + 生成图表
```

## 核心结论

- **金融科技**是 2019–2021 年最强独角兽来源行业（3 年 173 家），领先互联网软件与服务（152 家）、电商与 DTC（75 家）。
- **2021 年是爆发年**：头部行业新增独角兽数量骤增至前两年的 5~8 倍（Fintech 从 20 家跃升至 137 家）。
- **估值与数量负相关**：数量激增的同时行业平均估值走低（Fintech 从 $6.67B 降至 $2.76B），反映"独角兽门槛通胀"。
- **地理高度集中**：美国（612 家）+ 中国（174 家）合计贡献约 69% 的独角兽。

## 许可

数据来自公开渠道（CB Insights 公开榜单），仅用于学习与研究用途。
