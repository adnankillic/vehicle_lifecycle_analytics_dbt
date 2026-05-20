with source as (
    select * from {{ source('damage', 'damages') }}
),

renamed as (
    select
        damage_id,
        vehicle_id,
        subscription_id,
        cast(reported_date     as date) as reported_date,
        damage_type,
        severity,
        repair_cost,
        cast(repair_start_date as date) as repair_start_date,
        cast(repair_end_date   as date) as repair_end_date,
        repair_days,
        at_fault,
        insurance_claimed,

        case when insurance_claimed = true
             then repair_cost else 0
        end                             as insurance_covered_cost,

        case when insurance_claimed = false
             then repair_cost else 0
        end                             as self_insured_cost,

        case
            when extract(month from cast(reported_date as date)) in (12, 1, 2)  then 'winter'
            when extract(month from cast(reported_date as date)) in (3, 4, 5)   then 'spring'
            when extract(month from cast(reported_date as date)) in (6, 7, 8)   then 'summer'
            else 'autumn'
        end                             as damage_season

    from source
)

select * from renamed
