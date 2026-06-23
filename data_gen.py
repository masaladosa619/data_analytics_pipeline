import pandas as pd
import numpy as np
from faker import Faker
from datetime import datetime, timedelta
import random

fake = Faker()
np.random.seed(42)
random.seed(42)

NUM_ORDERS = 2500

products = [
    ("iPhone 15 Pro", "Electronics"), ("Samsung Galaxy S24", "Electronics"),
    ("MacBook Air M3", "Electronics"), ("Sony WH-1000XM5", "Electronics"),
    ("AirPods Pro 2", "Electronics"), ("Dell XPS 15", "Electronics"),
    ("iPad Air", "Electronics"), ("Pixel 8", "Electronics"),
    ("Levi's 501 Jeans", "Clothing"), ("Nike Air Max", "Clothing"),
    ("Adidas Ultraboost", "Clothing"), ("North Face Jacket", "Clothing"),
    ("H&M Cotton Tee", "Clothing"), ("Zara Blazer", "Clothing"),
    ("Patagonia Vest", "Clothing"), ("Uniqlo Sweater", "Clothing"),
    ("KitchenAid Stand Mixer", "Home"), ("Dyson V15 Vacuum", "Home"),
    ("Instant Pot Duo", "Home"), ("Nespresso Vertuo", "Home"),
    ("Le Creuset Dutch Oven", "Home"), ("Vitamix Blender", "Home"),
    ("Sonicare Toothbrush", "Home"), ("Philips Hue Lights", "Home"),
    ("The Alchemist", "Books"), ("Atomic Habits", "Books"),
    ("Project Hail Mary", "Books"), ("Tomorrow 3.0", "Books"),
    ("Dune Paperback", "Books"), ("Sapiens", "Books"),
    ("Yoga Mat Pro", "Sports"), ("Bowflex Dumbbells", "Sports"),
    ("Peloton Tread", "Sports"), ("Yeti Rambler", "Sports"),
    ("Coleman Camp Stove", "Sports"), ("Garmin Forerunner", "Sports"),
]

regions = ["Northeast", "Southeast", "Midwest", "Southwest", "West"]
payment_methods = ["Credit Card", "Debit Card", "PayPal", "Apple Pay"]

# Regional weighting — West and Northeast get more orders
region_weights = [0.25, 0.18, 0.20, 0.15, 0.22]

# Category seasonality boost by month (index 0 = Jan)
# Electronics peaks Nov-Dec, Clothing has spring/fall peaks, etc.
category_seasonality = {
    "Electronics": [0.8, 0.8, 0.9, 0.9, 1.0, 1.0, 1.0, 1.1, 1.1, 1.2, 1.5, 1.8],
    "Clothing":    [0.7, 0.8, 1.2, 1.3, 1.2, 1.0, 0.8, 0.9, 1.3, 1.4, 1.2, 1.0],
    "Home":        [0.9, 0.9, 1.0, 1.0, 1.1, 1.0, 1.0, 1.0, 1.1, 1.1, 1.2, 1.3],
    "Books":       [1.2, 1.0, 1.0, 1.0, 1.0, 0.9, 0.9, 1.0, 1.1, 1.1, 1.1, 1.3],
    "Sports":      [0.6, 0.6, 1.0, 1.2, 1.4, 1.5, 1.4, 1.3, 1.1, 1.0, 0.8, 0.7],
}

# Weekend multiplier (higher orders on Sat/Sun)
weekend_boost = 1.4

start_date = datetime(2024, 1, 1)
end_date = datetime(2025, 6, 30)
date_range = (end_date - start_date).days

rows = []
for _ in range(NUM_ORDERS):
    product_name, category = random.choice(products)

    # Pick a region with weighting
    region = random.choices(regions, weights=region_weights)[0]

    # Generate a date
    order_date = start_date + timedelta(days=random.randint(0, date_range))

    # Apply seasonality multiplier
    month_idx = order_date.month - 1
    seasonal_factor = category_seasonality[category][month_idx]

    # Weekend boost
    is_wknd = order_date.weekday() >= 5

    # Discount is more common during peak seasons and weekends
    discount_chance = 0.15 * seasonal_factor * (weekend_boost if is_wknd else 1.0)
    if np.random.random() < min(discount_chance, 0.5):
        discount = round(random.choice([0.05, 0.10, 0.15, 0.20, 0.25, 0.30]), 2)
    else:
        discount = 0.0

    # Quantity tends to be 1-3, occasionally more
    qty_weights = [0.5, 0.3, 0.12, 0.05, 0.03]
    quantity = random.choices([1, 2, 3, 4, 5], weights=qty_weights)[0]

    # Unit price by category range
    price_ranges = {
        "Electronics": (99, 2200),
        "Clothing":    (25, 350),
        "Home":        (40, 600),
        "Books":       (10, 35),
        "Sports":      (15, 3000),
    }
    low, high = price_ranges[category]
    unit_price = round(random.uniform(low, high), 2)

    rows.append({
        "customer_id": fake.uuid4()[:8],
        "customer_name": fake.name(),
        "product_name": product_name,
        "category": category,
        "quantity": quantity,
        "unit_price": unit_price,
        "discount": discount,
        "order_date": order_date.strftime("%Y-%m-%d"),
        "region": region,
        "payment_method": random.choice(payment_methods),
    })

df = pd.DataFrame(rows)

# Add a few nulls to simulate real data
null_mask = df.sample(frac=0.01).index
df.loc[null_mask, "discount"] = None

# Add one duplicate row
dup_row = df.iloc[0].to_dict()
df = pd.concat([df, pd.DataFrame([dup_row])], ignore_index=True)

# Shuffle
df = df.sample(frac=1, random_state=42).reset_index(drop=True)

df.to_csv("raw_sales.csv", index=False)
print(f"Generated {len(df)} rows → raw_sales.csv")
print(f"Nulls per column:\n{df.isnull().sum()}")