with source as (
    select * from {{ source('fleet', 'fleet_inventory') }}
),

renamed as (
    select
        vehicle_id,
        current_status,
        is_salable,
        current_location,
        odometer_km,
        cast(last_status_update as date) as last_status_update,

        case
            when current_status = 'with_customer' then true
            else false
        end                               as is_active,

        case
            when current_status in ('in_compound', 'in_transit')
                 and is_salable = true    then true
            else false
        end                               as is_available_for_subscription

    from source
)

select * from renamed
