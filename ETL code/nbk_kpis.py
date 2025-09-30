# Databricks notebook source
#DATABRICKS URL NOTEBOOK
#https://community.cloud.databricks.com/editor/notebooks/337838576154170?o=2454059408440767

# COMMAND ----------

# MAGIC %md
# MAGIC STAGING

# COMMAND ----------

# MAGIC %sql
# MAGIC CREATE TABLE stg.kpis AS
# MAGIC WITH kpis AS (
# MAGIC SELECT
# MAGIC A.CountryName,
# MAGIC A.year,
# MAGIC MAX(CASE WHEN B.IndicatorName = 'Food production index (2014-2016 = 100)' THEN B.Value END) AS food_production_index,
# MAGIC MAX(CASE WHEN B.IndicatorName = 'Agricultural land (sq. km)' THEN B.Value END) AS agricultural_land,
# MAGIC MAX(CASE WHEN B.IndicatorName = 'Cereal yield (kg per hectare)' THEN B.Value END) AS cereal_yield,
# MAGIC MAX(CASE WHEN B.IndicatorName = 'Cereal production (metric tons)' THEN B.Value END) AS cereal_prod,
# MAGIC MAX(CASE WHEN A.IndicatorName = 'Population, total' THEN A.Value END) AS population_total,
# MAGIC MAX(CASE WHEN B.IndicatorName = 'Fertilizer consumption (kilograms per hectare of arable land)' THEN B.Value END) AS fertilizer_consumption,
# MAGIC MAX(CASE WHEN B.IndicatorName = 'Employment in agriculture (% of total employment) (modeled ILO estimate)' THEN B.Value END) AS employment_agriculture,
# MAGIC MAX(CASE WHEN B.IndicatorName = 'Agricultural land (% of land area)' THEN B.Value END) AS agricultural_area,
# MAGIC MAX(CASE WHEN C.IndicatorName = 'Forest area (% of land area)' THEN C.Value END) AS forest_area,
# MAGIC MAX(CASE WHEN C.IndicatorName = 'Carbon dioxide (CO2) emissions (total) excluding LULUCF (Mt CO2e)' THEN C.Value END) AS co2_capita_total,
# MAGIC (MAX(CASE WHEN C.IndicatorName = 'Carbon dioxide (CO2) emissions (total) excluding LULUCF (Mt CO2e)' THEN C.Value END) * 100000.0) AS co2_c,
# MAGIC MAX(CASE WHEN C.IndicatorName = 'Renewable internal freshwater resources per capita (cubic meters)' THEN C.Value END) AS freshwater_per_capita,
# MAGIC MAX(CASE WHEN A.IndicatorName = 'GDP (current US$)' THEN A.Value END) AS gdp,
# MAGIC MAX(CASE WHEN A.IndicatorName = 'Agriculture, forestry, and fishing, value added (% of GDP)' THEN A.Value END) AS agriculture_gdp,
# MAGIC MAX(CASE WHEN A.IndicatorName = 'Industry (including construction), value added (% of GDP)' THEN A.Value END) AS industry_gdp,
# MAGIC MAX(CASE WHEN A.IndicatorName = 'Services, value added (% of GDP)' THEN A.Value END) AS services_gdp
# MAGIC FROM ods.wdi A
# MAGIC LEFT JOIN ods.agriculture B ON B.Year = A.Year
# MAGIC LEFT JOIN ods.environment C ON C.Year = A.Year
# MAGIC GROUP BY A.year, A.CountryName
# MAGIC )
# MAGIC SELECT CountryName, year, 
# MAGIC CAST(REPLACE(agriculture_gdp, ',', '.') AS STRING) / 100 AS agriculture_gdp,
# MAGIC CAST(REPLACE(industry_gdp, ',', '.') AS STRING) / 100 AS industry_gdp,
# MAGIC CAST(REPLACE(services_gdp, ',', '.') AS STRING) / 100 AS services_gdp,
# MAGIC gdp,
# MAGIC population_total,
# MAGIC cereal_yield,
# MAGIC cereal_prod,
# MAGIC (NULLIF(cereal_prod, 0) * 1000)  / NULLIF(population_total, 0) AS prod_per_capita,
# MAGIC (NULLIF(cereal_prod, 0) * 1000) / NULLIF(agricultural_land, 0) AS production_agricola,
# MAGIC NULLIF(cereal_yield, 0) / NULLIF(fertilizer_consumption, 0) AS fertilizer_efficiency,
# MAGIC food_production_index,
# MAGIC fertilizer_consumption,
# MAGIC NULLIF(employment_agriculture, 0) / 100 AS employment_agriculture,
# MAGIC NULLIF(population_total, 0) / (NULLIF(agricultural_land, 0) * 100) AS population_pressure,
# MAGIC NULLIF(forest_area, 0) / 100 AS forest_area,
# MAGIC co2_capita_total,
# MAGIC NULLIF(agricultural_area, 0) / 100 AS agricultural_area,
# MAGIC (NULLIF(co2_c, 0) / NULLIF(population_total, 0)) * 1000 AS co2_per_capita,
# MAGIC (NULLIF(freshwater_per_capita, 0) / NULLIF(population_total, 0)) * 10000 AS freshwater_per_capita,
# MAGIC LAG(cereal_prod) OVER (ORDER BY year) AS cereal_prev,
# MAGIC (((cereal_prod - LAG(cereal_prod) OVER (ORDER BY year)) / NULLIF(LAG(cereal_prod) OVER (ORDER BY year), 0)) * 100) / 100  AS cereal_g_rate,
# MAGIC NULLIF(agricultural_area, 0) - NULLIF(forest_area, 0) AS land_area
# MAGIC FROM kpis 
# MAGIC WHERE year IS NOT NULL
# MAGIC ;

# COMMAND ----------

# MAGIC %md
# MAGIC DW

# COMMAND ----------

# MAGIC %sql
# MAGIC CREATE TABLE dw.kpis (
# MAGIC   CountryName STRING,
# MAGIC   year INT,
# MAGIC   agriculture_gdp DOUBLE,
# MAGIC   industry_gdp DOUBLE,
# MAGIC   services_gdp DOUBLE,
# MAGIC   gdp BIGINT,
# MAGIC   population_total BIGINT,
# MAGIC   cereal_yield FLOAT,
# MAGIC   cereal_prod FLOAT,
# MAGIC   prod_per_capita FLOAT,
# MAGIC   production_agricola DOUBLE,
# MAGIC   fertilizer_efficiency DOUBLE,
# MAGIC   food_production_index FLOAT,
# MAGIC   fertilizer_consumption DOUBLE, 
# MAGIC   employment_agriculture DOUBLE,
# MAGIC   population_pressure DOUBLE,
# MAGIC   forest_area DOUBLE,
# MAGIC   co2_capita_total DOUBLE,
# MAGIC   co2_per_capita DOUBLE,
# MAGIC   agricultural_area DOUBLE,
# MAGIC   freshwater_per_capita DOUBLE,
# MAGIC   cereal_prev BIGINT,
# MAGIC   cereal_g_rate DOUBLE,
# MAGIC   land_area DOUBLE
# MAGIC )

# COMMAND ----------

# MAGIC %sql
# MAGIC MERGE INTO dw.kpis AS target
# MAGIC USING stg.kpis AS source
# MAGIC ON target.CountryName = source.CountryName
# MAGIC WHEN MATCHED THEN
# MAGIC UPDATE SET
# MAGIC   target.CountryName = source.CountryName,
# MAGIC   target.year = source.year,
# MAGIC   target.agriculture_gdp = source.agriculture_gdp,
# MAGIC   target.industry_gdp = source.industry_gdp,
# MAGIC   target.services_gdp = source.services_gdp,
# MAGIC   target.gdp = source.gdp,
# MAGIC   target.population_total = source.population_total, 
# MAGIC   target.cereal_yield = source.cereal_yield,
# MAGIC   target.cereal_prod = source.cereal_prod,
# MAGIC   target.prod_per_capita = source.prod_per_capita,
# MAGIC   target.production_agricola = source.production_agricola,
# MAGIC   target.fertilizer_efficiency = source.fertilizer_efficiency,
# MAGIC   target.food_production_index = source.food_production_index,
# MAGIC   target.fertilizer_consumption = source.fertilizer_consumption,
# MAGIC   target.employment_agriculture = source.employment_agriculture,
# MAGIC   target.population_pressure = source.population_pressure,
# MAGIC   target.forest_area = source.forest_area,
# MAGIC   target.co2_capita_total = source.co2_capita_total,--
# MAGIC   target.co2_per_capita = source.co2_per_capita,
# MAGIC   target.agricultural_area = source.agricultural_area,
# MAGIC   target.freshwater_per_capita = source.freshwater_per_capita,
# MAGIC   target.cereal_prev = source.cereal_prev,
# MAGIC   target.cereal_g_rate = source.cereal_g_rate,
# MAGIC   target.land_area = source.land_area
# MAGIC WHEN NOT MATCHED
# MAGIC THEN INSERT (
# MAGIC      CountryName ,
# MAGIC      year,
# MAGIC      agriculture_gdp,
# MAGIC      industry_gdp,
# MAGIC      services_gdp,
# MAGIC      gdp,
# MAGIC      population_total,
# MAGIC      cereal_yield,
# MAGIC      cereal_prod,
# MAGIC      prod_per_capita,
# MAGIC      production_agricola,
# MAGIC      fertilizer_efficiency,
# MAGIC      food_production_index,
# MAGIC      fertilizer_consumption, 
# MAGIC      employment_agriculture,
# MAGIC      population_pressure,
# MAGIC      forest_area,
# MAGIC      co2_capita_total,
# MAGIC      co2_per_capita,
# MAGIC      agricultural_area,
# MAGIC      freshwater_per_capita,
# MAGIC      cereal_prev,
# MAGIC      cereal_g_rate,
# MAGIC      land_area
# MAGIC )
# MAGIC VALUES (
# MAGIC   source.CountryName,
# MAGIC   source.year,
# MAGIC   source.agriculture_gdp,
# MAGIC   source.industry_gdp,
# MAGIC   source.services_gdp,
# MAGIC   source.gdp,
# MAGIC   source.population_total,
# MAGIC   source.cereal_yield,
# MAGIC   source.cereal_prod,
# MAGIC   source.prod_per_capita,
# MAGIC   source.production_agricola,
# MAGIC   source.fertilizer_efficiency,
# MAGIC   source.food_production_index,
# MAGIC   source.fertilizer_consumption,
# MAGIC   source.employment_agriculture,
# MAGIC   source.population_pressure,
# MAGIC   source.forest_area,
# MAGIC   source.co2_capita_total,
# MAGIC   source.co2_per_capita,
# MAGIC   source.agricultural_area,
# MAGIC   source.freshwater_per_capita,
# MAGIC   source.cereal_prev,
# MAGIC   source.cereal_g_rate,
# MAGIC   source.land_area
# MAGIC )

# COMMAND ----------

# MAGIC %md
# MAGIC VIEW

# COMMAND ----------

# MAGIC %sql
# MAGIC CREATE OR REPLACE VIEW vw.kpis AS 
# MAGIC SELECT
# MAGIC   CountryName AS `Country Name` ,
# MAGIC   year AS Year,
# MAGIC   agriculture_gdp AS `Agriculture GDP Percent`,
# MAGIC   industry_gdp AS `Industry GDP Percent`,
# MAGIC   services_gdp AS `Services GDP Percent`,
# MAGIC   gdp AS GDP,
# MAGIC   population_total AS `Population Total`,
# MAGIC   cereal_yield AS `Cereal Yield Kg Per Hectare`,
# MAGIC   cereal_prod AS `Cereal Production In Tons`, 
# MAGIC   prod_per_capita AS `Cereal Production Per Capita`, 
# MAGIC   production_agricola AS `Agricultural Productivity Per Land`,
# MAGIC   fertilizer_efficiency AS `Fertilizer Efficiency`,
# MAGIC   food_production_index AS `Food Production Index`,
# MAGIC   fertilizer_consumption AS `Fertilizer Consumption Kg Per Hectare`, 
# MAGIC   employment_agriculture AS `Employment In Agriculture Percent`,
# MAGIC   population_pressure AS `Population Pressure On Agriculture`,
# MAGIC   forest_area AS `Forest Area Percent`,
# MAGIC   co2_capita_total AS `CO2 Emissions Total`,
# MAGIC   co2_per_capita AS `CO2 Emissions Per Capita`,
# MAGIC   agricultural_area AS `Agricultural Land Percent`,
# MAGIC   freshwater_per_capita AS `Freshwater Availability Per Capita`,
# MAGIC   cereal_prev AS `Cereal Production Previous Year`,
# MAGIC   cereal_g_rate AS `Cereal Production Growth Rate`,
# MAGIC   land_area AS `Land Use Balance`
# MAGIC FROM dw.kpis
# MAGIC

# COMMAND ----------

# MAGIC %md
# MAGIC ML Forecast

# COMMAND ----------

# Forecast next 5 years for selected KPIs (individual last year for each KPI)
# Databricks version - reads from schema table instead of local CSV

import pandas as pd
import numpy as np
import re
from pyspark.sql import SparkSession

# --- CONFIG --- # 
SCHEMA_NAME = "vw"  # Replace with your schema name
TABLE_NAME = "kpis"         # Replace with your table name
OUTPUT_TABLE = f"{SCHEMA_NAME}.kpi_forecasts_next5yrs"  # Output table in Databricks

KPIS_TO_FORECAST = [
    "Agriculture GDP Percent",
    "Industry GDP Percent", 
    "Services GDP Percent", 
    "GDP",  
    "Population Total",  
    "Cereal Yield Kg Per Hectare",
    "Cereal Production In Tons",
    "Cereal Production Per Capita",
    "Agricultural Productivity Per Land",
    "Fertilizer Efficiency",
    "Food Production Index",
    "Fertilizer Consumption Kg Per Hectare",
    "Employment In Agriculture Percent",
    "Population Pressure On Agriculture",
    "Forest Area Percent",
    "CO2 Emissions Total",
    "CO2 Emissions Per Capita",
    "Agricultural Land Percent",
    "Freshwater Availability Per Capita",
    "Cereal Production Previous Year",
    "Cereal Production Growth Rate",
    "Land Use Balance"
]
N_FORECAST_YEARS = 5
# --------------- #

# Function to clean column names for Delta Lake compatibility
def clean_column_name(name):
    # Replace spaces and special characters with underscores
    name = re.sub(r'[ ,;{}()\n\t=]+', '_', name)
    # Remove any consecutive underscores and leading/trailing underscores
    name = re.sub(r'_+', '_', name).strip('_')
    return name

# Initialize Spark session (já disponível no Databricks como 'spark')
# spark = SparkSession.builder.getOrCreate()  # Comentado pois já existe no Databricks

# Read data from schema table
print(f"Reading data from table: {SCHEMA_NAME}.{TABLE_NAME}")
spark_df = spark.table(f"{SCHEMA_NAME}.{TABLE_NAME}")

# Convert to Pandas DataFrame
df = spark_df.toPandas()
df['Year'] = df['Year'].astype(int)
df = df.sort_values('Year').reset_index(drop=True)

print(f"Data loaded: {len(df)} records, {len(df.columns)} columns")
print(f"Data period: {df['Year'].min()} - {df['Year'].max()}")

results = []

for kpi in KPIS_TO_FORECAST:
    if kpi not in df.columns:
        print(f"[WARN] KPI '{kpi}' not found in table. Skipping.")
        continue

    # Get only non-null values for this KPI
    kpi_data = df[['Year', kpi]].dropna(subset=[kpi])
    
    if len(kpi_data) == 0:
        print(f"[WARN] KPI '{kpi}' has no data. Skipping.")
        continue
    
    # Get the last year with data for this specific KPI
    last_year = int(kpi_data['Year'].max())
    future_years = [last_year + i for i in range(1, N_FORECAST_YEARS + 1)]
    
    s = kpi_data.set_index('Year')[kpi].astype(float)
    
    print(f"Processing {kpi}: {len(s)} data points, last year = {last_year}")

    # If very short series use simple incremental average
    if len(s) < 4:
        last_val = float(s.iloc[-1])
        if len(s) >= 2:
            avg_diff = float(s.diff().dropna().mean())
        else:
            avg_diff = 0.0
        preds = [last_val + avg_diff * i for i in range(1, N_FORECAST_YEARS + 1)]
        method = "simple_trend"
    else:
        # Robust linear extrapolation (1st degree polynomial)
        x = np.array(s.index)
        y = s.values
        coef = np.polyfit(x, y, 1)
        preds = np.polyval(coef, future_years).tolist()
        method = "linear_extrapolation"

    # Save forecast rows
    for yr, pred in zip(future_years, preds):
        results.append({
            "KPI": kpi, 
            "Year": yr, 
            "Forecast": float(pred), 
            "Method": method, 
            "LastDataYear": last_year
        })

# Create DataFrame with results
out_df = pd.DataFrame(results)

# Pivot: transform KPIs into columns
pivot_df = out_df.pivot(index='Year', columns='KPI', values='Forecast').reset_index()

# Clean column names for Delta Lake compatibility
pivot_df.columns = [clean_column_name(col) if col not in ['Year', 'CountryName'] else col for col in pivot_df.columns]

# Add CountryName column
pivot_df['CountryName'] = 'Mozambique'

# Reorder columns: Year, CountryName, then KPIs
kpi_columns = [col for col in pivot_df.columns if col not in ['Year', 'CountryName']]
final_columns = ['Year', 'CountryName'] + sorted(kpi_columns)
pivot_df = pivot_df[final_columns]

# Fill NaN values with None (becomes NULL in Spark)
pivot_df = pivot_df.where(pd.notna(pivot_df), None)

print("\nFinal data structure:")
print(f"Columns: {list(pivot_df.columns)}")
print(f"Rows: {len(pivot_df)}")
print(f"Forecast years: {sorted(pivot_df['Year'].unique())}")

# Convert to Spark DataFrame
spark_forecast_df = spark.createDataFrame(pivot_df)

# Save as table in Databricks
spark_forecast_df.write.mode("overwrite").saveAsTable(OUTPUT_TABLE)

print(f"\nForecasts saved to table: {OUTPUT_TABLE}")
print("\nFirst rows of final table:")
print(pivot_df.head(10))

# Display result in Databricks
display(spark_forecast_df)

# COMMAND ----------

# MAGIC %md
# MAGIC Extract VIEW to XLSX

# COMMAND ----------

try:
    import xlsxwriter
except ModuleNotFoundError:
    %pip install xlsxwriter
    import xlsxwriter

df = spark.sql("SELECT * FROM vw.kpi_forecasts_next5yrs")
pandas_df = df.toPandas()

from IPython.display import HTML
import base64
import pandas as pd
from io import BytesIO

output = BytesIO()
with pd.ExcelWriter(output, engine='xlsxwriter') as writer:
    pandas_df.to_excel(writer, index=False, sheet_name='Forecast')
    
    worksheet = writer.sheets['Forecast']
    for i, col in enumerate(pandas_df.columns):
        max_len = max(pandas_df[col].astype(str).map(len).max(), len(col)) + 2
        worksheet.set_column(i, i, max_len)
        
excel_data = output.getvalue()
b64 = base64.b64encode(excel_data).decode()
href = f'<a href="data:application/vnd.openxmlformats-officedocument.spreadsheetml.sheet;base64,{b64}" download="kpi_forecasts_next5yrs.xlsx">📊 Download Excel XLSX</a>'
HTML(href)