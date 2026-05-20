{{ config(materialized='ephemeral') }}

with

    deliveries as (
        select
            delivery_id
            , vehicle_id
            , subscription_id
            , delivery_type
            , delivery_method
            , logistics_partner
            , region
            , delivery_month
            , delivery_year
            , is_delayed
            , delay_days
            , delivery_cost
            , case
                when delivery_month in (12, 1, 2) then 'winter'
                when delivery_month in (3, 4, 5)  then 'spring'
                when delivery_month in (6, 7, 8)  then 'summer'
                else 'autumn'
              end as delivery_season
        from {{ ref('stg_logistics__deliveries') }}
    )

select
    delivery_id
    , vehicle_id
    , subscription_id
    , delivery_type
    , delivery_method
    , logistics_partner
    , region
    , delivery_month
    , delivery_year
    , delivery_season
    , is_delayed
    , delay_days
    , delivery_cost
    , case when delay_days > 3 then true else false end as is_critical_delay
from deliveries
