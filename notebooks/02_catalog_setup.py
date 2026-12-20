# Databricks notebook source
# MAGIC %sql
# MAGIC SHOW CATALOGS;

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT current_catalog();

# COMMAND ----------

# MAGIC %sql
# MAGIC USE CATALOG dbw_retail_project;
# MAGIC
# MAGIC SELECT current_catalog();

# COMMAND ----------

# MAGIC %sql
# MAGIC SHOW SCHEMAS;

# COMMAND ----------

# MAGIC %sql
# MAGIC CREATE SCHEMA IF NOT EXISTS bronze;
# MAGIC CREATE SCHEMA IF NOT EXISTS silver;
# MAGIC CREATE SCHEMA IF NOT EXISTS gold;

# COMMAND ----------

# MAGIC %sql
# MAGIC SHOW SCHEMAS;

# COMMAND ----------

# MAGIC %md
# MAGIC register the existing Silver Delta table.

# COMMAND ----------

# MAGIC %sql
# MAGIC CREATE TABLE IF NOT EXISTS dbw_retail_project.silver.retail_transactions
# MAGIC USING DELTA
# MAGIC LOCATION 'abfss://retailcontainbrett@retailstrgbrett.dfs.core.windows.net/silver/retail_transactions';

# COMMAND ----------

# MAGIC %sql
# MAGIC SHOW TABLES IN dbw_retail_project.silver;

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT *
# MAGIC FROM dbw_retail_project.silver.retail_transactions
# MAGIC LIMIT 10;