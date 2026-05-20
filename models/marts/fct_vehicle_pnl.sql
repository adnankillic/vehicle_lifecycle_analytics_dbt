{{ config(materialized='table') }}

with

    vehicles as (
        select
            vehicle_id
            , brand
            , model
            , fuel_type
            , vehicle_segment
            , purchase_price
            , acquisition_date
            , oem_partner
            , contract_type
        from {{ ref('stg_fleet__vehicles') }}
    )

    , subscription_revenue as (
        select
            vehicle_id
            , count(*)                                              as total_subscriptions
            , sum(
                date_diff(coalesce(end_date, current_date()), start_date, month)
                * monthly_fee
            )                                                       as total_subscription_revenue
            , countif(subscription_status = 'completed')            as completed_subscriptions
        from {{ ref('stg_subscriptions__subscriptions') }}
        group by 1
    )

    , logistics_cost as (
        select
            vehicle_id
            , sum(delivery_cost) as total_logistics_cost
            , count(*)           as total_deliveries
        from {{ ref('stg_logistics__deliveries') }}
        group by 1
    )

    , repair_cost as (
        select
            vehicle_id
            , sum(repair_cost)            as total_repair_cost
            , sum(self_insured_cost)      as total_self_insured_cost
            , sum(insurance_covered_cost) as total_insurance_covered_cost
            , count(*)                    as total_damage_events
        from {{ ref('stg_damage__damages') }}
        group by 1
    )

    , maintenance_cost as (
        select
            vehicle_id
            , sum(cost)                                     as total_maintenance_cost
            , countif(maintenance_category = 'preventive')  as preventive_maintenance_count
        from {{ ref('stg_maintenance__maintenance') }}
        group by 1
    )

    , remarketing as (
        select
            vehicle_id
            , sale_price
            , book_value
            , residual_value_gap
            , residual_value_gap_pct
            , sale_channel
            , exit_mileage
            , days_to_sell
            , remarketing_outcome
        from {{ ref('stg_remarketing__remarketing') }}
    )

select
    vehicles.vehicle_id
    , vehicles.brand
    , vehicles.model
    , vehicles.fuel_type
    , vehicles.vehicle_segment
    , vehicles.purchase_price
    , vehicles.acquisition_date
    , vehicles.oem_partner
    , vehicles.contract_type

    -- Subscription metrics
    , coalesce(subscription_revenue.total_subscriptions, 0)         as total_subscriptions
    , coalesce(subscription_revenue.completed_subscriptions, 0)     as completed_subscriptions
    , coalesce(subscription_revenue.total_subscription_revenue, 0)  as total_subscription_revenue

    -- Cost breakdown
    , vehicles.purchase_price                                        as acquisition_cost
    , coalesce(logistics_cost.total_logistics_cost, 0)              as total_logistics_cost
    , coalesce(repair_cost.total_repair_cost, 0)                    as total_repair_cost
    , coalesce(repair_cost.total_self_insured_cost, 0)              as total_self_insured_cost
    , coalesce(repair_cost.total_insurance_covered_cost, 0)         as total_insurance_covered_cost
    , coalesce(maintenance_cost.total_maintenance_cost, 0)          as total_maintenance_cost
    , coalesce(logistics_cost.total_logistics_cost, 0)
      + coalesce(repair_cost.total_repair_cost, 0)
      + coalesce(maintenance_cost.total_maintenance_cost, 0)        as total_operational_cost

    -- Remarketing
    , coalesce(remarketing.sale_price, 0)                           as remarketing_sale_price
    , remarketing.book_value
    , remarketing.residual_value_gap
    , remarketing.residual_value_gap_pct
    , remarketing.sale_channel
    , remarketing.exit_mileage
    , remarketing.days_to_sell
    , remarketing.remarketing_outcome

    -- P&L
    , coalesce(subscription_revenue.total_subscription_revenue, 0)
      + coalesce(remarketing.sale_price, 0)                         as total_revenue

    , vehicles.purchase_price
      + coalesce(logistics_cost.total_logistics_cost, 0)
      + coalesce(repair_cost.total_repair_cost, 0)
      + coalesce(maintenance_cost.total_maintenance_cost, 0)        as total_cost

    , (coalesce(subscription_revenue.total_subscription_revenue, 0)
       + coalesce(remarketing.sale_price, 0))
      - (vehicles.purchase_price
         + coalesce(logistics_cost.total_logistics_cost, 0)
         + coalesce(repair_cost.total_repair_cost, 0)
         + coalesce(maintenance_cost.total_maintenance_cost, 0))    as gross_margin

    , safe_divide(
        (coalesce(subscription_revenue.total_subscription_revenue, 0)
         + coalesce(remarketing.sale_price, 0))
        - (vehicles.purchase_price
           + coalesce(logistics_cost.total_logistics_cost, 0)
           + coalesce(repair_cost.total_repair_cost, 0)
           + coalesce(maintenance_cost.total_maintenance_cost, 0)),
        vehicles.purchase_price
    ) * 100                                                          as vehicle_roi_pct

    , coalesce(repair_cost.total_damage_events, 0)                  as total_damage_events
    , coalesce(logistics_cost.total_deliveries, 0)                  as total_deliveries
    , coalesce(maintenance_cost.preventive_maintenance_count, 0)    as preventive_maintenance_count

from vehicles
left join subscription_revenue  using (vehicle_id)
left join logistics_cost         using (vehicle_id)
left join repair_cost            using (vehicle_id)
left join maintenance_cost       using (vehicle_id)
left join remarketing            using (vehicle_id)
