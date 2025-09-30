# Databricks notebook source
#DATABRICKS URL NOTEBOOK
#https://community.cloud.databricks.com/editor/notebooks/337838576154154?o=2454059408440767


# COMMAND ----------

dbutils.fs.rm("dbfs:/user/hive/warehouse/stg.db/kpis", recurse=True)

# COMMAND ----------

dbutils.fs.rm("dbfs:/user/hive/warehouse/dw.db/kpis", recurse=True)

# COMMAND ----------

# MAGIC %md
# MAGIC Create Schema

# COMMAND ----------

# MAGIC %sql
# MAGIC CREATE SCHEMA ods

# COMMAND ----------

# MAGIC %sql
# MAGIC CREATE SCHEMA stg

# COMMAND ----------

# MAGIC %sql
# MAGIC CREATE SCHEMA dw

# COMMAND ----------

# MAGIC %sql
# MAGIC CREATE SCHEMA vw

# COMMAND ----------

# MAGIC %md
# MAGIC ODS

# COMMAND ----------


odsDF = spark.sql(f''' 
    SELECT * FROM wdi
''')
odsDF.write.format('delta').mode('overwrite').saveAsTable('ods.wdi')

# COMMAND ----------


odsDF = spark.sql(f''' 
    SELECT * FROM agriculture
''')
odsDF.write.format('delta').mode('overwrite').saveAsTable('ods.agriculture')

# COMMAND ----------


odsDF = spark.sql(f''' 
    SELECT * FROM environment
''')
odsDF.write.format('delta').mode('overwrite').saveAsTable('ods.environment')