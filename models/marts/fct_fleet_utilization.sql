{{ config(materialized='table') }}

with

    vehicles as (
        select * from {{ ref('stg_fleet__vehicles') }}
    )

    , fleet as (
        select * from {{ ref('stg_fleet__fleet_inventory') }}
    )

    , active_days as (
        select * from {{ ref('int_vehicle_active_days') }}
    )

    , damages as (
        select
            vehicle_id
            , count(*)         as total_damage_count
            , sum(repair_days) as total_days_in_repair
            , sum(repair_cost) as total_repair_cost
        from {{ ref('stg_damage__damages') }}
        group by 1
    )

    , maintenance as (
        select
            vehicle_id
            , sum(cost) as total_maintenance_cost
        from {{ ref('stg_maintenance__maintenance') }}
        group by 1
    )

select
    v.vehicle_id
    , v.brand
    , v.model
    , v.fuel_type
    , v.vehicle_segment
    , v.is_low_emission
    , v.purchase_price
    , v.acquisition_date

    , f.current_status
    , f.is_salable
    , f.is_available_for_subscription
    , f.odometer_km

    , ad.total_days_in_fleet
    , ad.active_days
    , ad.idle_days
    , ad.utilization_rate_pct

    , coalesce(d.total_damage_count, 0)     as total_damage_count
    , coalesce(d.total_days_in_repair, 0)   as total_days_in_repair
    , coalesce(d.total_repair_cost, 0)      as total_repair_cost
    , coalesce(m.total_maintenance_cost, 0) as total_maintenance_cost

from vehicles v
left join fleet        f  using (vehicle_id)
left join active_days  ad using (vehicle_id)
left join damages      d  using (vehicle_id)
left join maintenance  m  using (vehicle_id)
