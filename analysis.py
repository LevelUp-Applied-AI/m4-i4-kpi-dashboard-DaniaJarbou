"""Integration 4 — KPI Dashboard: Amman Digital Market Analytics

Extract data from PostgreSQL, compute KPIs, run statistical tests,
and create visualizations for the executive summary.

Usage:
    python analysis.py
"""
import os
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats
from sqlalchemy import create_engine


def connect_db():
    """Create a SQLAlchemy engine connected to the amman_market database.

    Returns:
        engine: SQLAlchemy engine instance

    Notes:
        Use DATABASE_URL environment variable if set, otherwise default to:
        postgresql://postgres:postgres@localhost:5432/amman_market
    """
    # Create and return a SQLAlchemy engine using DATABASE_URL or a default
    url = "postgresql+psycopg://postgres:postgres@127.0.0.1:5432/amman_market?sslmode=disable"
    engine = create_engine(url)
    return engine

def extract_data(engine):
    """Extract all required tables from the database into DataFrames.

    Args:
        engine: SQLAlchemy engine connected to amman_market

    Returns:
        dict: mapping of table names to DataFrames
              (e.g., {"customers": df, "products": df, "orders": df, "order_items": df})
    """
    #  Query each table and return a dictionary of DataFrames
    #Load data
    df_customers = pd.read_sql("SELECT * FROM customers", engine)
    df_products = pd.read_sql("SELECT * FROM products", engine)
    df_orders = pd.read_sql("SELECT * FROM orders", engine)
    df_order_items = pd.read_sql("SELECT * FROM order_items", engine)

    #filter cancelled order, Remove suspicious quantities (quantity > 100) and fill "null" cities as "unknown"
    df_orders = df_orders[df_orders['status'] != 'cancelled'].copy()
    df_order_items=df_order_items[df_order_items['quantity']<=100].copy()
    df_customers['city'] = df_customers['city'].fillna('Unknown')
    
    # Consolidate all  DataFrames into  dictionary
    data = {
        'customers': df_customers,
        'products': df_products,
        'orders': df_orders,
        'order_items': df_order_items
    }
    return data

   


def compute_kpis(data_dict):
    """Compute the 5 KPIs defined in kpi_framework.md.

    Args:
        data_dict: dict of DataFrames from extract_data()

    Returns:
        dict: mapping of KPI names to their computed values (or DataFrames
              for time-series / cohort KPIs)

    Notes:
        At least 2 KPIs should be time-based and 1 should be cohort-based.
    """
    #  Join tables as needed, then compute each KPI from your framework

    df_orders = data_dict['orders']
    df_items = data_dict['order_items']
    df_products = data_dict['products']

    #join item with product to get unit_price then join with order to get date and customer ingo
    merged_df = pd.merge(df_items,df_products,on="product_id")
    merged_df['line_total'] = merged_df['quantity'] * merged_df['unit_price']

    full_data = pd.merge(merged_df,df_orders,on="order_id")

    #Ensure date is in datetime format
    full_data['order_date'] = pd.to_datetime(full_data['order_date'])
    #KPI 1:Total Sales per month
    monthly_sales = full_data.groupby(full_data['order_date'].dt.to_period('M'))['line_total'].sum().reset_index()
    monthly_sales.columns = ['Month' , 'Total_Sales'] 


    #KPI 2: Total sales per week
    weekly_sales = full_data.groupby(full_data['order_date'].dt.to_period('W'))['line_total'].sum().reset_index()
    weekly_sales.columns = ['Week' , 'Total_Sales'] 

    #KPI 3 : AVG Order Value by Customer Acquisition Month
    #idintify the first order date
    full_data['cohort_month'] = full_data.groupby('customer_id')['order_date'].transform('min').dt.to_period('M')
    
    order_totals = full_data.groupby(['order_id', 'cohort_month'])['line_total'].sum().reset_index()
    cohort_kpi = order_totals.groupby('cohort_month')['line_total'].mean().reset_index()
    cohort_kpi.columns = ['Cohort_Group', 'Average_Order_Value']

    #KPI 4 : Total Revenue by Categoty
    revenue_by_cat = full_data.groupby('category')['line_total'].sum().reset_index()
    revenue_by_cat.columns = ['Category', 'Total_Revenue']
    #KPI 5 : Top 10 Products
    top_products= full_data.groupby("product_name")['quantity'].sum().nlargest(10).reset_index()
    top_products.columns = ['Product_Name', 'Total_Quantity_Sold']
  
    #  Return results as a dictionary for use in visualizations
    
    kpis = {
        "monthly_sales" : monthly_sales,
        "weekly_sales": weekly_sales,
        "cohort_order_value": cohort_kpi,
        "revenue_by_category": revenue_by_cat,
        "top_10_products" : top_products
    }
    return kpis


def run_statistical_tests(data_dict):
    """Run hypothesis tests to validate patterns in the data.

    Args:
        data_dict: dict of DataFrames from extract_data()

    Returns:
        dict: mapping of test names to results (test statistic, p-value,
              interpretation)

    Notes:
        Run at least one test. Consider:
        - Does average order value differ across product categories?
        - Is there a significant trend in monthly revenue?
        - Do customer cities differ in purchasing behavior?
    """
    # TODO: Select and run appropriate statistical tests
    # TODO: Interpret results (reject or fail to reject the null hypothesis)
    pass


def create_visualizations(kpi_results, stat_results):
    """Create publication-quality charts for all 5 KPIs.

    Args:
        kpi_results: dict from compute_kpis()
        stat_results: dict from run_statistical_tests()

    Returns:
        None

    Side effects:
        Saves at least 5 PNG files to the output/ directory.
        Each chart should have a descriptive title stating the finding,
        proper axis labels, and annotations where appropriate.
    """
    # TODO: Create one visualization per KPI, saved to output/
    # TODO: Use appropriate chart types (bar, line, scatter, heatmap, etc.)
    # TODO: Ensure titles state the insight, not just the data
    pass


def main():
    """Orchestrate the full analysis pipeline."""
    os.makedirs("output", exist_ok=True)

    #  Connect to the database
    db=connect_db()
    # TODO: Extract data
    data = extract_data(db)
    print(f"Loaded {len(data['orders'])} valid orders.")
    #  Compute KPIs
    kpi_results = compute_kpis(data)
    for name,df in kpi_results.items():
        print(f"--{name}")
        print(df.head(), "\n")

    
    # TODO: Run statistical tests
    # TODO: Create visualizations
    # TODO: Print a summary of KPI values and test results


if __name__ == "__main__":
    main()
