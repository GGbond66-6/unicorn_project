# -*- coding: utf-8 -*-
"""
数据清洗脚本：独角兽公司数据集
来源：CB Insights "The Complete List Of Unicorn Companies"
       (GitHub 镜像: erikgregorywebb/data, 抓取日期 2022-06-06)

清洗内容：
1. 字段标准化重命名
2. valuation: 去除 "$" 符号 -> 数值 (单位: 十亿美元)
3. date_joined: 字符串 -> datetime，并提取 year
4. 缺失值处理 (city / select_investors)
5. 去重检查
6. 输出干净数据 clean_unicorns.csv
"""
import pandas as pd
import numpy as np

RAW = "data/cb-unicorns-2022-06-06.csv"
OUT = "data/clean_unicorns.csv"

df = pd.read_csv(RAW)
print(f"[1] 原始数据形状: {df.shape}")

# 1. 重命名，对齐原题语义
df = df.rename(columns={
    "company": "company_name",
    "valuation": "valuation_billions",
    "date_joined": "date_joined",
})

# 2. valuation: "$140" -> 140.0 (十亿美元)
df["valuation_billions"] = (
    df["valuation_billions"]
    .str.replace("$", "", regex=False)
    .astype(float)
)
print(f"[2] valuation 转换完成，范围: "
      f"{df['valuation_billions'].min():.2f} ~ {df['valuation_billions'].max():.2f} ($B)")

# 3. date_joined -> datetime + 提取 year
df["date_joined"] = pd.to_datetime(df["date_joined"], format="%m/%d/%Y", errors="coerce")
df["year_joined"] = df["date_joined"].dt.year
print(f"[3] 日期转换完成，时间范围: {df['date_joined'].min().date()} ~ {df['date_joined'].max().date()}")

# 4. 缺失值处理
print(f"[4] 清洗前缺失值: city={df['city'].isna().sum()}, "
      f"select_investors={df['select_investors'].isna().sum()}")
df["city"] = df["city"].fillna("Unknown")
df["select_investors"] = df["select_investors"].fillna("Undisclosed")
# 清理投资人列表两侧空格
df["select_investors"] = df["select_investors"].str.strip()

# 5. 去重检查 (按 company_name)
dup = df["company_name"].duplicated().sum()
print(f"[5] 重复公司名数量: {dup}")
if dup:
    df = df.drop_duplicates(subset="company_name", keep="first")

# 6. 数据一致性：所有估值应 >= 1 (十亿美元)，即独角兽门槛
below_threshold = (df["valuation_billions"] < 1).sum()
print(f"[6] 估值低于 10 亿美元门槛的记录数: {below_threshold}")
if below_threshold:
    print("     (注: 数据源可能包含部分估值下调至门槛以下的历史独角兽)")

# 7. 输出
df = df[[
    "company_id", "company_name", "valuation_billions", "date_joined",
    "year_joined", "country", "city", "industry", "select_investors"
]]
df.to_csv(OUT, index=False, encoding="utf-8-sig")
print(f"\n[完成] 清洗后数据已保存至 {OUT}")
print(f"       最终形状: {df.shape}")
print(f"       年份范围: {df['year_joined'].min()} ~ {df['year_joined'].max()}")
print(f"       行业数量: {df['industry'].nunique()}, 国家数量: {df['country'].nunique()}")
