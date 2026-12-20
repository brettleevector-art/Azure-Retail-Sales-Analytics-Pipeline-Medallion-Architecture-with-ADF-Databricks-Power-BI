# Azure Retail Sales Analytics Pipeline

**Medallion Architecture with Azure Data Factory, ADLS Gen2, Azure Databricks and Power BI**

An end-to-end retail data engineering project that ingests data from Azure SQL Database and a customer JSON source, lands it in Azure Data Lake Storage Gen2, transforms it through a Bronze–Silver–Gold architecture with Azure Databricks and PySpark, and delivers business reporting through Power BI.

---

## Project overview

The pipeline combines retail transactions, product and store reference data, and customer information into an analysis-ready data model.

| Component | Role in the project |
|---|---|
| Azure SQL Database | Source for products, stores and transactions |
| GitHub-hosted JSON | Customer source data |
| Azure Data Factory (ADF) | Ingestion and pipeline orchestration |
| Azure Data Lake Storage Gen2 | Bronze, Silver and Gold storage layers |
| Azure Databricks / PySpark | Data cleaning, joining and aggregation |
| Delta Lake | Storage format for the Silver and Gold datasets |
| Unity Catalog | Registration and access to published Gold tables |
| Power BI Desktop | Imported semantic model and retail analytics reports |

## Architecture — how the components connect

The diagram below shows the implemented data flow. The navigation links beneath it open the corresponding code, SQL scripts, report file or screenshots in this repository.

```mermaid
flowchart LR
    subgraph SRC["DATA SOURCES"]
        SQL[("Azure SQL Database<br/>Products · Stores · Transactions")]
        JSON["Customer JSON<br/>customers.json"]
    end

    subgraph ADF["AZURE DATA FACTORY"]
        MASTER["pl_retail_master<br/>Orchestration"]
        ING["pl_bronze_ingestion<br/>ForEach + Copy"]
    end

    subgraph LAKE["ADLS GEN2 · retail container"]
        BR["BRONZE<br/>Raw Parquet + JSON"]
        SI["SILVER<br/>Cleaned and joined Delta"]
        GO["GOLD<br/>Business aggregates"]
    end

    subgraph DBX["AZURE DATABRICKS · PYSPARK"]
        CLEAN["Bronze-to-Silver<br/>Transformation notebook"]
        AGG["Silver-to-Gold<br/>Aggregation notebook"]
        CATALOG["Unity Catalog<br/>Gold table registration"]
    end

    subgraph REPORTING["POWER BI DESKTOP"]
        MODEL["Semantic model<br/>Imported Gold tables"]
        REPORT["Retail analytics report<br/>Four report pages"]
    end

    SQL --> ING
    JSON --> ING
    MASTER -. orchestrates .-> ING
    ING --> BR
    BR --> CLEAN --> SI
    SI --> AGG --> GO
    GO --> CATALOG --> MODEL --> REPORT
```

**Explore the implementation**

- [SQL table creation](sql_queries/create_tables.sql) · [SQL validation queries](sql_queries/Verify%20the%20SQL%20data.sql)
- [Databricks configuration](notebooks/00_config.py) · [Bronze-to-Silver notebook](notebooks/01_bronze_to_silver.py)
- [Unity Catalog setup notebook](notebooks/02_catalog_setup.py) · [Silver-to-Gold notebook](notebooks/03_silver_to_gold.py)
- [Power BI report (.pbix)](power_bi/Azure_Retail_Sales_Analytics.pbix)
- [ADF and Databricks implementation screenshots](screenshots/)

> **Diagram interaction:** GitHub renders Mermaid diagrams directly in Markdown. GitHub's Mermaid rendering applies security restrictions that can disable Mermaid's own node-click actions, so the links above provide reliable navigation to the project files instead of promising clickable diagram nodes.

## Medallion architecture

### Bronze — raw ingestion

Azure Data Factory copies the source data into the ADLS Gen2 Bronze layer:

- Transactions — Parquet
- Products — Parquet
- Stores — Parquet
- Customers — JSON

The Bronze layer retains the ingested source data before transformation.

### Silver — clean and conform

Azure Databricks reads the Bronze files and prepares a consolidated retail transaction dataset. The transformation work includes:

- Casting source columns to the required data types.
- Trimming and standardising text values.
- Removing duplicate records using the relevant keys.
- Handling missing identifiers and checking customer references.
- Joining transactions with products, stores and customer data.
- Calculating transaction-level total amounts.
- Writing the cleaned dataset in Delta format.

The customer join preserves transaction records when a matching customer is unavailable.

### Gold — reporting aggregates

The Silver dataset is aggregated into four reporting datasets:

| Gold dataset | Grain / purpose |
|---|---|
| `sales_summary` | Transaction date × product × store; sales, units, transaction count and average transaction value |
| `store_performance` | Store-level sales, units sold and unique customers |
| `category_performance` | Category-level sales and units sold |
| `customer_spend` | Customer-level lifetime spend and order count |

## Power BI reports

The four Gold datasets are imported into Power BI Desktop and used to build the reporting model and report pages.

| Report page | Focus |
|---|---|
| **Sales Overview** | Sales KPIs, sales trend, store comparison, category contribution and top products |
| **Product Intelligence** | Product and category revenue and unit performance |
| **Store Performance** | Store-level sales, units and unique-customer comparison |
| **Customer Intelligence** | Customer spend, order activity and customer-level comparisons |

### Report previews

#### Sales Overview

![Sales Overview](reports/41-sales-overview.png)

#### Product Intelligence

![Product Intelligence](reports/42-product-intelligence.png)

#### Store Performance

![Store Performance](reports/43-store-performance.png)

#### Customer Intelligence

![Customer Intelligence](reports/44-customer-intelligence.png)

The editable Power BI Desktop file is available at [`power_bi/Azure_Retail_Sales_Analytics.pbix`](power_bi/Azure_Retail_Sales_Analytics.pbix).

## Validation and reconciliation

The pipeline outputs were checked against the expected source and transformation totals.

| Validation | Expected result |
|---|---:|
| Products in SQL source | 10 |
| Stores in SQL source | 5 |
| Transactions in SQL source | 30 |
| Silver rows | 30 |
| Silver units sold | 101 |
| Silver total sales | 134,570.74 |
| Distinct customers in transactions | 21 |
| Gold store sales total | 134,570.74 |
| Gold category sales total | 134,570.74 |
| Gold customer spend total | 134,570.74 |

### Store sales reconciliation

| Store | Total sales |
|---|---:|
| Tech World Outlet | 42,186.91 |
| High Street Store | 37,333.92 |
| Mega Plaza | 29,284.99 |
| Downtown Mini Store | 24,072.92 |
| City Mall Store | 1,692.00 |
| **Total** | **134,570.74** |

## Repository structure

```text
.
├── customers.json
├── notebooks/
│   ├── 00_config.py
│   ├── 01_bronze_to_silver.py
│   ├── 02_catalog_setup.py
│   └── 03_silver_to_gold.py
├── power_bi/
│   └── Azure_Retail_Sales_Analytics.pbix
├── report_design_resources/
│   ├── 01_Brand/
│   ├── 02_Page_Headers/
│   ├── 03_Icons/
│   └── 04_PowerBI_Theme/
├── reports/
│   ├── 41-sales-overview.png
│   ├── 42-product-intelligence.png
│   ├── 43-store-performance.png
│   └── 44-customer-intelligence.png
├── screenshots/
├── sql_queries/
│   ├── create_tables.sql
│   └── Verify the SQL data.sql
└── README.md
```

## Technology stack

- **Cloud and orchestration:** Azure Data Factory, Azure Data Lake Storage Gen2
- **Data processing:** Azure Databricks, PySpark
- **Data storage and governance:** Parquet, Delta Lake, Unity Catalog
- **Source systems:** Azure SQL Database, HTTP/JSON
- **Analytics and reporting:** Power BI Desktop
- **Version control:** Git and GitHub

## Project status and operational notes

- The ingestion, Bronze, Silver, Gold, orchestration and Power BI reporting work has been completed and validated against the project totals above.
- The Azure and Databricks resources used during development have since been decommissioned to avoid ongoing cloud costs.
- The PBIX contains the imported reporting data. Live refresh from the decommissioned Azure and Databricks resources is therefore not available.
- Re-running the full pipeline requires provisioning the corresponding Azure services and restoring the required identity, storage and connection configuration.
- The repository includes the project notebooks, SQL scripts, Power BI report, report design assets and implementation screenshots.

## Running or reviewing the project

The SQL scripts and Databricks notebooks document the source setup and transformation workflow. To execute the pipeline again, provision the required Azure SQL Database, ADLS Gen2, Azure Data Factory and Azure Databricks resources, then configure the relevant linked services and access permissions.

To review the reporting work without rebuilding the cloud pipeline, open `power_bi/Azure_Retail_Sales_Analytics.pbix` in Power BI Desktop.

## Security

Do not commit Azure access keys, passwords, personal access tokens, service-principal secrets, or local environment files. Review configuration files and source data before publishing the repository.


---

# Implementation Walkthrough

This section documents the end-to-end implementation of the retail analytics pipeline, from provisioning the Azure infrastructure to building the final Power BI reports. Each stage includes screenshots from the actual development process.

## 1. Azure Infrastructure Setup

The project began by provisioning the Azure resources required to support the data engineering workflow.

A Resource Group was created to organise the project resources. Azure Data Lake Storage Gen2 was configured with a dedicated storage container and separate directories for the Bronze, Silver and Gold layers.

An Azure SQL Database was provisioned to hold the retail source tables, including products, stores and transactions. Azure Data Factory was also created to manage data ingestion and pipeline orchestration.

![Azure resource provisioning](screenshots/1-create-storage-acc-and-resource-group.png)

![ADLS Gen2 storage container](screenshots/2-create-adls-conatiner-adls-storage.png)

![Data lake directory structure](screenshots/3-created-3-directories-inside-container.png)

![Azure SQL Database and source tables](screenshots/4_create-sql-server-sqldb-and-create-the-required-tables-and-load-data.png)

![Azure Data Factory workspace](screenshots/5-now-create-datafactory-in-azure.png)

## 2. Source Connectivity and Dataset Configuration

Azure Data Factory was configured to connect to the source systems and the destination data lake.

Linked services were established for Azure SQL Database, Azure Data Lake Storage Gen2 and the HTTP endpoint hosting the customer JSON data.

The required datasets were then configured to represent the SQL source tables, the Parquet destination files and the customer JSON source and destination.

This configuration established the connectivity required for the ingestion pipeline.

![SQL source dataset configuration](screenshots/6-create-ds_sql.png)

![Bronze Parquet dataset configuration](screenshots/7-create-ds_parquet_bronze.png)

![HTTP customer source configuration](screenshots/8-create-ds_http_customers.png)

![Customer JSON destination configuration](screenshots/9-create-ds_json_bronze.png)

![Azure Data Factory linked services](screenshots/10-create-required-linked-services.png)

## 3. Bronze Layer — Data Ingestion

The Bronze layer was implemented using an Azure Data Factory pipeline named `pl_bronze_ingestion`.

A parameterised ingestion approach was used to transfer the SQL source tables into ADLS Gen2. An array pipeline parameter defined the tables to process, while a ForEach activity iterated through the configured entries and executed the Copy Data activity.

A separate Copy Data activity retrieved the customer records from the HTTP JSON source.

The pipeline therefore ingested the products, stores and transactions data from Azure SQL Database, alongside customer data from the JSON source, into the Bronze layer.

![Bronze ingestion pipeline configuration](screenshots/11-create-pipiline-pl_bronze_ingestion-and-add-a-parameter-called-table-set-to-array.png)

![ForEach activity configuration](screenshots/12-add-foreach-activity-and-turn-sequential-on.png)

![Copy Data activity setup](screenshots/13-add-copydata-activity.png)

![SQL source configuration](screenshots/14-foreach-copydata-source-setup-ds_sql.png)

![Parquet destination configuration](screenshots/15-sink-setup-to-ds_parquet_bronze.png)

![Customer JSON ingestion activity](screenshots/16-copydata-activity-tocopy-customer-data.png)

![HTTP source configuration](screenshots/17-source.png)

![Customer JSON sink configuration](screenshots/18-copydata-sink.png)

The ingestion pipeline was validated and debugged to verify that the Copy Data activities executed successfully.

![Bronze pipeline validation and execution](screenshots/19-validated-and-debugged-pipeline-bronze-ingestion.png)

The individual activity outputs were inspected to verify the ingestion results.

![Ingestion execution details](screenshots/20-details1.png)

![Ingestion execution details](screenshots/21-details2.png)

![Ingestion execution details](screenshots/22-details3.png)

![Ingestion execution details](screenshots/23-details4.png)

Finally, the ADLS Gen2 Bronze directory was inspected to confirm that the source files had been successfully landed.

![Bronze storage contents](screenshots/24-files-arenow-in-bronzedirectory.png)

## 4. Azure Databricks and Storage Access Configuration

Azure Databricks was provisioned to perform the data transformation and aggregation workloads.

An access connector was created to establish managed access to the data lake. Within Unity Catalog, a storage credential and external location were configured to provide governed access to the ADLS Gen2 storage paths.

The Databricks workspace was prepared with the project notebooks required for the Bronze-to-Silver and Silver-to-Gold processing stages.

![Databricks workspace and compute setup](screenshots/25-create-and-launch-databricks-workspace-and-create-a-cluster.png)

![Databricks access connector](screenshots/26-create-an-access-connector-for-databricks-inside-resource-group.png)

![Unity Catalog storage credential](screenshots/27-create-a-credential-in-catalog.png)

![Unity Catalog external location](screenshots/28-create-an-external-location.png)

![Databricks workspace and project notebooks](screenshots/29-created-workspace-in-databricks-and-4-notebooks.png)

## 5. Silver Layer — Data Cleaning and Transformation

The transformation process was implemented using PySpark notebooks in Azure Databricks.

A shared configuration notebook was created to define the storage paths and connection settings used by the processing notebooks.

The Bronze-to-Silver transformation reads the raw datasets and prepares a consolidated retail transactions dataset.

The transformations include:

- Casting columns to their appropriate data types.
- Trimming and standardising text fields.
- Removing duplicate records.
- Checking customer references before joining.
- Joining transaction, product, store and customer data.
- Calculating transaction-level total amounts.
- Writing the cleaned dataset in Delta format.

The resulting Silver layer provides a consolidated and standardised dataset for downstream business aggregation.

![Databricks configuration notebook](screenshots/30(00_config).png)

![Bronze to Silver transformation notebook](screenshots/31(01_bronze_to_silver).png)

## 6. Unity Catalog Configuration and Gold Layer

Unity Catalog was configured to organise and provide access to the processed datasets.

The Gold transformation notebook reads the validated Silver dataset and produces business-level aggregates for reporting.

Four Gold datasets were created:

- `sales_summary` — sales aggregated by transaction date, product and store.
- `store_performance` — sales, units sold and unique customers by store.
- `category_performance` — sales and units sold by product category.
- `customer_spend` — lifetime spend and order counts by customer.

These datasets provide the reporting foundation for the Power BI layer.

![Unity Catalog setup](screenshots/32(02_catalog_setup).png)

![Silver to Gold transformation notebook](screenshots/33(03_silver_to_gold).png)

## 7. End-to-End Pipeline Orchestration

After developing the individual ingestion and transformation processes, Azure Data Factory was configured to orchestrate their execution.

An Azure Databricks linked service was created in ADF, allowing the pipeline to execute the Databricks notebooks.

The orchestration connected the Bronze ingestion process to the Silver transformation and Gold aggregation stages using success dependencies.

A pipeline trigger was also configured. The master pipeline was then executed and its activity statuses were checked to verify successful completion.

![Databricks linked service in ADF](screenshots/34-create-azure-databricks-linked-service-in-adf.png)

![Silver notebook activity](screenshots/35-create-databricks-notebook-activity-for-silver.png)

![Gold notebook activity](screenshots/36-create-databricks-notebook-activity-for-gold.png)

![Connected orchestration activities](screenshots/37-connected-the-activities-for-orchastration.png)

![Pipeline trigger configuration](screenshots/38-created-trigger.png)

![Successful end-to-end pipeline execution](screenshots/39-ran-the-retail-master-pipeline-successfully.png)

## 8. Power BI — Data Modelling and Reporting

The Gold datasets were imported into Power BI Desktop to develop the reporting and analytics layer.

The data model was organised around the main `sales_summary` table, supported by date, product and store dimensions. The additional store, category and customer aggregate datasets were used for their respective reporting requirements.

A dedicated `_Measures` table was created to organise the DAX measures used across the report pages.

![Power BI data model](screenshots/40-pushed-data-imported-into-powerbi-here-modelled-it-with-3-seperate-aggregate-tables-maintable-salesoverview-and-a-measure-table.png)

### Final Power BI Reports

The completed Power BI report contains four pages, each designed to answer a different set of retail business questions.

**Sales Overview**

Provides an executive view of retail performance through sales KPIs, transaction trends, store comparisons, category contribution and top-performing products.

![Sales Overview report](reports/41-sales-overview.png)

**Product Intelligence**

Explores product and category performance, helping identify the products and categories contributing to overall sales and units sold.

![Product Intelligence report](reports/42-product-intelligence.png)

**Store Performance**

Compares store-level revenue, units sold and unique customers to provide a view of individual store performance.

![Store Performance report](reports/43-store-performance.png)

**Customer Intelligence**

Analyses customer spending and order activity, highlighting customer-level contribution and spending patterns.

![Customer Intelligence report](reports/44-customer-intelligence.png)

---

## Project Completion

The project progressed from source system ingestion through the Bronze, Silver and Gold data layers, followed by end-to-end orchestration and Power BI reporting.

The implementation demonstrates the integration of Azure Data Factory, ADLS Gen2, Azure Databricks, PySpark, Delta Lake, Unity Catalog and Power BI in a complete retail data engineering and analytics workflow.

The Azure and Databricks resources used during development have since been decommissioned. The project notebooks, SQL scripts, screenshots, report assets and Power BI file are retained in this repository as the implementation record.

