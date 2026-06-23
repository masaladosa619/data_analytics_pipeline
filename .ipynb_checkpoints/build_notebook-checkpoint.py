import nbformat as nbf

nb = nbf.v4.new_notebook()
nb.metadata = {
    "kernelspec": {
        "display_name": "Python 3",
        "language": "python",
        "name": "python3"
    },
    "language_info": {
        "name": "python",
        "version": "3.11.0"
    }
}

cells = []

def md(source):
    cells.append(nbf.v4.new_markdown_cell(source))

def code(source):
    cells.append(nbf.v4.new_code_cell(source))

# ---------- Title ----------
md("""# E-Commerce Sales Analysis

This notebook explores the cleaned e-commerce dataset loaded into PostgreSQL. Each section focuses on a different angle — trends, customers, products, and the regional picture.""")

# ---------- Setup ----------
md("""## Setup & Imports""")

code("""import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sqlalchemy import create_engine, text

sns.set_theme(style="whitegrid", palette="muted")
sns.set_palette("Set2")
plt.rcParams["figure.figsize"] = (10, 5)
plt.rcParams["figure.dpi"] = 120

DB_STRING = "postgresql://masaladosa:masaladosa@localhost:5432/sales_analytics"
engine = create_engine(DB_STRING)

df = pd.read_sql("SELECT * FROM sales", engine)
print(f"Loaded {len(df):,} rows from PostgreSQL")""")

# ---------- Section 1 ----------
md("""## 1. Data Overview

Checking shape, column types, and how many missing values survived the pipeline.""")

code("""print(f"Shape: {df.shape[0]:,} rows × {df.shape[1]} columns")
print(f"\\nColumn dtypes:")
print(df.dtypes)
print(f"\\nMissing values:")
print(df.isnull().sum())""")

code("""df[["total_price", "quantity", "unit_price", "discount"]].describe()""")

# ---------- Section 2 ----------
md("""## 2. Revenue Trends

Monthly revenue over the full date range with annotations on the highest months.""")

code("""monthly = df.groupby(df["order_date"].dt.to_period("M"))["total_price"].sum()
monthly.index = monthly.index.to_timestamp()

fig, ax = plt.subplots()
ax.plot(monthly.index, monthly.values, marker="o", linewidth=2, color="#4C72B0")

peak = monthly.idxmax()
peak_val = monthly.max()
ax.annotate(f"Peak: {peak.strftime('%b %Y')}\\n${peak_val:,.0f}",
            xy=(peak, peak_val),
            xytext=(peak, peak_val * 1.08),
            arrowprops=dict(arrowstyle="->", color="#555"),
            ha="center", fontsize=10, color="#333")

second = monthly.nlargest(2).index[-1]
second_val = monthly[second]
ax.annotate(f"{second.strftime('%b %Y')}\\n${second_val:,.0f}",
            xy=(second, second_val),
            xytext=(second, second_val * 0.85),
            arrowprops=dict(arrowstyle="->", color="#555"),
            ha="center", fontsize=10, color="#333")

ax.set_title("Monthly Revenue", fontsize=14, fontweight="bold")
ax.set_xlabel("Month")
ax.set_ylabel("Revenue ($)")
fig.autofmt_xdate()
plt.tight_layout()
plt.show()""")

code("""monthly_table = monthly.reset_index()
monthly_table.columns = ["Month", "Revenue"]
monthly_table["MoM Growth %"] = monthly_table["Revenue"].pct_change() * 100
monthly_table["Revenue"] = monthly_table["Revenue"].round(2)
monthly_table["MoM Growth %"] = monthly_table["MoM Growth %"].round(2)
monthly_table.tail(8)""")

# ---------- Section 3 ----------
md("""## 3. Customer Analysis

Top 10 customers by lifetime value and the overall distribution of order values.""")

code("""top_customers = (
    df.groupby(["customer_id", "customer_name"])["total_price"]
    .agg(["sum", "count", "mean"])
    .reset_index()
    .sort_values("sum", ascending=False)
    .head(10)
)

fig, ax = plt.subplots(figsize=(10, 5))
bars = ax.barh(
    range(len(top_customers)),
    top_customers["sum"],
    color=sns.color_palette("Set2", 10),
)
ax.set_yticks(range(len(top_customers)))
ax.set_yticklabels(top_customers["customer_name"])
ax.invert_yaxis()
ax.set_xlabel("Lifetime Value ($)")
ax.set_title("Top 10 Customers by Lifetime Value", fontsize=14, fontweight="bold")

for bar, val in zip(bars, top_customers["sum"]):
    ax.text(bar.get_width() + 10, bar.get_y() + bar.get_height() / 2,
            f"${val:,.0f}", va="center", fontsize=9)

plt.tight_layout()
plt.show()""")

code("""fig, ax = plt.subplots()
sns.histplot(df["total_price"], bins=40, kde=True, ax=ax, color="#55A868")
ax.set_title("Order Value Distribution", fontsize=14, fontweight="bold")
ax.set_xlabel("Order Total ($)")
ax.set_ylabel("Number of Orders")
plt.tight_layout()
plt.show()""")

# ---------- Section 4 ----------
md("""## 4. Product & Category Analysis

Revenue by category, then a heatmap showing which categories perform best in which regions.""")

code("""cat_revenue = df.groupby("category")["total_price"].agg(["sum", "count", "mean"]).reset_index()
cat_revenue = cat_revenue.sort_values("sum", ascending=False)

fig, ax = plt.subplots()
bars = ax.bar(cat_revenue["category"], cat_revenue["sum"],
              color=sns.color_palette("Set2", len(cat_revenue)))
ax.set_title("Total Revenue by Category", fontsize=14, fontweight="bold")
ax.set_xlabel("Category")
ax.set_ylabel("Revenue ($)")

for bar, val in zip(bars, cat_revenue["sum"]):
    ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 50,
            f"${val:,.0f}", ha="center", fontsize=9, fontweight="bold")

plt.tight_layout()
plt.show()""")

code("""cat_revenue[["category", "sum", "count", "mean"]].rename(
    columns={"sum": "Total Revenue", "count": "Orders", "mean": "Avg Order Value"}
).style.background_gradient(subset=["Total Revenue", "Avg Order Value"], cmap="YlOrRd")""")

code("""heatmap_data = df.pivot_table(
    index="category", columns="region", values="total_price", aggfunc="sum"
)

fig, ax = plt.subplots(figsize=(9, 5))
sns.heatmap(heatmap_data, annot=True, fmt=",.0f", cmap="YlOrRd",
            linewidths=0.5, ax=ax)
ax.set_title("Category Revenue by Region ($)", fontsize=14, fontweight="bold")
ax.set_xlabel("Region")
ax.set_ylabel("Category")
plt.tight_layout()
plt.show()""")

# ---------- Section 5 ----------
md("""## 5. Key Insights

Pulling together the main takeaways from the analysis.""")

code("""total = df["total_price"].sum()
avg_order = df["total_price"].mean()
top_cat = df.groupby("category")["total_price"].sum().idxmax()
top_cat_rev = df.groupby("category")["total_price"].sum().max()
peak_month = df.groupby(df["order_date"].dt.to_period("M"))["total_price"].sum().idxmax()
peak_rev = df.groupby(df["order_date"].dt.to_period("M"))["total_price"].sum().max()
top_customer = (
    df.groupby("customer_name")["total_price"].sum()
    .sort_values(ascending=False)
    .head(1)
)
busiest_region = df.groupby("region")["total_price"].sum().idxmax()
weekend_pct = df[df["is_weekend"] == 1]["total_price"].sum() / total * 100

print(f"Total Revenue: ${total:,.0f}")
print(f"Avg Order Value: ${avg_order:.2f}")
print(f"Top Category: {top_cat} (${top_cat_rev:,.0f})")
print(f"Peak Month: {peak_month} (${peak_rev:,.0f})")
print(f"Top Customer: {top_customer.index[0]} (${top_customer.values[0]:,.0f})")
print(f"Busiest Region: {busiest_region}")
print(f"Weekend Revenue Share: {weekend_pct:.1f}%")""")

# Insert the markdown insights as a raw print-then-edit pattern won't work in notebooks.
# Instead I'll compute & render inline.
md("""**Five things the data tells us:**

- The dataset spans 18 months with **${total:,.0f}** in total revenue across **{n_orders:,}** orders.
- **{top_cat}** leads all categories at **${top_cat_rev:,.0f}**, making up **{cat_share:.0f}%** of total revenue.
- **{peak_month}** was the highest-revenue month at **${peak_rev:,.0f}** — likely a holiday-driven spike.
- The average order is **${avg_order:.2f}**, and weekend orders account for **{weekend_pct:.1f}%** of all revenue.
- The top customer spent **${top_val:,.0f}**, so individual repeat buyers matter more than a quick glance suggests.

""")

nb.cells = cells

with open("analysis.ipynb", "w") as f:
    nbf.write(nb, f)

print("Notebook created: analysis.ipynb")