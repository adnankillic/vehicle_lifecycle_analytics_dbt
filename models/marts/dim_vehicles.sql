{{ config(materialized='table') }}

select
    vehicle_id
    , vin
    , brand
    , model
    , variant
    , fuel_type
    , color
    , purchase_price
    , acquisition_date
    , oem_partner
    , contract_type
    , is_low_emission
    , vehicle_segment
from {{ ref('stg_fleet__vehicles') }}
