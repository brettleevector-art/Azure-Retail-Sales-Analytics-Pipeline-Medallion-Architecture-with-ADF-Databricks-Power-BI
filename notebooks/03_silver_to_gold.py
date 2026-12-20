# Databricks notebook source
# MAGIC %run ./00_config

# COMMAND ----------

print("Silver path:", silver_path)
print("Gold path:", gold_path)

# COMMAND ----------

# MAGIC %md
# MAGIC Read Silver

# COMMAND ----------

from pyspark.sql.functions import (
    sum as _sum,
    count,
    avg,
    round as _round,
    countDistinct
)

df_silver = (
    spark.read
    .format("delta")
    .load(f"{silver_path}/retail_transactions")
)

display(df_silver)

# COMMAND ----------

# MAGIC %md
# MAGIC Create the main Gold table: sales_summary

# COMMAND ----------

# MAGIC %md
# MAGIC
# MAGIC
# MAGIC GRAIN = 
# MAGIC
# MAGIC
# MAGIC Transaction date × product × store

# COMMAND ----------

df_gold_sales = (
    df_silver
    .groupBy(
        "transaction_date",
        "product_id",
        "product_name",
        "category",
        "store_id",
        "store_name",
        "location"
    )
    .agg(
        _sum("quantity").alias("total_quantity_sold"),
        _round(_sum("total_amount"), 2).alias("total_sales_amount"),
        count("transaction_id").alias("number_of_transactions"),
        _round(avg("total_amount"), 2).alias("average_transaction_value")
    )
)

display(df_gold_sales)

# COMMAND ----------

# MAGIC %md
# MAGIC Validate the main Gold aggregation

# COMMAND ----------

display(
    df_gold_sales.agg(
        _sum("total_quantity_sold").alias("total_units_sold"),
        _sum("total_sales_amount").alias("total_sales"),
        _sum("number_of_transactions").alias("total_transactions")
    )
)

# COMMAND ----------

# MAGIC %md
# MAGIC Write the Gold Delta data to ADLS

# COMMAND ----------

(
    df_gold_sales.write
    .format("delta")
    .mode("overwrite")
    .option("overwriteSchema", "true")
    .save(f"{gold_path}/sales_summary")
)

# COMMAND ----------

# MAGIC %md
# MAGIC Register the main Gold table in Unity Catalog

# COMMAND ----------

spark.sql(f"""
    CREATE TABLE IF NOT EXISTS dbw_retail_project.gold.sales_summary
    USING DELTA
    LOCATION '{gold_path}/sales_summary'
""")

# COMMAND ----------

# MAGIC %md
# MAGIC Verify registration

# COMMAND ----------

spark.sql("""
    SHOW TABLES IN dbw_retail_project.gold
""").show(truncate=False)

# COMMAND ----------

# MAGIC %md
# MAGIC Create the optional Gold table: store_performance
# MAGIC This table allows us to compare store performance.

# COMMAND ----------

# MAGIC %md
# MAGIC Create the aggregation

# COMMAND ----------

df_gold_store = (
    df_silver
    .groupBy(
        "store_id",
        "store_name",
        "location"
    )
    .agg(
        _round(_sum("total_amount"), 2).alias("total_sales"),
        _sum("quantity").alias("units_sold"),
        countDistinct("customer_id").alias("unique_customers")
    )
)

# COMMAND ----------

display(df_gold_store.orderBy("store_name"))

display(
    df_gold_store.agg(
        _sum("total_sales").alias("total_store_sales"),
        _sum("units_sold").alias("total_units_sold")
    )
)

# COMMAND ----------

# MAGIC %md
# MAGIC Save the Delta data

# COMMAND ----------

(
    df_gold_store.write
    .format("delta")
    .mode("overwrite")
    .save(f"{gold_path}/store_performance")
)

# COMMAND ----------

# MAGIC %md
# MAGIC Register the table

# COMMAND ----------

spark.sql(f"""
    CREATE TABLE IF NOT EXISTS dbw_retail_project.gold.store_performance
    USING DELTA
    LOCATION '{gold_path}/store_performance'
""")

# COMMAND ----------

# MAGIC %md
# MAGIC Create the optional Gold table: category_performance
# MAGIC This table aggregates sales by product category.

# COMMAND ----------

# MAGIC %md
# MAGIC Create the aggregation

# COMMAND ----------

df_gold_category = (
    df_silver
    .groupBy("category")
    .agg(
        _round(_sum("total_amount"), 2).alias("total_sales"),
        _sum("quantity").alias("units_sold")
    )
)

display(df_gold_category.orderBy("category"))

# COMMAND ----------

# MAGIC %md
# MAGIC Validate the totals

# COMMAND ----------

display(
    df_gold_category.agg(
        _sum("total_sales").alias("total_category_sales"),
        _sum("units_sold").alias("total_category_units")
    )
)

# COMMAND ----------

# MAGIC %md
# MAGIC Save the Delta data

# COMMAND ----------

(
    df_gold_category.write
    .format("delta")
    .mode("overwrite")
    .save(f"{gold_path}/category_performance")
)

# COMMAND ----------

# MAGIC %md
# MAGIC Register the table

# COMMAND ----------

spark.sql(f"""
    CREATE TABLE IF NOT EXISTS dbw_retail_project.gold.category_performance
    USING DELTA
    LOCATION '{gold_path}/category_performance'
""")

# COMMAND ----------

# MAGIC %md
# MAGIC Create the optional Gold table: customer_spend
# MAGIC This table calculates spending and order counts for each customer

# COMMAND ----------

# MAGIC %md
# MAGIC Create the aggregation

# COMMAND ----------

df_gold_customer = (
    df_silver
    .groupBy(
        "customer_id",
        "customer_name",
        "city"
    )
    .agg(
        _round(_sum("total_amount"), 2).alias("lifetime_spend"),
        count("transaction_id").alias("orders")
    )
)

display(
    df_gold_customer.orderBy(
        "lifetime_spend",
        ascending=False
    )
)

# COMMAND ----------

# MAGIC %md
# MAGIC Validate customer totals

# COMMAND ----------

display(
    df_gold_customer.agg(
        _sum("lifetime_spend").alias("total_customer_spend"),
        _sum("orders").alias("total_customer_orders")
    )
)

# COMMAND ----------

# MAGIC %md
# MAGIC Save the Delta data

# COMMAND ----------

(
    df_gold_customer.write
    .format("delta")
    .mode("overwrite")
    .save(f"{gold_path}/customer_spend")
)

# COMMAND ----------

# MAGIC %md
# MAGIC Register the table
# MAGIC

# COMMAND ----------

spark.sql(f"""
    CREATE TABLE IF NOT EXISTS dbw_retail_project.gold.customer_spend
    USING DELTA
    LOCATION '{gold_path}/customer_spend'
""")

# COMMAND ----------

# MAGIC %md
# MAGIC Final Gold validation

# COMMAND ----------

# MAGIC %md
# MAGIC Check Unity Catalog

# COMMAND ----------

spark.sql("""
    SHOW TABLES IN dbw_retail_project.gold
""").show(truncate=False)

# COMMAND ----------

# MAGIC %md
# MAGIC Check that all registered tables are readable

# COMMAND ----------

gold_tables = [
    "sales_summary",
    "store_performance",
    "category_performance",
    "customer_spend"
]

for table_name in gold_tables:
    full_table_name = f"dbw_retail_project.gold.{table_name}"
    df = spark.table(full_table_name)

    print(
        f"{table_name}: {df.count()} rows"
    )