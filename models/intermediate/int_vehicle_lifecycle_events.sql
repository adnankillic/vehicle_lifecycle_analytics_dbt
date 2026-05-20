{{ config(materialized='ephemeral') }}

with

    subscriptions_start as (
        select
            vehicle_id
            , subscription_id
            , start_date          as event_date
            , 'subscription_start' as event_type
            , monthly_fee         as event_value
        from {{ ref('stg_subscriptions__subscriptions') }}
    )

    , subscriptions_end as (
        select
            vehicle_id
            , subscription_id
            , end_date            as event_date
            , 'subscription_end'  as event_type
            , monthly_fee         as event_value
        from {{ ref('stg_subscriptions__subscriptions') }}
        where end_date is not null
    )

    , deliveries as (
        select
            vehicle_id
            , subscription_id
            , actual_date                        as event_date
            , concat('delivery_', delivery_type) as event_type
            , delivery_cost                      as event_value
        from {{ ref('stg_logistics__deliveries') }}
    )

    , damages as (
        select
            vehicle_id
            , subscription_id
            , reported_date       as event_date
            , 'damage_reported'   as event_type
            , repair_cost         as event_value
        from {{ ref('stg_damage__damages') }}
    )

    , remarketing as (
        select
            vehicle_id
            , null                as subscription_id
            , exit_date           as event_date
            , 'remarketing'       as event_type
            , sale_price          as event_value
        from {{ ref('stg_remarketing__remarketing') }}
    )

    , unioned as (
        select * from subscriptions_start
        union all select * from subscriptions_end
        union all select * from deliveries
        union all select * from damages
        union all select * from remarketing
    )

select
    {{ dbt_utils.generate_surrogate_key(['vehicle_id', 'event_type', 'event_date']) }} as event_id
    , vehicle_id
    , subscription_id
    , event_date
    , event_type
    , event_value
from unioned
where event_date is not null
order by vehicle_id, event_date
