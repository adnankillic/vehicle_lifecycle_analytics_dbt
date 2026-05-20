"""
Vehicle Lifecycle Analytics — Dummy Data Generator
Author  : Portfolio Project
Project : Vehicle Lifecycle Analytics — Portfolio Project
Stack   : Python → CSV → BigQuery → dbt → Tableau

Tables generated
----------------
1. vehicles
2. fleet_inventory
3. subscriptions
4. deliveries
5. damages
6. maintenance
7. remarketing
"""

import random
import uuid
import os
import numpy as np
import pandas as pd
from faker import Faker
from datetime import datetime, timedelta

fake = Faker("de_DE")
random.seed(42)
np.random.seed(42)

OUTPUT_DIR = "seeds"
os.makedirs(OUTPUT_DIR, exist_ok=True)

# ── Simulation window ──────────────────────────────────────────────────────────
SIM_START = datetime(2022, 1, 1)
SIM_END   = datetime(2024, 12, 31)

def rand_date(start: datetime, end: datetime) -> datetime:
    delta = (end - start).days
    return start + timedelta(days=random.randint(0, delta))

def fmt(d) -> str:
    if d is None:
        return None
    return d.strftime("%Y-%m-%d")

# ══════════════════════════════════════════════════════════════════════════════
# REFERENCE DATA
# ══════════════════════════════════════════════════════════════════════════════

BRANDS = {
    # brand: (oem_partner, avg_purchase_price, damage_multiplier, repair_cost_multiplier)
    "Volkswagen" : ("Volkswagen AG",      28_000, 1.0,  1.0),
    "BMW"        : ("BMW Group",          52_000, 0.8,  1.6),
    "Mercedes"   : ("Mercedes-Benz AG",   58_000, 0.8,  1.7),
    "Audi"       : ("Volkswagen AG",      48_000, 0.85, 1.5),
    "Tesla"      : ("Tesla Inc.",         55_000, 0.7,  1.8),
    "Hyundai"    : ("Hyundai Motor",      32_000, 1.1,  0.9),
    "Kia"        : ("Hyundai Motor",      30_000, 1.1,  0.85),
    "Opel"       : ("Stellantis",         24_000, 1.2,  0.8),
    "Fiat"       : ("Stellantis",         22_000, 1.25, 0.75),
    "Toyota"     : ("Toyota Motor",       35_000, 0.75, 1.0),
    "Lexus"      : ("Toyota Motor",       62_000, 0.7,  1.9),
    "Mazda"      : ("Mazda Motor",        29_000, 0.9,  0.95),
    "BYD"        : ("BYD Auto",           38_000, 1.3,  1.1),
}

MODELS = {
    "Volkswagen" : ["Golf", "Polo", "Tiguan", "ID.3", "ID.4"],
    "BMW"        : ["Serie 3", "Serie 5", "X3", "X5", "iX"],
    "Mercedes"   : ["A-Klasse", "C-Klasse", "GLC", "EQA", "EQC"],
    "Audi"       : ["A3", "A4", "Q3", "Q5", "e-tron"],
    "Tesla"      : ["Model 3", "Model Y", "Model S"],
    "Hyundai"    : ["i30", "Tucson", "Kona Electric", "IONIQ 5"],
    "Kia"        : ["Ceed", "Sportage", "EV6", "Niro"],
    "Opel"       : ["Corsa", "Astra", "Mokka", "Grandland"],
    "Fiat"       : ["500", "500e", "Tipo", "Panda"],
    "Toyota"     : ["Corolla", "RAV4", "bZ4X", "Yaris"],
    "Lexus"      : ["UX", "NX", "RX", "LBX"],
    "Mazda"      : ["Mazda3", "Mazda6", "CX-5", "CX-60"],
    "BYD"        : ["Atto 3", "Seal", "Dolphin"],
}

FUEL_TYPES = {
    "Volkswagen" : ["petrol", "diesel", "electric", "hybrid"],
    "BMW"        : ["petrol", "diesel", "electric", "hybrid"],
    "Mercedes"   : ["petrol", "diesel", "electric", "hybrid"],
    "Audi"       : ["petrol", "diesel", "electric", "hybrid"],
    "Tesla"      : ["electric"],
    "Hyundai"    : ["petrol", "electric", "hybrid"],
    "Kia"        : ["petrol", "electric", "hybrid"],
    "Opel"       : ["petrol", "diesel", "electric"],
    "Fiat"       : ["petrol", "electric"],
    "Toyota"     : ["petrol", "hybrid", "electric"],
    "Lexus"      : ["hybrid", "electric"],
    "Mazda"      : ["petrol", "diesel", "hybrid"],
    "BYD"        : ["electric"],
}

COLORS   = ["Schwarz", "Weiß", "Silber", "Grau", "Blau", "Rot", "Grün", "Braun"]
CONTRACT = ["direct_purchase", "leaseback", "buyback_guaranteed"]

LOGISTICS_PARTNERS = {
    # partner: (base_cost_eur, delay_probability, avg_delay_days)
    "AutoLogistik GmbH"   : (180, 0.12, 1.5),
    "SpeedDrive AG"        : (220, 0.06, 0.8),
    "FlexTransport GmbH"  : (160, 0.20, 2.5),
    "PremiumDeliver UG"   : (260, 0.04, 0.5),
}

DELIVERY_METHODS = ["home_delivery", "hub_pickup"]

DAMAGE_TYPES = ["scratch", "dent", "mechanical", "windshield", "tyre", "total_loss"]
SEVERITIES   = ["minor", "moderate", "major"]
AT_FAULT     = ["customer", "third_party", "unknown"]

MAINTENANCE_TYPES = ["oil_change", "tyre_rotation", "tuv_inspection",
                     "seasonal_tyre", "brake_service", "air_filter"]

SERVICE_PARTNERS = ["AutoService Berlin", "TechWerk München", "KFZ Meister Hamburg",
                    "AutoFix Frankfurt", "DriveReady Köln", "Werkstatt Nord"]

SALE_CHANNELS = ["auction", "dealer", "b2b_fleet"]

DE_REGIONS = ["Bayern", "Berlin", "Hamburg", "Nordrhein-Westfalen",
              "Baden-Württemberg", "Hessen", "Sachsen", "Brandenburg"]

# ══════════════════════════════════════════════════════════════════════════════
# 1. VEHICLES
# ══════════════════════════════════════════════════════════════════════════════

def generate_vehicles(n: int = 500) -> pd.DataFrame:
    rows = []
    brand_list = list(BRANDS.keys())

    for _ in range(n):
        brand = random.choice(brand_list)
        oem, avg_price, _, _ = BRANDS[brand]
        model    = random.choice(MODELS[brand])
        fuel     = random.choice(FUEL_TYPES[brand])
        variant  = random.choice(["Base", "Comfort", "Sport", "Premium"])
        price    = int(np.random.normal(avg_price, avg_price * 0.08))
        acq_date = rand_date(SIM_START, SIM_START + timedelta(days=600))

        rows.append({
            "vehicle_id"      : str(uuid.uuid4()),
            "vin"             : fake.bothify("WVW###?#?#?######").upper(),
            "brand"           : brand,
            "model"           : model,
            "variant"         : variant,
            "fuel_type"       : fuel,
            "color"           : random.choice(COLORS),
            "purchase_price"  : max(15_000, price),
            "acquisition_date": fmt(acq_date),
            "oem_partner"     : oem,
            "contract_type"   : random.choice(CONTRACT),
        })

    return pd.DataFrame(rows)

# ══════════════════════════════════════════════════════════════════════════════
# 2. FLEET INVENTORY
# ══════════════════════════════════════════════════════════════════════════════

STATUSES = ["in_transit", "in_compound", "with_customer", "in_repair", "remarketed"]

def generate_fleet_inventory(vehicles: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for _, v in vehicles.iterrows():
        status = random.choices(
            STATUSES,
            weights=[0.05, 0.15, 0.50, 0.10, 0.20],
        )[0]

        # is_salable: vehicle may be in compound but unavailable due to technical issues or missing paperwork
        if status == "in_compound":
            is_salable = random.choices([True, False], weights=[0.80, 0.20])[0]
        elif status == "with_customer":
            is_salable = False
        elif status == "remarketed":
            is_salable = False
        else:
            is_salable = False

        odometer = random.randint(0, 80_000)
        rows.append({
            "vehicle_id"        : v["vehicle_id"],
            "current_status"    : status,
            "is_salable"        : is_salable,
            "current_location"  : random.choice(DE_REGIONS),
            "odometer_km"       : odometer,
            "last_status_update": fmt(rand_date(SIM_START + timedelta(days=180), SIM_END)),
        })

    return pd.DataFrame(rows)

# ══════════════════════════════════════════════════════════════════════════════
# 3. SUBSCRIPTIONS
# ══════════════════════════════════════════════════════════════════════════════

def generate_subscriptions(vehicles: pd.DataFrame, n: int = 800) -> pd.DataFrame:
    rows = []
    vehicle_ids = vehicles["vehicle_id"].tolist()

    for _ in range(n):
        vehicle_id = random.choice(vehicle_ids)
        brand      = vehicles.loc[vehicles["vehicle_id"] == vehicle_id, "brand"].values[0]
        _, avg_price, _, _ = BRANDS[brand]

        # Monthly fee proportional to vehicle price
        monthly_fee = int(avg_price * random.uniform(0.012, 0.022))
        planned_dur = random.choices([1, 3, 6, 12, 18, 24], weights=[5, 10, 30, 35, 12, 8])[0]

        start = rand_date(SIM_START, SIM_END - timedelta(days=30))
        end   = start + timedelta(days=planned_dur * 30)

        # Some subscriptions are cancelled early
        early_cancel = random.random() < 0.10
        if early_cancel and planned_dur > 1:
            actual_end = start + timedelta(days=random.randint(15, planned_dur * 30 - 10))
            status = "cancelled"
        elif end > SIM_END:
            actual_end = None
            status = "active"
        else:
            actual_end = end
            status = "completed"

        rows.append({
            "subscription_id"        : str(uuid.uuid4()),
            "vehicle_id"             : vehicle_id,
            "customer_id"            : str(uuid.uuid4()),
            "start_date"             : fmt(start),
            "end_date"               : fmt(actual_end),
            "planned_duration_months": planned_dur,
            "monthly_fee"            : monthly_fee,
            "subscription_status"    : status,
        })

    return pd.DataFrame(rows)

# ══════════════════════════════════════════════════════════════════════════════
# 4. DELIVERIES
# ══════════════════════════════════════════════════════════════════════════════

def generate_deliveries(subscriptions: pd.DataFrame) -> pd.DataFrame:
    rows = []
    partners = list(LOGISTICS_PARTNERS.keys())

    for _, sub in subscriptions.iterrows():
        start = datetime.strptime(sub["start_date"], "%Y-%m-%d")

        for delivery_type in ["outbound", "inbound"]:
            if delivery_type == "outbound":
                planned = start - timedelta(days=random.randint(1, 5))
            else:
                if sub["end_date"] is None or (isinstance(sub["end_date"], float)):
                    continue  # aktif abonelik, iade yok
                end = datetime.strptime(sub["end_date"], "%Y-%m-%d")
                planned = end + timedelta(days=random.randint(0, 3))

            partner = random.choice(partners)
            base_cost, delay_prob, avg_delay = LOGISTICS_PARTNERS[partner]

            # Seasonal delay: +20% delay probability in winter months
            month = planned.month
            seasonal_mult = 1.3 if month in [12, 1, 2] else 1.0
            delayed = random.random() < (delay_prob * seasonal_mult)

            delay_days = 0
            if delayed:
                delay_days = max(1, int(np.random.exponential(avg_delay)))

            actual = planned + timedelta(days=delay_days)
            method = random.choices(
                DELIVERY_METHODS,
                weights=[0.70, 0.30],
            )[0]
            # Hub pickup biraz daha ucuz
            cost_mult = 0.75 if method == "hub_pickup" else 1.0
            delivery_cost = int(base_cost * cost_mult * random.uniform(0.9, 1.1))

            rows.append({
                "delivery_id"      : str(uuid.uuid4()),
                "subscription_id"  : sub["subscription_id"],
                "vehicle_id"       : sub["vehicle_id"],
                "delivery_type"    : delivery_type,
                "delivery_method"  : method,
                "planned_date"     : fmt(planned),
                "actual_date"      : fmt(actual),
                "delay_days"       : delay_days,
                "logistics_partner": partner,
                "delivery_cost"    : delivery_cost,
                "region"           : random.choice(DE_REGIONS),
            })

    return pd.DataFrame(rows)

# ══════════════════════════════════════════════════════════════════════════════
# 5. DAMAGES
# ══════════════════════════════════════════════════════════════════════════════

def generate_damages(subscriptions: pd.DataFrame, vehicles: pd.DataFrame) -> pd.DataFrame:
    rows = []
    vehicle_brand = vehicles.set_index("vehicle_id")["brand"].to_dict()

    for _, sub in subscriptions.iterrows():
        start  = datetime.strptime(sub["start_date"], "%Y-%m-%d")
        end_str = sub["end_date"]
        end    = datetime.strptime(end_str, "%Y-%m-%d") if (end_str and isinstance(end_str, str)) else SIM_END

        brand  = vehicle_brand.get(sub["vehicle_id"], "Volkswagen")
        _, _, dmg_mult, repair_mult = BRANDS[brand]

        # Average damages per subscription varies by brand
        avg_damages  = 1.5 * dmg_mult
        n_damages    = np.random.poisson(avg_damages)

        for _ in range(n_damages):
            reported = rand_date(start, end)

            # Damage severity increases in winter months
            month = reported.month
            if month in [12, 1, 2]:
                severity = random.choices(SEVERITIES, weights=[0.35, 0.40, 0.25])[0]
            else:
                severity = random.choices(SEVERITIES, weights=[0.50, 0.35, 0.15])[0]

            damage_type = random.choice(DAMAGE_TYPES)
            if damage_type == "total_loss":
                severity = "major"

            # Repair cost based on brand and severity
            base_repair = {"minor": 400, "moderate": 1_800, "major": 6_500}[severity]
            repair_cost = int(base_repair * repair_mult * random.uniform(0.8, 1.3))

            repair_days = {
                "minor"   : random.randint(1, 5),
                "moderate": random.randint(4, 14),
                "major"   : random.randint(10, 45),
            }[severity]

            repair_start = reported + timedelta(days=random.randint(1, 7))
            repair_end   = repair_start + timedelta(days=repair_days)

            # Major damages are usually claimed through insurance, minor ones are self-insured
            insurance_prob = {"minor": 0.15, "moderate": 0.55, "major": 0.90}[severity]
            insurance_claimed = random.random() < insurance_prob

            rows.append({
                "damage_id"         : str(uuid.uuid4()),
                "vehicle_id"        : sub["vehicle_id"],
                "subscription_id"   : sub["subscription_id"],
                "reported_date"     : fmt(reported),
                "damage_type"       : damage_type,
                "severity"          : severity,
                "repair_cost"       : repair_cost,
                "repair_start_date" : fmt(repair_start),
                "repair_end_date"   : fmt(repair_end),
                "repair_days"       : repair_days,
                "at_fault"          : random.choices(AT_FAULT, weights=[0.55, 0.30, 0.15])[0],
                "insurance_claimed" : insurance_claimed,
            })

    return pd.DataFrame(rows)

# ══════════════════════════════════════════════════════════════════════════════
# 6. MAINTENANCE
# ══════════════════════════════════════════════════════════════════════════════

MAINTENANCE_INTERVALS = {
    # type: (km_interval, day_interval, base_cost, next_due_km_add)
    "oil_change"    : (10_000, 365,  80,  10_000),
    "tyre_rotation" : (15_000, 180, 120,  15_000),
    "tuv_inspection": (None,   730, 200,  None),
    "seasonal_tyre" : (None,   180,  90,  None),
    "brake_service" : (40_000, 730, 350,  40_000),
    "air_filter"    : (20_000, 365,  60,  20_000),
}

def generate_maintenance(vehicles: pd.DataFrame, damages: pd.DataFrame) -> pd.DataFrame:
    rows = []
    damage_vehicle_map = damages.groupby("vehicle_id")["damage_id"].apply(list).to_dict()

    for _, v in vehicles.iterrows():
        vid      = v["vehicle_id"]
        acq_date = datetime.strptime(v["acquisition_date"], "%Y-%m-%d")
        current_km = 0

        # Generate periodic maintenance history per vehicle
        for mtype, (km_int, day_int, base_cost, next_km) in MAINTENANCE_INTERVALS.items():
            sched = acq_date + timedelta(days=random.randint(30, 90))

            while sched < SIM_END:
                completed = sched + timedelta(days=random.randint(0, 7))
                mileage   = current_km + random.randint(500, 3_000)
                current_km = mileage

                cost = int(base_cost * random.uniform(0.85, 1.20))

                # next_due_date & next_due_km
                next_date = completed + timedelta(days=day_int)
                next_km_val = (mileage + next_km) if next_km else None

                rows.append({
                    "maintenance_id"  : str(uuid.uuid4()),
                    "vehicle_id"      : vid,
                    "damage_id"       : None,   # preventive maintenance, independent from damage events
                    "maintenance_type": mtype,
                    "scheduled_date"  : fmt(sched),
                    "completed_date"  : fmt(completed),
                    "cost"            : cost,
                    "service_partner" : random.choice(SERVICE_PARTNERS),
                    "mileage_at_service": mileage,
                    "next_due_date"   : fmt(next_date),
                    "next_due_km"     : next_km_val,
                })

                sched = sched + timedelta(days=day_int)

        # Damage-related maintenance records
        for dmg_id in damage_vehicle_map.get(vid, []):
            dmg_row = damages[damages["damage_id"] == dmg_id].iloc[0]
            repair_end = dmg_row["repair_end_date"]
            if repair_end is None:
                continue
            repair_end_dt = datetime.strptime(repair_end, "%Y-%m-%d")

            rows.append({
                "maintenance_id"    : str(uuid.uuid4()),
                "vehicle_id"        : vid,
                "damage_id"         : dmg_id,
                "maintenance_type"  : random.choice(["brake_service", "oil_change", "tyre_rotation"]),
                "scheduled_date"    : fmt(repair_end_dt),
                "completed_date"    : fmt(repair_end_dt + timedelta(days=random.randint(0, 3))),
                "cost"              : int(random.uniform(50, 250)),
                "service_partner"   : random.choice(SERVICE_PARTNERS),
                "mileage_at_service": random.randint(5_000, 80_000),
                "next_due_date"     : fmt(repair_end_dt + timedelta(days=365)),
                "next_due_km"       : None,
            })

    return pd.DataFrame(rows)

# ══════════════════════════════════════════════════════════════════════════════
# 7. REMARKETING
# ══════════════════════════════════════════════════════════════════════════════

def generate_remarketing(vehicles: pd.DataFrame, fleet: pd.DataFrame,
                         subscriptions: pd.DataFrame) -> pd.DataFrame:
    rows = []
    remarketed_ids = fleet[fleet["current_status"] == "remarketed"]["vehicle_id"].tolist()

    sub_end_map = (
        subscriptions[subscriptions["end_date"].notna()]
        .sort_values("end_date")
        .groupby("vehicle_id")["end_date"]
        .last()
        .to_dict()
    )

    vehicle_map = vehicles.set_index("vehicle_id")

    for vid in remarketed_ids:
        if vid not in vehicle_map.index:
            continue

        v = vehicle_map.loc[vid]
        _, avg_price, _, _ = BRANDS[v["brand"]]

        last_end_str = sub_end_map.get(vid)
        if last_end_str:
            exit_date = datetime.strptime(last_end_str, "%Y-%m-%d") + timedelta(days=random.randint(5, 30))
        else:
            exit_date = rand_date(SIM_START + timedelta(days=365), SIM_END)

        exit_mileage = random.randint(15_000, 90_000)

        # Book value: simple linear depreciation (3 years)
        years_old = max(0.5, (exit_date - SIM_START).days / 365)
        depreciation_rate = min(0.70, years_old * 0.18)
        book_value = int(v["purchase_price"] * (1 - depreciation_rate))

        # Sale price varies by channel
        channel = random.choices(SALE_CHANNELS, weights=[0.40, 0.40, 0.20])[0]
        channel_mult = {
            "auction"   : random.uniform(0.82, 0.95),
            "dealer"    : random.uniform(0.90, 1.02),
            "b2b_fleet" : random.uniform(0.88, 0.98),
        }[channel]

        sale_price = int(book_value * channel_mult)
        residual_value_gap = sale_price - book_value  # positive = above book value expectation

        days_to_sell = {
            "auction"   : random.randint(3, 14),
            "dealer"    : random.randint(7, 45),
            "b2b_fleet" : random.randint(5, 21),
        }[channel]

        rows.append({
            "vehicle_id"          : vid,
            "exit_date"           : fmt(exit_date),
            "exit_mileage"        : exit_mileage,
            "book_value"          : book_value,
            "sale_price"          : sale_price,
            "residual_value_gap"  : residual_value_gap,
            "sale_channel"        : channel,
            "days_to_sell"        : days_to_sell,
        })

    return pd.DataFrame(rows)

# ══════════════════════════════════════════════════════════════════════════════
# MAIN
# ══════════════════════════════════════════════════════════════════════════════

def main():
    print("🚗  Vehicle Lifecycle Analytics — Data Generator")
    print("=" * 48)

    print("  [1/7] Generating vehicles...")
    vehicles = generate_vehicles(500)
    vehicles.to_csv(f"{OUTPUT_DIR}/vehicles.csv", index=False)
    print(f"        → {len(vehicles):,} rows")

    print("  [2/7] Generating fleet_inventory...")
    fleet = generate_fleet_inventory(vehicles)
    fleet.to_csv(f"{OUTPUT_DIR}/fleet_inventory.csv", index=False)
    print(f"        → {len(fleet):,} rows")

    print("  [3/7] Generating subscriptions...")
    subscriptions = generate_subscriptions(vehicles, n=800)
    subscriptions.to_csv(f"{OUTPUT_DIR}/subscriptions.csv", index=False)
    print(f"        → {len(subscriptions):,} rows")

    print("  [4/7] Generating deliveries...")
    deliveries = generate_deliveries(subscriptions)
    deliveries.to_csv(f"{OUTPUT_DIR}/deliveries.csv", index=False)
    print(f"        → {len(deliveries):,} rows")

    print("  [5/7] Generating damages...")
    damages = generate_damages(subscriptions, vehicles)
    damages.to_csv(f"{OUTPUT_DIR}/damages.csv", index=False)
    print(f"        → {len(damages):,} rows")

    print("  [6/7] Generating maintenance...")
    maintenance = generate_maintenance(vehicles, damages)
    maintenance.to_csv(f"{OUTPUT_DIR}/maintenance.csv", index=False)
    print(f"        → {len(maintenance):,} rows")

    print("  [7/7] Generating remarketing...")
    remarketing = generate_remarketing(vehicles, fleet, subscriptions)
    remarketing.to_csv(f"{OUTPUT_DIR}/remarketing.csv", index=False)
    print(f"        → {len(remarketing):,} rows")

    # ── Summary report ────────────────────────────────────────────────────────
    total = (len(vehicles) + len(fleet) + len(subscriptions) +
             len(deliveries) + len(damages) + len(maintenance) + len(remarketing))

    print()
    print("=" * 48)
    print(f"  ✅  Done! {total:,} total rows → /seeds/")
    print()
    print("  Quick stats:")
    print(f"    Avg monthly fee    : €{subscriptions['monthly_fee'].mean():,.0f}")
    print(f"    Delayed deliveries : {(deliveries['delay_days'] > 0).sum():,} "
          f"({(deliveries['delay_days'] > 0).mean()*100:.1f}%)")
    print(f"    Total repair cost  : €{damages['repair_cost'].sum():,.0f}")
    print(f"    Insurance claimed  : {damages['insurance_claimed'].sum():,} "
          f"({damages['insurance_claimed'].mean()*100:.1f}%)")
    print(f"    Avg residual gap   : €{remarketing['residual_value_gap'].mean():,.0f}")

if __name__ == "__main__":
    main()
