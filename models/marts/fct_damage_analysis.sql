{{ config(materialized='table') }}

select
    damage_id
    , vehicle_id
    , subscription_id
    , reported_date
    , damage_type
    , severity
    , repair_cost
    , repair_days
    , at_fault
    , insurance_claimed
    , insurance_covered_cost
    , self_insured_cost
    , damage_season
    , brand
    , fuel_type
    , vehicle_segment
    , purchase_price
    , repair_cost_to_purchase_pct
    , revenue_lost_during_repair
from {{ ref('int_damage_cost_enriched') }}
