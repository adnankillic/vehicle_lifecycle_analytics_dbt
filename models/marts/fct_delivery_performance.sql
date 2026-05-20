{{ config(materialized='table') }}

with

    base as (
        select * from {{ ref('int_delivery_performance') }}
    )

    , vehicles as (
        select
            vehicle_id
            , brand
            , vehicle_segment
        from {{ ref('stg_fleet__vehicles') }}
    )

    , subscriptions as (
        select
            subscription_id
            , monthly_fee
        from {{ ref('stg_subscriptions__subscriptions') }}
    )

select
    base.delivery_id
    , base.vehicle_id
    , base.subscription_id
    , base.delivery_type
    , base.delivery_method
    , base.logistics_partner
    , base.region
    , base.delivery_month
    , base.delivery_year
    , base.delivery_season
    , base.is_delayed
    , base.is_critical_delay
    , base.delay_days
    , base.delivery_cost
    , vehicles.brand
    , vehicles.vehicle_segment
    , subscriptions.monthly_fee
    , coalesce(
        safe_divide(subscriptions.monthly_fee, 30) * base.delay_days,
        0
    ) as revenue_at_risk_from_delay
from base
left join vehicles      using (vehicle_id)
left join subscriptions using (subscription_id)
