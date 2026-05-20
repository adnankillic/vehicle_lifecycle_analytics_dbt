{{ config(materialized='ephemeral') }}

with

    damages as (
        select * from {{ ref('stg_damage__damages') }}
    )

    , vehicles as (
        select
            vehicle_id
            , brand
            , fuel_type
            , vehicle_segment
            , purchase_price
        from {{ ref('stg_fleet__vehicles') }}
    )

    , subscriptions as (
        select
            subscription_id
            , planned_duration_months
            , monthly_fee
        from {{ ref('stg_subscriptions__subscriptions') }}
    )

select
    d.damage_id
    , d.vehicle_id
    , d.subscription_id
    , d.reported_date
    , d.damage_type
    , d.severity
    , d.repair_cost
    , d.repair_days
    , d.at_fault
    , d.insurance_claimed
    , d.insurance_covered_cost
    , d.self_insured_cost
    , d.damage_season

    , v.brand
    , v.fuel_type
    , v.vehicle_segment
    , v.purchase_price

    , safe_divide(d.repair_cost, v.purchase_price) * 100    as repair_cost_to_purchase_pct
    , safe_divide(s.monthly_fee, 30) * d.repair_days        as revenue_lost_during_repair

from damages d
left join vehicles      v using (vehicle_id)
left join subscriptions s using (subscription_id)
