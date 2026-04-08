# KPI Framework — Amman Digital Market

Define 5 KPIs for the Amman Digital Market. At least 2 must be time-based and 1 must be cohort-based.

---

## KPI 1 (Time-based)

- **Name:** Monthly Total Sales
- **Definition:** The total revenue generated from all completed orders on a monthly basis.
- **Formula:** $\sum (\text{Quantity} \times \text{Unit Price})$ grouped by Month.
- **Data Source (tables/columns):** `order_items` (quantity), `products` (unit_price), `orders` (order_date).
- **Baseline Value:** **$2,939.00 (January 2024)**.
- **Interpretation:** his KPI tracks the long-term growth and seasonal trends of the digital market.

---

## KPI 2 (Time-based)

- **Name:** Weekly Sales Performance
- **Definition:** Total revenue generated per week to monitor short-term fluctuations and operational health.
- **Formula:** $\sum (\text{Quantity} \times \text{Unit Price})$ grouped by Week.
- **Data Source (tables/columns):** `order_items` (quantity), `products` (unit_price), `orders` (order_date).
- **Baseline Value:** **$905.00 (Week 2 of 2024)**.
- **Interpretation:** Essential for identifying weekly spikes and measuring the immediate impact of marketing activities.

---

## KPI 3 (Cohort-based)
- **Name:** Average Order Value (AOV) by Acquisition Cohort
- **Definition:** The average amount spent per order by customers, grouped by the month they made their first purchase.
- **Formula:** $\frac{\sum \text{Revenue for Cohort}}{\text{Total Orders in Cohort}}$
- **Data Source (tables/columns):** `orders` (customer_id, order_id), `order_items` (quantity), `products` (unit_price).
- **Baseline Value:** **$117.70 (February 2024 Cohort)**.
- **Interpretation:** Indicates the quality of customer acquisition; higher AOV in a specific cohort means those customers are more valuable over time.

---

## KPI 4

- **Name:** Revenue by Product Category
- **Definition:** Total income generated categorized by the type of product.
- **Formula:** $\sum (\text{Line Total})$ grouped by `category`.
- **Data Source (tables/columns):** `products` (category), `order_items` (quantity, unit_price).
- **Baseline Value:** **$11,274.00 (Books Category)**.
- **Interpretation:** Identifies the most profitable categories, helping stakeholders prioritize stock and promotions.

---

## KPI 5

- **Name:** Top 10 Best-Selling Products by Quantity
- **Definition:** Ranking of products based on the total number of units sold.
- **Formula:** $\sum (\text{Quantity})$ grouped by `product_name` (Top 10).
- **Data Source (tables/columns):** `order_items` (quantity), `products` (product_name).
- **Baseline Value:** **54 units (Arabic Coffee Blend 500g)**.
- **Interpretation:** Highlights high-demand items, essential for inventory management and understanding customer preferences.