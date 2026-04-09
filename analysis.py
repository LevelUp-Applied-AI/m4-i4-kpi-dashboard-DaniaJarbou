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
from scipy.stats import chi2_contingency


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
    #  Select and run appropriate statistical tests
   
    df_customers = data_dict['customers']
    df_orders = data_dict['orders']
    df_items = data_dict['order_items']
    df_products = data_dict['products']

    #connect customer city with order amounts
    df_order_details = pd.merge(df_items, df_products, on='product_id')
    df_order_details['line_total'] = df_order_details['quantity'] * df_order_details['unit_price']
    df_customer_orders = pd.merge(df_orders, df_customers, on='customer_id')
    df_data = pd.merge(df_order_details,  df_customer_orders, on='order_id')


     #Is the revenue difference between Amman and Irbid statistically significant?
    # H0: the revenue does not different between Amman & Irbid
    # H1: the revenue   different between Amman & Irbid
    
    irbid_spend =df_data[df_data["city"]=='Irbid']['line_total']
    amman_spend = df_data[df_data["city"] =='Amman']['line_total']

    #T*Test
    t_stat, p_val = stats.ttest_ind(amman_spend, irbid_spend, nan_policy='omit')

    #the results dictionary
    interpretation = "Significant" if p_val < 0.05 else "Not Significant"

    #Cohen's 
    diff = amman_spend.mean() - irbid_spend.mean()
    pooled_std = np.sqrt((amman_spend.std()**2 + irbid_spend.std()**2) / 2)
    cohens_d = diff / pooled_std
    
    #Is there an association between product category and customer city
    #H0:city and category are independent 
    #H1:there is a relarionship between city and category


    # items from each category were sold in each city
    df_city_cat= pd.crosstab(df_data['city'], df_data['category'])

    # Check if product category preferences depend on the customer's city.
    chi2, p_chi2, dof, expected = chi2_contingency(df_city_cat)

    #  interpret the result We use 0.05 as the standard threshold for significance
    chi_result = "Significant Association" if p_chi2 < 0.05 else "No Significant Association"

    #Cramer's V
    n= df_city_cat.sum().sum()
    min_dim= min(df_city_cat.shape)-1
    cramers_v = np.sqrt(chi2 / (n * min_dim))
    results = {
        "City Spending Test": {
            "t_statistic": t_stat,
            "p_value": p_val,
            "interpretation": interpretation,
            "effect_size_cohens_d": cohens_d
        }, 
        "City-Category Association": {
            "chi2_stat": chi2,
            "p_value": p_chi2,
            "interpretation": chi_result,
            "effect_size_cramers_v": cramers_v
        }
    }
    return results



    #  Interpret results (reject or fail to reject the null hypothesis)
    #NOTE: Detailed statistical interpretation and hypothesis results are documented in kpi_framework.md
    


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
    #  Create one visualization per KPI, saved to output/
    #  Use appropriate chart types (bar, line, scatter, heatmap, etc.)
    #  Ensure titles state the insight, not just the data
    sns.set_palette('colorblind')
    fig = plt.figure(figsize=(16,22), constrained_layout=True)
    gs = fig.add_gridspec(4, 2)
    
    #panel 1: Monthly Trends
    ax_line= fig.add_subplot(gs[0,:])

    monthly_sales = kpi_results['monthly_sales']
    ax_line.plot(monthly_sales['Month'].astype(str), monthly_sales['Total_Sales'], marker='o', linewidth=2) 
    ax_line.set_title('Monthly Sales Trend Shows a Peak in January', fontsize=14, fontweight='bold')
    ax_line.set_xlabel('Month')
    ax_line.set_ylabel('Total Sales ')

    #panel 2 : Revenue by Category 
    ax_bar = fig.add_subplot(gs[1, 0])
    rev_cat = kpi_results['revenue_by_category']
    sns.barplot(data=rev_cat, x='Category', y='Total_Revenue', ax=ax_bar, palette='viridis')
    ax_bar.set_title(' Books is the Most Profitable Category', fontsize=12, fontweight='bold')
    ax_bar.tick_params(axis='x', rotation=45)
    

    ## Panel 3: Spending Distribution by City
    ax_box = fig.add_subplot(gs[1, 1])
    sns.boxplot(data=stat_results['raw_data_for_plot'], x='city', y='line_total', ax=ax_box)    
    ax_box.set_title('Spending Levels are Stable Across Cities', fontsize=12, fontweight='bold')
    
    # Panel 4: Weekly Sales Performance
    ax_weekly = fig.add_subplot(gs[2, :])
    weekly_sales = kpi_results['weekly_sales']
    ax_weekly.plot(weekly_sales['Week'].astype(str), weekly_sales['Total_Sales'], color='#feb24c', marker='s')
    ax_weekly.set_title(' Weekly Sales Fluctuations', fontsize=12, fontweight='bold')
    ax_weekly.tick_params(axis='x', rotation=45 , labelsize=8)
    ax_weekly.xaxis.set_major_locator(plt.MaxNLocator(30))
   


    ## Panel 5: Top 10  Products
    ax_top = fig.add_subplot(gs[3, :])
    top_prod = kpi_results['top_10_products']
    sns.barplot(data=top_prod, x='Total_Quantity_Sold', y='Product_Name', ax=ax_top, palette='viridis')
    ax_top.set_title(' Top 10 Products by Demand', fontsize=12, fontweight='bold')

    #save output
    plt.savefig('output/kpi_dashboard.png', bbox_inches='tight', dpi=300)
    print("\n--- Success: Dashboard saved to output/kpi_dashboard.png ---")
    plt.close()


   
    


def main():
    """Orchestrate the full analysis pipeline."""
    os.makedirs("output", exist_ok=True)

    #  Connect to the database
    db=connect_db()

    # Extract data
    data = extract_data(db)
    print(f"Loaded {len(data['orders'])} valid orders.")
    #  Compute KPIs
    kpi_results = compute_kpis(data)
    for name,df in kpi_results.items():
        print(f"--{name}")
        print(df.head(), "\n")

     # : Run statistical tests
    test_results = run_statistical_tests(data)
    print("--- Statistical Validation Results ---")

    spending = test_results["City Spending Test"]
    print(f"\n[Test 1: City Spending (Amman vs Irbid)]")
    print(f"- T-Statistic: {spending['t_statistic']:.4f}")
    print(f"- P-Value: {spending['p_value']:.4f}")
    print(f"- Interpretation: {spending['interpretation']}")
    print(f"- Effect Size (Cohen's d): {spending['effect_size_cohens_d']:.4f}")


    association = test_results["City-Category Association"]
    print(f"\n[Test 2: City-Category Association]")
    print(f"- Chi2 Statistic: {association['chi2_stat']:.4f}")
    print(f"- P-Value: {association['p_value']:.4f}")
    print(f"- Interpretation: {association['interpretation']}")
    print(f"- Effect Size (Cramer's V): {association['effect_size_cramers_v']:.4f}")
    
    
    #  Create visualizations
    #merge all tables to provide the raw data needed for the Boxplot
    df_items = data['order_items']
    df_products = data['products']
    df_orders = data['orders']
    df_customers = data['customers']
    
    df_full = pd.merge(df_items, df_products, on='product_id')
    df_full['line_total'] = df_full['quantity'] * df_full['unit_price']
    df_full = pd.merge(df_full, df_orders, on='order_id')
    df_full = pd.merge(df_full, df_customers, on='customer_id')

    #Assigning merged data to the results dictionary
    test_results['raw_data_for_plot'] = df_full

    create_visualizations(kpi_results,test_results)

    print("\n--- Analysis Pipeline Completed Successfully! ---")

    #  Print a summary of KPI values and test results
   
    print("\n--- EXECUTIVE SUMMARY ---")
    top_cat = kpi_results['revenue_by_category'].iloc[0]
    print(f"Main Insight: {top_cat['Category']} is our lead category with ${top_cat['Total_Revenue']:,.2f} in revenue.")
    print(f"Stat Insight: The spending behavior between Amman and Irbid is {test_results['City Spending Test']['interpretation']}.")
    print("-------------------------\n")

if __name__ == "__main__":
    main()
