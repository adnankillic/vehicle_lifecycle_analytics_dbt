with source as (
    select * from {{ source('logistics', 'deliveries') }}
),

renamed as (
    select
        delivery_id,
        subscription_id,
        vehicle_id,
        delivery_type,
        delivery_method,
        cast(planned_date as date)  as planned_date,
        cast(actual_date  as date)  as actual_date,
        delay_days,
        logistics_partner,
        delivery_cost,
        region,

        case when delay_days > 0 then true else false end as is_delayed,
        extract(month from cast(planned_date as date))    as delivery_month,
        extract(year  from cast(planned_date as date))    as delivery_year

    from source
)

select * from renamed
