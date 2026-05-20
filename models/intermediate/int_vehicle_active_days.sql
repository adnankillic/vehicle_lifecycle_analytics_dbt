{{ config(materialized='ephemeral') }}

with

    subs as (
        select
            vehicle_id
            , start_date
            , coalesce(end_date, current_date()) as end_date
        from {{ ref('stg_subscriptions__subscriptions') }}
    )

    , vehicles as (
        select
            vehicle_id
            , acquisition_date
        from {{ ref('stg_fleet__vehicles') }}
    )

    , vehicle_days as (
        select
            v.vehicle_id
            , v.acquisition_date
            , date_diff(current_date(), v.acquisition_date, day) as total_days_in_fleet
            , sum(date_diff(s.end_date, s.start_date, day))      as active_days
        from vehicles v
        left join subs s using (vehicle_id)
        group by 1, 2
    )

select
    vehicle_id
    , acquisition_date
    , total_days_in_fleet
    , coalesce(active_days, 0)                         as active_days
    , total_days_in_fleet - coalesce(active_days, 0)   as idle_days
    , safe_divide(
        coalesce(active_days, 0),
        total_days_in_fleet
    ) * 100                                            as utilization_rate_pct
from vehicle_days
