# Databricks notebook source
# Azure Storage configuration

storage_account = "retailstrgbrett"
container = "retailcontainbrett"

# ADLS Gen2 base path
base_path = (
    f"abfss://{container}@"
    f"{storage_account}.dfs.core.windows.net"
)

# Medallion layer paths
bronze_path = f"{base_path}/bronze"
silver_path = f"{base_path}/silver"
gold_path = f"{base_path}/gold"

# Test storage access
display(dbutils.fs.ls(bronze_path))