with source as (
    select * from {{ source('subscriptions', 'subscriptions') }}
),

renamed as (
    select
        subscription_id,
        vehicle_id,
        customer_id,
        cast(start_date as date)              as start_date,
        cast(end_date   as date)              as end_date,
        planned_duration_months,
        monthly_fee,
        subscription_status,

        date_diff(
            coalesce(cast(end_date as date), current_date()),
            cast(start_date as date),
            day
        )                                     as actual_duration_days,

        monthly_fee * planned_duration_months as planned_total_revenue

    from source
)

select * from renamed
