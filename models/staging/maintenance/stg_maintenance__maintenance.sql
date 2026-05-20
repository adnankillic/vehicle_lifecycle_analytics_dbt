with source as (
    select * from {{ source('maintenance', 'maintenance') }}
),

renamed as (
    select
        maintenance_id,
        vehicle_id,
        damage_id,
        maintenance_type,
        cast(scheduled_date as date) as scheduled_date,
        cast(completed_date as date) as completed_date,
        cost,
        service_partner,
        mileage_at_service,
        cast(next_due_date  as date) as next_due_date,
        next_due_km,

        case when damage_id is not null then 'damage_related'
             else 'preventive'
        end                          as maintenance_category,

        date_diff(
            cast(completed_date as date),
            cast(scheduled_date as date),
            day
        )                            as days_to_complete

    from source
)

select * from renamed
