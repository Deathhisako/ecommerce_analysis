# -*- coding: utf-8 -*-
"""
电商平台销售数据分析 —— 第一个数据分析项目
================================================
数据来源：Olist 巴西电商公开数据集（olist/work-at-olist-data）
目标：从原始订单数据出发，做出一份完整的销售分析，产出 4 张图表 + 结论。

项目结构（在 ecommerce_project/ 下运行）：
    analysis.py        <- 本脚本
    data/*.csv         <- 8 张原始表
    output/*.png       <- 生成的图表

本脚本用「项目驱动」的方式把分析拆成清晰步骤，
每一步都标注了「在做什么、为什么这么做」，方便你理解并能讲给面试官听。
"""

import os
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")                      # 非交互后端，直接在文件里出图
import matplotlib.pyplot as plt
import seaborn as sns

# ---------- 全局设置 ----------
# 先应用 seaborn 风格，再设置中文字体（顺序很重要：set_style 会重置字体）
sns.set_style("whitegrid")
# 中文字体：Windows 下用黑体/微软雅黑，避免中文标题变方块
plt.rcParams["font.sans-serif"] = ["SimHei", "Microsoft YaHei", "sans-serif"]
plt.rcParams["axes.unicode_minus"] = False   # 正常显示负号

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, "源数据")        # 8 张原始表所在目录
OUT = os.path.join(BASE, "输出可视化")      # 图表输出目录
os.makedirs(OUT, exist_ok=True)

# =========================================================
# 步骤 0：读数据、看结构
# 说明：先看清每张表长什么样、有什么字段，再动手分析。
#       这一步是「知己」，不读结构就分析 = 盲人摸象。
# =========================================================
def load_data():
    print("=" * 60)
    print("步骤 0：读取 8 张表")
    print("=" * 60)
    orders = pd.read_csv(os.path.join(DATA, "olist_orders_dataset.csv"))
    items = pd.read_csv(os.path.join(DATA, "olist_order_items_dataset.csv"))
    customers = pd.read_csv(os.path.join(DATA, "olist_customers_dataset.csv"))
    products = pd.read_csv(os.path.join(DATA, "olist_products_dataset.csv"))
    sellers = pd.read_csv(os.path.join(DATA, "olist_sellers_dataset.csv"))
    payments = pd.read_csv(os.path.join(DATA, "olist_order_payments_dataset.csv"))
    reviews = pd.read_csv(os.path.join(DATA, "olist_order_reviews_dataset.csv"))
    category = pd.read_csv(os.path.join(DATA, "product_category_name_translation.csv"))

    for name, df in [("orders", orders), ("items", items), ("customers", customers),
                     ("products", products), ("sellers", sellers), ("payments", payments),
                     ("reviews", reviews), ("category", category)]:
        print(f"  {name:12s} 行数={len(df):8d}  列数={len(df.columns):3d}")

    # 看一眼订单表的缺失情况 —— 缺失值往往是数据质量问题的信号
    print("\n  orders 缺失值统计（前 5 列）:")
    print("  ", orders.isnull().sum().head(5).to_dict())
    return orders, items, customers, products, sellers, payments, reviews, category


# =========================================================
# 步骤 1：数据清洗
# 说明：把「订单表 + 商品明细 + 商品 + 分类」四张表按主键合并成一张分析宽表。
#       这就是 SQL 里 JOIN 的 pandas 等价物 —— 练的就是这个。
#       同时把时间字符串转成真正的日期类型，才能做按月的趋势分析。
# =========================================================
def clean_and_merge(orders, items, products, category):
    print("=" * 60)
    print("步骤 1：数据清洗 + 合并表（JOIN）")
    print("=" * 60)

    # 1) 时间字段转 datetime（"2017-01-01 00:00:00" -> 时间对象）
    orders["purchase_ts"] = pd.to_datetime(orders["order_purchase_timestamp"])
    orders["delivered_ts"] = pd.to_datetime(orders["order_delivered_customer_date"])
    # 派生一个「年月」列，方便按月份分组
    orders["month"] = orders["purchase_ts"].dt.to_period("M").astype(str)

    # 2) 合并订单 + 订单明细（一对多：一个订单有多件商品）—— 内连接，只要有关联的行
    df = orders.merge(items, on="order_id", how="inner")

    # 3) 合并商品表拿到「商品分类」
    df = df.merge(products[["product_id", "product_category_name"]],
                  on="product_id", how="left")

    # 4) 合并分类翻译表，得到英文分类名（很多中文分析用英文分类更清晰）
    df = df.merge(category, on="product_category_name", how="left")

    print(f"  合并后宽表：{len(df):,} 行")
    print(f"  缺失商品分类的行数：{df['product_category_name'].isnull().sum()}")
    # 商品分类缺失的订单，通常商品已下架，先填充为「未知」
    df["product_category_name"] = df["product_category_name"].fillna("unknown")
    df["product_category_name_english"] = df["product_category_name_english"].fillna("unknown")
    print("  已把缺失分类填充为 'unknown'")
    return df


# =========================================================
# 步骤 2：销售整体趋势（月度）
# 说明：按月汇总销售额，画出折线图看走势。
#       为什么看趋势？—— 能回答「平台生意在涨还是跌、有没有旺季/淡季」，
#       这是业务方最关心的第一件事。
# =========================================================
def sales_trend(df):
    print("=" * 60)
    print("步骤 2：销售整体趋势（按月）")
    print("=" * 60)
    monthly = df.groupby("month")["price"].sum().reset_index()
    monthly.columns = ["month", "revenue"]

    # 只看有完整数据的月份（2016-09 到 2018-08），避免首尾不完整月份干扰
    full = monthly[(monthly["month"] >= "2016-09") & (monthly["month"] <= "2018-08")]
    print(f"  覆盖 {len(full)} 个月，总销售额 R${full['revenue'].sum()/1e6:.1f}M")

    plt.figure(figsize=(12, 5))
    plt.plot(full["month"], full["revenue"] / 1e6, marker="o", linewidth=2)
    plt.title("图1：月度销售趋势（2016-09 ~ 2018-08）")
    plt.xlabel("月份")
    plt.ylabel("销售额（百万雷亚尔）")
    plt.xticks(rotation=45)
    plt.tight_layout()
    p = os.path.join(OUT, "01_月度销售趋势.png")
    plt.savefig(p, dpi=150)
    plt.close()
    print(f"  已保存: {p}")
    return full


# =========================================================
# 步骤 3：品类分析
# 说明：按商品分类汇总销售额，看哪些品类最赚钱（Top 10）。
#       为什么？—— 知道哪些品类是「现金牛」，才能指导进货和运营。
# =========================================================
def category_analysis(df):
    print("=" * 60)
    print("步骤 3：品类销售 Top 10")
    print("=" * 60)
    cat = df.groupby("product_category_name_english").agg(
        revenue=("price", "sum"),
        orders=("order_id", "nunique"),
        items=("order_item_id", "count"),
    ).reset_index().sort_values("revenue", ascending=False)

    top = cat.head(10)
    print(top.to_string(index=False))

    plt.figure(figsize=(12, 6))
    sns.barplot(data=top, x="revenue", y="product_category_name_english",
                hue="product_category_name_english", palette="viridis", legend=False)
    plt.title("图2：销售额 Top 10 品类")
    plt.xlabel("销售额（雷亚尔）")
    plt.ylabel("商品品类")
    plt.tight_layout()
    p = os.path.join(OUT, "02_品类销售Top10.png")
    plt.savefig(p, dpi=150)
    plt.close()
    print(f"  已保存: {p}")
    return top


# =========================================================
# 步骤 4：用户分析（RFM 分群）
# 说明：RFM 是客户价值分析的经典方法：
#       R = Recency  最近一次购买距今多少天（越小越活跃）
#       F = Frequency 购买次数（越多越忠诚）
#       M = Monetary  累计消费金额（越大越值钱）
#       把每个客户打上 R/F/M 高低的标签，组合成 8 类，找出「高价值用户」。
#       为什么？—— 20% 的客户往往贡献 80% 的利润，找到他们就能精准运营。
# =========================================================
def rfm_analysis(orders, items):
    print("=" * 60)
    print("步骤 4：用户 RFM 分群")
    print("=" * 60)
    # 每个客户对应的订单
    cust_orders = orders.merge(items[["order_id", "price"]], on="order_id", how="inner")
    # 参考日期 = 全平台最晚一笔订单（作为「现在」）
    ref_date = orders["purchase_ts"].max()

    g = cust_orders.groupby("customer_id")
    rfm = g.agg(
        last_purchase=("purchase_ts", "max"),   # 最近一次购买时间
        freq=("order_id", "nunique"),           # 购买次数（去重订单）
        monetary=("price", "sum"),              # 累计消费
    ).reset_index()
    rfm["recency"] = (ref_date - rfm["last_purchase"]).dt.days  # 距今天数

    # R/M 阈值：
    #   R —— 业务化「活跃窗口」：最近 R_ACTIVE_DAYS 天内购买过才算活跃（高）。
    #        用固定业务阈值（100 天）替代统计中位数切分，更贴近「近期活跃 = 高价值」的运营直觉。
    #   M —— 用中位数切分（累计消费超过一半客户即算高消费）。
    #   F —— 所有客户都只购买 1 次（无区分度），故不参与高价值判定。
    R_ACTIVE_DAYS = 100          # 最近 100 天内购买过 = 活跃（业务阈值）
    f_med = rfm["freq"].median()
    m_med = rfm["monetary"].median()

    rfm["R"] = np.where(rfm["recency"] <= R_ACTIVE_DAYS, "高", "低")  # R 越小越好
    rfm["F"] = np.where(rfm["freq"] >= f_med, "高", "低")
    rfm["M"] = np.where(rfm["monetary"] >= m_med, "高", "低")
    # 高价值 = R 高（近期活跃）+ F 高（频繁）+ M 高（消费多）
    rfm["segment"] = rfm["R"] + rfm["F"] + rfm["M"]
    rfm["is_high_value"] = (rfm["segment"] == "高高高")

    print(f"  客户总数：{len(rfm):,}")
    print(f"  高价值判定：R ≤ {R_ACTIVE_DAYS} 天（最近活跃）+ M ≥ {m_med:.1f} 雷亚尔（高消费，中位数）")
    print(f"  高价值用户数：{rfm['is_high_value'].sum():,} "
          f"（占 {rfm['is_high_value'].mean()*100:.1f}%）")
    hv_rev = rfm.loc[rfm["is_high_value"], "monetary"].sum()
    print(f"  高价值用户贡献销售额：R${hv_rev/1e6:.1f}M "
          f"（占全部 {rfm['monetary'].sum()/1e6:.1f}M 的 {hv_rev/rfm['monetary'].sum()*100:.1f}%）")

    # ================= 图3：RFM 用户分群（已修复） =================
    # 修复说明：
    #   1) F（购买次数）用的是「原始真实购买次数」，并未做归一化。
    #      经检查：98,666 位客户全部只购买了 1 次（Olist 数据集特性：多数客户只下一单），
    #      因此 F 维度没有任何区分度，不能再把 F 作为散点图横轴（否则所有点挤成一条竖线）。
    #   2) 高价值用户实际由 R（最近购买，越小越活跃）和 M（累计消费）决定，
    #      所以图3 改为：左 = F 分布（证明无区分度）+ 右 = R × M 散点（log y + 抖动 + 透明度）。
    n_freq = rfm["freq"].nunique()
    print(f"  购买次数 F 的唯一取值数：{n_freq}（全部取值：{sorted(rfm['freq'].unique())[:10]}）")
    if n_freq <= 1:
        print("  [注意] F 维度无区分度：所有客户都只购买了 1 次，F 无法区分客户。")
        print("  [注意] 高价值用户实际由 R（最近购买）和 M（累计消费）决定，图3 改用 R × M 展示。")

    fig, axes = plt.subplots(1, 2, figsize=(16, 6))

    # 左面板：F 购买次数分布 —— 直观证明 F 无区分度
    freq_counts = rfm["freq"].value_counts().sort_index()
    sns.barplot(x=freq_counts.index, y=freq_counts.values, ax=axes[0], color="#4C72B0")
    axes[0].set_title("（a）购买次数 F 分布：所有客户均只购买 1 次", fontsize=12)
    axes[0].set_xlabel("购买次数 F")
    axes[0].set_ylabel("客户数")
    axes[0].set_ylim(0, freq_counts.values.max() * 1.15)
    axes[0].annotate(f"{len(rfm):,} 位客户\n全部 F = 1",
                     xy=(0, freq_counts.values[0]),
                     xytext=(0.25, freq_counts.values[0] * 0.85),
                     arrowprops=dict(arrowstyle="->"), fontsize=10)

    # 右面板：R × M 散点 —— log y 轴处理长尾 + 抖动防重叠 + 透明度
    sample = rfm.sample(min(8000, len(rfm)), random_state=42)  # 抽 8000 个点防止拥挤
    rng = np.random.default_rng(42)
    plot_df = sample[["recency", "monetary", "is_high_value"]].copy()
    # R 是整数天数，加轻微抖动避免重叠成线；M 用 log 轴
    plot_df["recency_jitter"] = plot_df["recency"] + rng.uniform(-3, 3, size=len(plot_df))
    sns.scatterplot(data=plot_df, x="recency_jitter", y="monetary",
                    hue="is_high_value", palette={True: "red", False: "gray"},
                    alpha=0.35, s=12, ax=axes[1])
    axes[1].set_yscale("log")
    axes[1].set_title("（b）R（最近购买）× M（累计消费），红 = 高价值", fontsize=12)
    axes[1].set_xlabel("最近购买距今 R（天，越小越活跃）")
    axes[1].set_ylabel("累计消费 M（雷亚尔，log 轴）")
    # 高价值边界：R ≤ 100 天（活跃窗口）——红色高价值用户应集中在竖线左侧
    axes[1].axvline(R_ACTIVE_DAYS, color="red", linestyle="--", linewidth=1.2)
    axes[1].text(R_ACTIVE_DAYS + 6, axes[1].get_ylim()[1],
                 f"R={R_ACTIVE_DAYS}天", color="red", fontsize=9, va="top")
    axes[1].legend(title="高价值")

    fig.suptitle(f"图3：用户 RFM 分群 —— 高价值 = R ≤ {R_ACTIVE_DAYS} 天（近期活跃）× M 高消费", fontsize=15)
    plt.tight_layout(rect=[0, 0, 1, 0.95])
    p = os.path.join(OUT, "03_RFM用户分群.png")
    plt.savefig(p, dpi=150)
    plt.close()
    print(f"  已保存: {p}")
    return rfm


# =========================================================
# 步骤 5：配送与评价
# 说明：把订单和评价表合并，算每单的「配送天数」，对比好评/差评的配送速度。
#       为什么？—— 配送慢是差评的常见原因，找到它就能优化物流、减少差评。
# =========================================================
def delivery_review(orders, reviews):
    print("=" * 60)
    print("步骤 5：配送时效 vs 评价")
    print("=" * 60)
    r = orders.merge(reviews[["order_id", "review_score"]], on="order_id", how="inner")
    r = r.dropna(subset=["delivered_ts", "purchase_ts"])
    r["delivery_days"] = (r["delivered_ts"] - r["purchase_ts"]).dt.days
    # 只看合理值（0~90 天），去掉异常
    r = r[(r["delivery_days"] >= 0) & (r["delivery_days"] <= 90)]

    r["sentiment"] = np.where(r["review_score"] <= 2, "差评(1-2星)",
                     np.where(r["review_score"] == 3, "中评(3星)", "好评(4-5星)"))
    stat = r.groupby("sentiment")["delivery_days"].agg(["mean", "median", "count"]).reset_index()
    print(stat.to_string(index=False))

    plt.figure(figsize=(11, 6))
    sns.barplot(data=stat, x="sentiment", y="mean", hue="sentiment", palette="RdYlGn", legend=False)
    plt.title("图4：不同评价的平均配送天数")
    plt.xlabel("评价")
    plt.ylabel("平均配送天数")
    for i, v in enumerate(stat["mean"]):
        plt.text(i, v + 0.1, f"{v:.1f}天", ha="center")
    plt.tight_layout()
    p = os.path.join(OUT, "04_配送天数与评价.png")
    plt.savefig(p, dpi=150)
    plt.close()
    print(f"  已保存: {p}")
    return stat


# =========================================================
# 主流程
# =========================================================
if __name__ == "__main__":
    print("开始电商销售数据分析 ...\n")
    orders, items, customers, products, sellers, payments, reviews, category = load_data()
    df = clean_and_merge(orders, items, products, category)
    sales_trend(df)
    category_analysis(df)
    rfm_analysis(orders, items)
    delivery_review(orders, reviews)

    print("\n" + "=" * 60)
    print("✅ 全部分析完成！图表已保存到 输出可视化/ 文件夹")
    print("=" * 60)
