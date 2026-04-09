# KPI Framework — Amman Digital Market

Define 5 KPIs for the Amman Digital Market. At least 2 must be time-based and 1 must be cohort-based.

---
## KPI 1 (Time-based)

- Name: Monthly Total Sales
- Definition: The total revenue generated from all completed orders on a monthly basis.
- Formula: Sum of (Quantity * Unit Price) grouped by Month.
- Data Source: order_items (quantity), products (unit_price), orders (order_date).
- Baseline Value: $2,939.00 (January 2024).
- Interpretation: This KPI tracks the long-term growth and seasonal trends of the digital market.

### Statistical Validation (City Spending Comparison)
- Hypothesis:
    - H0: No significant difference in spending between Amman and Irbid.
    - H1: There is a significant difference in spending.
- Test: Independent Samples T-test.
- Results: T-Statistic = -0.0791, P-Value = 0.9370.
- Effect Size (Cohen's d): -0.0077 (Negligible).
- Interpretation: Fail to reject H0. There is no statistically significant difference in customer spending behavior between Amman and Irbid.

---

## KPI 2 (Time-based)

- Name: Weekly Sales Performance
- Definition: Total revenue generated per week to monitor short-term fluctuations.
- Formula: Sum of (Quantity * Unit Price) grouped by Week.
- Data Source: order_items (quantity), products (unit_price), orders (order_date).
- Baseline Value: $905.00 (Week 2 of 2024).
- Interpretation: Essential for identifying weekly spikes and measuring the impact of marketing activities.

---

## KPI 3 (Cohort-based)
- Name: Average Order Value (AOV) by Acquisition Cohort
- Definition: Average amount spent per order grouped by the month of first purchase.
- Formula: (Total Revenue for Cohort) / (Total Orders in Cohort)
- Data Source: orders, order_items, products.
- Baseline Value: $117.70 (February 2024 Cohort).
- Interpretation: Indicates quality of customer acquisition; higher AOV means more valuable customers.

---

## KPI 4

- Name: Revenue by Product Category
- Definition: Total income generated categorized by the type of product.
- Formula: Sum of (Line Total) grouped by category.
- Data Source: products (category), order_items.
- Baseline Value: $11,274.00 (Books Category).
- Interpretation: Identifies profitable categories to prioritize stock.

### Statistical Validation (City-Category Association)
- Hypothesis:
    - H0: Product category preferences are independent of the city.
    - H1: Product category preferences depend on the city.
- Test: Chi-Square Test of Independence.
- Results: Chi2 Statistic = 20.6990, P-Value = 0.8971.
- Effect Size (Cramer's V): 0.0619 (Very Weak).
- Interpretation: Fail to reject H0. No significant association between customer location and categories purchased.

---

## KPI 5

- Name: Top 10 Best-Selling Products by Quantity
- Definition: Ranking of products based on the total units sold.
- Formula: Sum of (Quantity) grouped by product_name.
- Data Source: order_items, products.
- Baseline Value: 54 units (Arabic Coffee Blend 500g).
- Interpretation: Highlights high-demand items for inventory management.

- **Name:** Top 10 Best-Selling Products by Quantity
- **Definition:** Ranking of products based on the total number of units sold.
- **Formula:** $\sum (\text{Quantity})$ grouped by `product_name` (Top 10).
- **Data Source (tables/columns):** `order_items` (quantity), `products` (product_name).
- **Baseline Value:** **54 units (Arabic Coffee Blend 500g)**.
- **Interpretation:** Highlights high-demand items, essential for inventory management and understanding customer preferences.