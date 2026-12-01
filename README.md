# 电商平台销售数据分析（Olist）

## 📌 项目简介

基于 **Olist 巴西电商公开数据集**，从原始订单数据出发，完成一份完整的电商销售数据分析。
项目覆盖：**数据清洗 → 销售趋势 → 品类分析 → RFM 用户分群 → 配送与评价**，最终产出 **4 张分析图表 + 1 份分析报告**。

> 适用场景：数据分析实习 / 求职作品集项目（数据源真实、流程完整、可复现）。

## 🛠 技术栈

- **Python 3.13**
- **pandas**（数据处理、合并、分组统计）
- **matplotlib / seaborn**（可视化）
- **Jupyter Notebook**（notebook/analysis.ipynb，也可用 analysis.py 直接跑）

## 📂 目录结构

```
ecommerce_project/
├── analysis.py            # 完整分析脚本（可直接运行）
├── make_notebook.py       # 由 analysis.py 生成 ipynb 的小工具
├── REPORT.md              # 分析报告（结论与建议）
├── README.md              # 本文件
├── 源数据/                # 8 张原始数据表（来自 Olist）
│   ├── olist_orders_dataset.csv
│   ├── olist_order_items_dataset.csv
│   ├── olist_customers_dataset.csv
│   ├── olist_products_dataset.csv
│   ├── olist_sellers_dataset.csv
│   ├── olist_order_payments_dataset.csv
│   ├── olist_order_reviews_dataset.csv
│   └── product_category_name_translation.csv
├── 笔记本/
│   └── analysis.ipynb     # Jupyter Notebook 版本
└── 输出可视化/            # 分析结果图表
    ├── 01_月度销售趋势.png
    ├── 02_品类销售Top10.png
    ├── 03_RFM用户分群.png
    └── 04_配送天数与评价.png
```

## 🚀 如何复现

```bash
# 1. 安装依赖
pip install pandas matplotlib seaborn

# 2. 运行完整分析（生成图表到 输出可视化/）
python analysis.py

# 3. 或使用 Notebook 版：jupyter notebook 笔记本/analysis.ipynb
```

## 🔍 分析流程（每一步做什么）

| 步骤 | 内容 | 回答的业务问题 |
|------|------|----------------|
| 0 | 读 8 张表、看结构、查缺失 | 数据长什么样、质量如何 |
| 1 | 清洗 + JOIN 合并成宽表 | 建立可分析的数据视图 |
| 2 | 月度销售趋势 | 生意涨跌、有无旺季 |
| 3 | 品类销售 Top 10 | 哪些品类是现金牛 |
| 4 | RFM 用户分群 | 谁是高价值用户 |
| 5 | 配送时效 vs 评价 | 差评是否因配送慢 |

## 📊 核心结论

1. **总销售额 R$13.6M**（23 个月），2017-11 黑五大促出现全年峰值。
2. **Top 品类**：健康美妆、手表礼品、家纺家具。
3. **高价值用户占 5.7%**（近期 100 天内活跃且高消费），却贡献 **9.6%** 销售额——核心客群聚焦度高。
4. **差评订单平均配送 19.4 天**，远慢于好评的 10.6 天——物流是差评主因。

## 📄 数据来源

- **Olist**（巴西电商）公开数据集
- 原始仓库：`olist/work-at-olist-data`（GitHub）
- 共 8 张关联表：orders / order_items / customers / products / sellers / payments / reviews / category

## 👤 作者

- 刘佳灿
- 联系方式：2127907437@qq.com
