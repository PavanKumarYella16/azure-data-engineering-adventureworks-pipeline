# Databricks notebook source
# ADW_Data_Silver_Layer - bronze inspection, silver cleaning pending
bronze_path = "abfss://bronze@adwproject.dfs.core.windows.net/Adventure_Data/"
files = dbutils.fs.ls(bronze_path)
print([(f.name, f.size) for f in files])
customers_file = next(f.path for f in files if "Customer" in f.name and f.name.lower().endswith(".csv"))
print("Customers file:", customers_file)
customers_df = spark.read.option("header", "true").option("inferSchema", "true").csv(customers_file)
customers_df.printSchema()
print("Row count:", customers_df.count())
display(customers_df.limit(10))
# TODO: clean Customers and write to silver container.
