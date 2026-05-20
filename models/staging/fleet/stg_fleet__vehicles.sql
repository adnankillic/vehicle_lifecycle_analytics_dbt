with source as (
    select * from {{ source('fleet', 'vehicles') }}
),

renamed as (
    select
        vehicle_id,
        vin,
        brand,
        model,
        variant,
        fuel_type,
        color,
        purchase_price,
        cast(acquisition_date as date)  as acquisition_date,
        oem_partner,
        contract_type,

        case
            when fuel_type in ('electric', 'hybrid') then true
            else false
        end                             as is_low_emission,

        case
            when purchase_price >= 50000 then 'premium'
            when purchase_price >= 30000 then 'mid_range'
            else                              'economy'
        end                             as vehicle_segment

    from source
)

select * from renamed
