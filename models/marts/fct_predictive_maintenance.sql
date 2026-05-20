{{ config(materialized='table') }}

with

    maintenance as (
        select * from {{ ref('stg_maintenance__maintenance') }}
    )

    , vehicles as (
        select
            v.vehicle_id
            , v.brand
            , f.odometer_km
        from {{ ref('stg_fleet__vehicles') }}      v
        left join {{ ref('stg_fleet__fleet_inventory') }} f using (vehicle_id)
    )

select
    maintenance.maintenance_id
    , maintenance.vehicle_id
    , maintenance.maintenance_type
    , maintenance.maintenance_category
    , maintenance.scheduled_date
    , maintenance.completed_date
    , maintenance.days_to_complete
    , maintenance.cost
    , maintenance.service_partner
    , maintenance.mileage_at_service
    , maintenance.next_due_date
    , maintenance.next_due_km
    , maintenance.damage_id

    , vehicles.brand
    , vehicles.odometer_km as current_odometer_km

    , case
        when maintenance.next_due_date <= current_date()                              then 'overdue'
        when maintenance.next_due_date <= date_add(current_date(), interval 30 day)   then 'due_soon'
        else                                                                               'ok'
      end as maintenance_status

    , case
        when maintenance.next_due_km is not null
             and vehicles.odometer_km >= maintenance.next_due_km then true
        else false
      end as km_threshold_exceeded

from maintenance
left join vehicles using (vehicle_id)
