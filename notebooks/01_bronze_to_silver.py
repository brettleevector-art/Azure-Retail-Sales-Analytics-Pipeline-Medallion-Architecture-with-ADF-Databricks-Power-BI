# Databricks notebook source
# MAGIC %run ./00_config

# COMMAND ----------

# Read Bronze datasets

df_transactions = spark.read.parquet(
    f"{bronze_path}/transaction/"
)

df_products = spark.read.parquet(
    f"{bronze_path}/product/"
)

df_stores = spark.read.parquet(
    f"{bronze_path}/store/"
)

df_customers = (
    spark.read
    .option("multiline", "true")
    .json(f"{bronze_path}/customer/")
)

# COMMAND ----------

# Inspect row counts and schemas

for name, df in [
    ("transactions", df_transactions),
    ("products", df_products),
    ("stores", df_stores),
    ("customers", df_customers)
]:
    print(f"\n{name}: {df.count()} rows")
    df.printSchema()

# COMMAND ----------

# MAGIC %md
# MAGIC Clean and standardize the datasets

# COMMAND ----------

from pyspark.sql.functions import (
    col,
    trim,
    initcap,
    lower,
    concat_ws,
    to_date,
    current_timestamp
)

# Transactions
df_transactions = (
    df_transactions
    .select(
        col("transaction_id").cast("int"),
        col("customer_id").cast("int"),
        col("product_id").cast("int"),
        col("store_id").cast("int"),
        col("quantity").cast("int"),
        to_date(col("transaction_date")).alias("transaction_date")
    )
    .dropna(subset=[
        "transaction_id",
        "customer_id",
        "product_id",
        "store_id"
    ])
    .filter(col("quantity") > 0)
    .dropDuplicates(["transaction_id"])
)


# Products
df_products = (
    df_products
    .select(
        col("product_id").cast("int"),
        trim(col("product_name")).alias("product_name"),
        initcap(trim(col("category"))).alias("category"),
        col("price").cast("double")
    )
    .dropDuplicates(["product_id"])
)


# Stores
df_stores = (
    df_stores
    .select(
        col("store_id").cast("int"),
        trim(col("store_name")).alias("store_name"),
        initcap(trim(col("location"))).alias("location")
    )
    .dropDuplicates(["store_id"])
)


# Customers
df_customers = (
    df_customers
    .select(
        col("customer_id").cast("int"),
        trim(col("first_name")).alias("first_name"),
        trim(col("last_name")).alias("last_name"),
        lower(trim(col("email"))).alias("email"),
        initcap(trim(col("city"))).alias("city"),
        to_date(col("registration_date")).alias("registration_date")
    )
    .withColumn(
        "customer_name",
        concat_ws(" ", "first_name", "last_name")
    )
    .dropna(subset=["customer_id"])
    .dropDuplicates(["customer_id"])
)

# COMMAND ----------

# MAGIC %md
# MAGIC Check customer referential integrity   (we expect to get 0 )

# COMMAND ----------

orphans = df_transactions.join(
    df_customers,
    "customer_id",
    "left_anti"
)

print(
    "Transactions with no matching customer:",
    orphans.count()
)

display(orphans)

# COMMAND ----------

# MAGIC %md
# MAGIC Join all four datasets

# COMMAND ----------

df_silver = (
    df_transactions
    .join(df_products, "product_id", "inner")
    .join(df_stores, "store_id", "inner")
    .join(df_customers, "customer_id", "left")
    .withColumn(
        "total_amount",
        col("quantity") * col("price")
    )
    .withColumn(
        "silver_load_ts",
        current_timestamp()
    )
    .select(
        "transaction_id",
        "transaction_date",
        "customer_id",
        "customer_name",
        "email",
        "city",
        "product_id",
        "product_name",
        "category",
        "price",
        "store_id",
        "store_name",
        "location",
        "quantity",
        "total_amount",
        "silver_load_ts"
    )
)

display(df_silver)

print("Silver row count:", df_silver.count())

# COMMAND ----------

# MAGIC %md
# MAGIC Write Silver as Delta

# COMMAND ----------

(
    df_silver.write
    .format("delta")
    .mode("overwrite")
    .option("overwriteSchema", "true")
    .save(f"{silver_path}/retail_transactions")
)

# COMMAND ----------

# MAGIC %md
# MAGIC Validate Silver

# COMMAND ----------

from pyspark.sql.functions import sum as _sum, countDistinct

display(
    df_silver.agg(
        _sum("quantity").alias("total_units_sold"),
        _sum("total_amount").alias("total_sales"),
        countDistinct("customer_id").alias("distinct_customers")
    )
)