with source as (
    select * from {{ source('remarketing', 'remarketing') }}
),

renamed as (
    select
        vehicle_id,
        cast(exit_date as date) as exit_date,
        exit_mileage,
        book_value,
        sale_price,
        residual_value_gap,
        sale_channel,
        days_to_sell,

        safe_divide(sale_price - book_value, book_value) * 100 as residual_value_gap_pct,

        case
            when residual_value_gap >= 0 then 'above_book'
            else                              'below_book'
        end                                                     as remarketing_outcome

    from source
)

select * from renamed
