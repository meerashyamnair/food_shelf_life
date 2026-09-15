import numpy as np
import pandas as pd
import random
import os

def generate_enhanced_food_dataset(num_samples=600, seed=42):
    np.random.seed(seed)
    random.seed(seed)

    categories = [
        "🥛 Milk", "🧀 Dairy", "🍎 Fruit", "🥦 Vegetables", 
        "🍖 Meat", "🐟 Fish", "🥚 Eggs", "🥖 Bakery", 
        "🥗 Salad / Ready-to-eat", "🥫 Canned Foods"
    ]

    base_shelf_life = {
        "🥛 Milk": 7.0, "🧀 Dairy": 30.0, "🍎 Fruit": 21.0, "🥦 Vegetables": 7.0,
        "🍖 Meat": 5.0, "🐟 Fish": 3.0, "🥚 Eggs": 28.0, "🥖 Bakery": 6.0,
        "🥗 Salad / Ready-to-eat": 5.0, "🥫 Canned Foods": 365.0
    }

    optimal_temps = {
        "🥛 Milk": 4.0, "🧀 Dairy": 4.0, "🍎 Fruit": 12.0, "🥦 Vegetables": 4.0,
        "🍖 Meat": 2.0, "🐟 Fish": 1.0, "🥚 Eggs": 7.0, "🥖 Bakery": 20.0,
        "🥗 Salad / Ready-to-eat": 4.0, "🥫 Canned Foods": 22.0
    }

    packaging_types = ["Vacuum", "Sealed Plastic", "Open Container", "Paper/Cardboard"]
    packaging_decay_factors = {
        "Vacuum": 0.85,          # Slows spoilage
        "Sealed Plastic": 1.0,   # Baseline
        "Paper/Cardboard": 1.15, # Faster spoilage
        "Open Container": 1.4    # Rapid degradation
    }

    data = []

    for _ in range(num_samples):
        cat = random.choice(categories)
        base_life = base_shelf_life[cat]
        opt_temp = optimal_temps[cat]

        # Generate realistic features
        temp = float(np.round(np.random.uniform(max(0, opt_temp - 4), opt_temp + 15), 1))
        humidity = float(np.round(np.random.uniform(45.0, 98.0), 1))
        
        # pH centered near food category norms
        ph_center = 6.5 if "Milk" in cat or "Dairy" in cat else (4.0 if "Fruit" in cat else 6.0)
        ph = float(np.round(np.random.normal(ph_center, 0.4), 2))
        ph = float(np.clip(ph, 3.0, 8.5))

        microbial = float(np.round(np.random.exponential(scale=2500) + 500, 0))
        microbial = float(np.clip(microbial, 500, 20000))

        storage_days = float(np.random.randint(0, min(15, int(base_life))))
        packaging = random.choice(packaging_types)
        is_opened = int(random.choice([0, 1]))
        
        # Temp excursions and variance
        temp_diff = max(0, temp - opt_temp)
        temp_excursion_hours = float(np.round(np.random.exponential(scale=temp_diff + 0.1), 1))
        temp_excursion_hours = float(np.clip(temp_excursion_hours, 0.0, 48.0))
        
        temp_variance = float(np.round(np.random.uniform(0.1, 4.5), 2))
        initial_freshness = float(np.round(np.random.uniform(6.5, 10.0), 1))

        # --- Scientific Spoilage Physics Formula ---
        # Q10 temperature effect: spoilage rate doubles every 10°C rise above optimal
        temp_excess = max(0.0, temp - opt_temp)
        temp_multiplier = 2.0 ** (temp_excess / 8.0)

        # Microbial degradation factor
        microbe_factor = 1.0 + (microbial / 10000.0)

        # Packaging & Opened penalty
        pack_factor = packaging_decay_factors[packaging]
        opened_factor = 1.5 if is_opened == 1 else 1.0

        # Excursion penalty
        excursion_penalty = temp_excursion_hours * 0.15

        # Combined degradation rate multiplier
        degradation_rate = temp_multiplier * microbe_factor * pack_factor * opened_factor
        
        # Effective consumed life
        consumed_effective_days = storage_days * degradation_rate + excursion_penalty + (temp_variance * 0.2)
        
        # Freshness quality scaler
        freshness_scale = initial_freshness / 10.0

        # Remaining shelf life calculation
        remaining_life = (base_life * freshness_scale) - consumed_effective_days
        remaining_life += np.random.normal(0, 0.3) # Add slight realistic measurement noise
        remaining_life = float(np.round(np.clip(remaining_life, 0.0, base_life * 1.2), 2))

        data.append({
            "Food_Category": cat,
            "Temperature": temp,
            "Humidity": humidity,
            "pH": ph,
            "Microbial_Count": microbial,
            "Storage_Days": storage_days,
            "Packaging_Type": packaging,
            "Is_Opened": is_opened,
            "Temp_Excursion_Hours": temp_excursion_hours,
            "Temp_Variance": temp_variance,
            "Initial_Freshness": initial_freshness,
            "Shelf_Life": remaining_life
        })

    df = pd.DataFrame(data)
    csv_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "enhanced_food_data.csv")
    df.to_csv(csv_path, index=False)
    print(f"Dataset generated successfully with {len(df)} rows at '{csv_path}'.")
    return df

if __name__ == "__main__":
    generate_enhanced_food_dataset()
