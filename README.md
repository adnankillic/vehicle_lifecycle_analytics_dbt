# Vehicle Lifecycle Analytics

End-to-end analytics engineering project modelling the complete vehicle lifecycle of a car subscription business — from fleet procurement to customer delivery, damage & maintenance management, and remarketing.

---

## Overview

A car subscription platform manages thousands of vehicles simultaneously. Each vehicle goes through a lifecycle:

```
OEM Purchase → Fleet Registration → Customer Subscription
     → Delivery → Usage (Damage + Maintenance) → Return → Remarketing
```

This project builds a scalable, semantic data layer that answers key operational questions across this lifecycle — modelled with dbt Core on BigQuery and visualised in Looker Studio.

---

## Stack

| Layer | Tool |
|---|---|
| Warehouse | Google BigQuery (EU) |
| Transformation | dbt Core 1.11 |
| Visualization | Google Data Studio |
| Seed Data | Python (Faker + NumPy) |

---

## Project Structure

```
vehicle_lifecycle_analytics/
├── generate_seeds.py             # Dummy data generator (500 vehicles, 14k+ rows)
├── dbt_project.yml
├── packages.yml
├── macros/
│   └── generate_schema_name.sql  # Overrides default dbt schema naming
└── models/
    ├── staging/                  # 1:1 source tables — type casting, light derivations
    │   ├── fleet/
    │   ├── subscriptions/
    │   ├── logistics/
    │   ├── damage/
    │   ├── maintenance/
    │   └── remarketing/
    ├── intermediate/             # Business logic, joins, lifecycle assembly
    │   ├── int_vehicle_lifecycle_events.sql
    │   ├── int_vehicle_active_days.sql
    │   ├── int_delivery_performance.sql
    │   └── int_damage_cost_enriched.sql
    └── marts/                    # Final analytical tables
        ├── dim_vehicles.sql
        ├── fct_fleet_utilization.sql
        ├── fct_delivery_performance.sql
        ├── fct_damage_analysis.sql
        ├── fct_predictive_maintenance.sql
        └── fct_vehicle_pnl.sql
```

---

## Data Lineage

![dbt Lineage Graph](docs/lineage.png)

---

## Key Models

### `fct_vehicle_pnl`
Per-vehicle unit economics across the full lifecycle.

```
Revenue  =  Subscription Revenue  +  Remarketing Sale Price
Cost     =  Purchase Price  +  Logistics  +  Repairs  +  Maintenance
──────────────────────────────────────────────────────────────────────
Gross Margin  =  Revenue  −  Cost
Vehicle ROI   =  Gross Margin  /  Purchase Price
```

### `fct_fleet_utilization`
Utilization rate filtered by `is_salable` — distinguishes vehicles that are physically available from those that are truly ready to subscribe.

### `fct_delivery_performance`
SLA analysis by logistics partner and delivery method (home delivery vs hub pickup). Includes seasonal delay analysis and revenue-at-risk from delays.

### `fct_damage_analysis`
Damage rates by brand, season, and fault party. Splits repair costs into `insurance_covered` vs `self_insured`.

### `fct_predictive_maintenance`
Next-due maintenance alerts based on `next_due_date` and `next_due_km` thresholds.

---

## BigQuery Dataset Layout

```
your-gcp-project/
├── vla_raw      ← Source tables (CSV uploads)
├── staging      ← Staging views (dbt views)
└── marts        ← Final analytical tables (dbt tables)
```

---

## Dashboard

[**View Data Studio Dashboard →**](https://datastudio.google.com/reporting/4e82c16f-b583-43ae-9bba-399718fe1085)

4 pages:
1. **Fleet Overview** — utilization rate, fleet status distribution, salability breakdown
2. **Logistics Performance** — partner SLA, home delivery vs hub pickup, monthly delay trend
3. **Damage & Maintenance** — repair cost by brand, severity by season, overdue maintenance alerts
4. **Vehicle P&L** — gross margin by brand, cost breakdown, residual value gap by sale channel

---

## Setup

```bash
# 1. Install dbt
pip install dbt-core dbt-bigquery

# 2. Authenticate with GCP
gcloud auth application-default login

# 3. Configure profiles.yml
#    Copy profiles.yml to ~/.dbt/profiles.yml
#    Replace YOUR_GCP_PROJECT_ID with your GCP project ID

# 4. Update sources.yml
#    Replace YOUR_GCP_PROJECT_ID in all models/staging/*/_sources.yml files

# 5. Generate seed data
python generate_seeds.py
# Upload the generated CSVs from seeds/ to BigQuery vla_raw dataset

# 6. Install dbt packages
dbt deps

# 7. Run all models
dbt run

# 8. Run data quality tests
dbt test
```

---

## Seed Data

Dummy data generated with `generate_seeds.py` using Faker and NumPy. Realistic business patterns embedded:

| Pattern | Detail |
|---|---|
| Seasonality | Winter months → +30% damage severity, +20% delivery delays |
| Brand effect | Premium brands generate fewer but costlier repairs |
| Partner reliability | Logistics partners vary from 6% to 20% delay rates |
| Insurance logic | Minor damages 15% claimed, major damages 90% claimed |
| Residual value | Average gap of €−2,007 below book value at exit |

---

## Data Quality

111 dbt tests across all layers — unique keys, not null checks, accepted values, and expression tests.

```
dbt test
# PASS=111 WARN=0 ERROR=0
```
