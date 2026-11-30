# -*- coding: utf-8 -*-
"""把 analysis.py 转成 analysis.ipynb（Jupyter Notebook），按步骤拆成单元格。"""
import ast, json, os

BASE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(BASE, "analysis.py")
OUT = os.path.join(BASE, "notebook", "analysis.ipynb")

src = open(SRC, encoding="utf-8").read()
tree = ast.parse(src)

# 收集所有函数定义（名称、起始行、结束行），按出现顺序
funcs = []
for node in tree.body:
    if isinstance(node, ast.FunctionDef):
        funcs.append((node.name, node.lineno, node.end_lineno))

lines = src.split("\n")
# 顶部 = 从开头到第一个函数定义之前（import + 全局设置）
top_end = funcs[0][1] - 1 if funcs else len(lines)
top_code = "\n".join(lines[:top_end])

cells = []

def md(text):
    return {"cell_type": "markdown", "metadata": {}, "source": text.splitlines(keepends=True)}

def code(text):
    return {"cell_type": "code", "execution_count": None, "metadata": {},
            "outputs": [], "source": text.splitlines(keepends=True)}

# 标题
cells.append(md(
    "# 电商平台销售数据分析（Olist）\n"
    "> 第一个数据分析项目 · 项目驱动 + AI 辅助\n"
    ">\n"
    "> 数据：`data/*.csv`（Olist 巴西电商公开数据集）\n"
    "> 流程：读数据 → 清洗合并 → 销售趋势 → 品类分析 → RFM 用户分群 → 配送与评价\n"
    "> 输出：`output/*.png`（4 张图）\n"
))
cells.append(code(top_code))

# 每个函数 = 一个 markdown 讲解 + 一个 code 单元格
for name, start, end in funcs:
    fn_code = "\n".join(lines[start - 1:end])
    # 提取函数 docstring 第一行作为步骤说明
    doc = ""
    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef) and node.name == name and node.body:
            first = node.body[0]
            if isinstance(first, ast.Expr) and isinstance(first.value, ast.Constant) and isinstance(first.value.value, str):
                doc = first.value.value.strip().split("\n")[0]
            break
    cells.append(md(f"## 步骤：`{name}()`\n\n{doc}"))
    cells.append(code(fn_code))

# 运行入口
cells.append(md("## 运行全部\n\n把上面 6 步函数按顺序执行一次："))
run = (
    "# 运行整个分析\n"
    "orders, items, customers, products, sellers, payments, reviews, category = load_data()\n"
    "df = clean_and_merge(orders, items, products, category)\n"
    "sales_trend(df)\n"
    "category_analysis(df)\n"
    "rfm_analysis(orders, items)\n"
    "delivery_review(orders, reviews)\n"
    "print('完成！图表已保存到 output/')"
)
cells.append(code(run))

nb = {
    "cells": cells,
    "metadata": {
        "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
        "language_info": {"name": "python", "version": "3.13"},
    },
    "nbformat": 4,
    "nbformat_minor": 5,
}

os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, "w", encoding="utf-8") as f:
    json.dump(nb, f, ensure_ascii=False, indent=1)
print(f"✅ 已生成: {OUT}")
print(f"   共 {len(cells)} 个单元格（{sum(1 for c in cells if c['cell_type']=='code')} 个代码 + {sum(1 for c in cells if c['cell_type']=='markdown')} 个说明）")
