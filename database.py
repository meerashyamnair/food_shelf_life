import os
import datetime
from sqlalchemy import create_engine, Column, Integer, String, Float, Boolean, DateTime, ForeignKey, Text
from sqlalchemy.orm import declarative_base, sessionmaker, relationship

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "freshsense.db")
DATABASE_URL = f"sqlite:///{DB_PATH}"

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, nullable=False)
    role = Column(String(20), default="household") # household, retail, admin
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

class Product(Base):
    __tablename__ = "products"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    category = Column(String(50), nullable=False)
    default_shelf_life_days = Column(Float, nullable=False)
    optimal_temp = Column(Float, nullable=False)
    optimal_humidity = Column(Float, nullable=False)
    optimal_ph = Column(Float, nullable=False)
    microbial_baseline = Column(Float, nullable=False)
    storage_advice = Column(Text, nullable=True)

class InventoryItem(Base):
    __tablename__ = "inventory_items"
    id = Column(Integer, primary_key=True, index=True)
    batch_code = Column(String(50), nullable=False, index=True)
    product_name = Column(String(100), nullable=False)
    food_category = Column(String(50), nullable=False)
    quantity_kg = Column(Float, default=1.0)
    storage_location = Column(String(50), default="Refrigerator") # Refrigerator, Counter, Pantry, Freezer
    packaging_type = Column(String(50), default="Sealed Plastic") # Vacuum, Sealed Plastic, Open Container, Paper/Cardboard
    is_opened = Column(Boolean, default=False)
    date_added = Column(DateTime, default=datetime.datetime.utcnow)
    opened_date = Column(DateTime, nullable=True)
    initial_freshness_score = Column(Float, default=9.0) # 1 to 10
    current_temp = Column(Float, default=4.0)
    current_humidity = Column(Float, default=80.0)
    temp_excursion_hours = Column(Float, default=0.0)
    temp_variance = Column(Float, default=0.5)
    
    predicted_remaining_days = Column(Float, nullable=True)
    prediction_min_days = Column(Float, nullable=True)
    prediction_max_days = Column(Float, nullable=True)
    confidence_score = Column(Float, nullable=True)
    risk_level = Column(String(20), default="Low") # Low, Medium, High, Critical
    last_updated = Column(DateTime, default=datetime.datetime.utcnow)

class StorageReading(Base):
    __tablename__ = "storage_readings"
    id = Column(Integer, primary_key=True, index=True)
    item_id = Column(Integer, ForeignKey("inventory_items.id"), nullable=True)
    device_id = Column(String(50), default="ESP32_DEV_01")
    temperature = Column(Float, nullable=False)
    humidity = Column(Float, nullable=False)
    gas_ppm = Column(Float, default=150.0)
    timestamp = Column(DateTime, default=datetime.datetime.utcnow)
    is_simulated = Column(Boolean, default=True)

class PredictionHistory(Base):
    __tablename__ = "prediction_history"
    id = Column(Integer, primary_key=True, index=True)
    item_id = Column(Integer, ForeignKey("inventory_items.id"), nullable=False)
    predicted_days = Column(Float, nullable=False)
    min_days = Column(Float, nullable=False)
    max_days = Column(Float, nullable=False)
    confidence_score = Column(Float, nullable=False)
    risk_level = Column(String(20), nullable=False)
    shap_values_json = Column(Text, nullable=True)
    trigger_event = Column(String(100), default="Manual Prediction")
    timestamp = Column(DateTime, default=datetime.datetime.utcnow)

class Alert(Base):
    __tablename__ = "alerts"
    id = Column(Integer, primary_key=True, index=True)
    item_id = Column(Integer, ForeignKey("inventory_items.id"), nullable=True)
    alert_type = Column(String(50), nullable=False) # Excursion, Approaching Expiry, High Risk, Spoilage
    message = Column(Text, nullable=False)
    severity = Column(String(20), default="Warning") # Info, Warning, Error, Critical
    is_read = Column(Boolean, default=False)
    timestamp = Column(DateTime, default=datetime.datetime.utcnow)

class WasteRecord(Base):
    __tablename__ = "waste_records"
    id = Column(Integer, primary_key=True, index=True)
    item_id = Column(Integer, ForeignKey("inventory_items.id"), nullable=True)
    product_name = Column(String(100), nullable=False)
    food_category = Column(String(50), nullable=False)
    quantity_kg = Column(Float, nullable=False)
    cost_estimated_usd = Column(Float, default=0.0)
    waste_reason = Column(String(100), default="Spoiled / Unsafe")
    status = Column(String(20), default="Discarded") # Discarded, Consumed In Time
    timestamp = Column(DateTime, default=datetime.datetime.utcnow)

class FoodImage(Base):
    __tablename__ = "food_images"
    id = Column(Integer, primary_key=True, index=True)
    item_id = Column(Integer, ForeignKey("inventory_items.id"), nullable=True)
    image_filename = Column(String(255), nullable=False)
    visual_freshness_score = Column(Float, nullable=False) # 0 to 100
    spoilage_cues_detected = Column(String(255), nullable=True)
    timestamp = Column(DateTime, default=datetime.datetime.utcnow)

class ModelVersion(Base):
    __tablename__ = "model_versions"
    id = Column(Integer, primary_key=True, index=True)
    model_name = Column(String(50), nullable=False)
    mae = Column(Float, nullable=False)
    rmse = Column(Float, nullable=False)
    r2_score = Column(Float, nullable=False)
    trained_at = Column(DateTime, default=datetime.datetime.utcnow)
    is_active = Column(Boolean, default=True)

def init_db():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    # Populate default catalog products if empty
    if db.query(Product).count() == 0:
        default_products = [
            Product(name="Fresh Milk", category="🥛 Milk", default_shelf_life_days=7.0, optimal_temp=4.0, optimal_humidity=85.0, optimal_ph=6.5, microbial_baseline=2000.0, storage_advice="Keep refrigerated at 4°C or below."),
            Product(name="Cheddar Cheese", category="🧀 Dairy", default_shelf_life_days=30.0, optimal_temp=4.0, optimal_humidity=80.0, optimal_ph=6.5, microbial_baseline=2000.0, storage_advice="Wrap securely to prevent drying out."),
            Product(name="Fresh Apples", category="🍎 Fruit", default_shelf_life_days=21.0, optimal_temp=12.0, optimal_humidity=90.0, optimal_ph=4.0, microbial_baseline=1000.0, storage_advice="Store in crisp drawer or cool room."),
            Product(name="Fresh Spinach", category="🥦 Vegetables", default_shelf_life_days=7.0, optimal_temp=4.0, optimal_humidity=95.0, optimal_ph=6.0, microbial_baseline=1500.0, storage_advice="Keep dry and refrigerated."),
            Product(name="Raw Chicken Breast", category="🍖 Meat", default_shelf_life_days=5.0, optimal_temp=2.0, optimal_humidity=85.0, optimal_ph=5.5, microbial_baseline=3000.0, storage_advice="Store at 0-2°C on bottom shelf."),
            Product(name="Fresh Salmon Fillet", category="🐟 Fish", default_shelf_life_days=3.0, optimal_temp=1.0, optimal_humidity=90.0, optimal_ph=6.0, microbial_baseline=2500.0, storage_advice="Keep packed in ice or 1°C fridge."),
            Product(name="Farm Eggs", category="🥚 Eggs", default_shelf_life_days=28.0, optimal_temp=7.0, optimal_humidity=75.0, optimal_ph=7.0, microbial_baseline=1000.0, storage_advice="Store in main fridge compartment."),
            Product(name="Artisan Bread", category="🥖 Bakery", default_shelf_life_days=6.0, optimal_temp=20.0, optimal_humidity=55.0, optimal_ph=5.5, microbial_baseline=1500.0, storage_advice="Store in bread box, avoid moisture."),
            Product(name="Pre-packed Salad", category="🥗 Salad / Ready-to-eat", default_shelf_life_days=5.0, optimal_temp=4.0, optimal_humidity=80.0, optimal_ph=5.5, microbial_baseline=2000.0, storage_advice="Consume quickly after opening."),
            Product(name="Canned Tomato Soup", category="🥫 Canned Foods", default_shelf_life_days=365.0, optimal_temp=22.0, optimal_humidity=60.0, optimal_ph=4.5, microbial_baseline=1000.0, storage_advice="Store in cool pantry away from heat.")
        ]
        db.add_all(default_products)
        db.commit()
    
    # Populate initial sample inventory items if empty
    if db.query(InventoryItem).count() == 0:
        sample_items = [
            InventoryItem(
                batch_code="MILK-2026-001",
                product_name="Fresh Milk",
                food_category="🥛 Milk",
                quantity_kg=1.5,
                storage_location="Refrigerator",
                packaging_type="Sealed Plastic",
                is_opened=False,
                initial_freshness_score=9.5,
                current_temp=4.0,
                current_humidity=85.0,
                temp_excursion_hours=0.0,
                predicted_remaining_days=6.8,
                prediction_min_days=6.0,
                prediction_max_days=7.5,
                confidence_score=92.0,
                risk_level="Low"
            ),
            InventoryItem(
                batch_code="CHICKEN-2026-004",
                product_name="Raw Chicken Breast",
                food_category="🍖 Meat",
                quantity_kg=0.8,
                storage_location="Refrigerator",
                packaging_type="Sealed Plastic",
                is_opened=True,
                opened_date=datetime.datetime.utcnow() - datetime.timedelta(days=1),
                initial_freshness_score=8.5,
                current_temp=5.5,
                current_humidity=88.0,
                temp_excursion_hours=1.5,
                predicted_remaining_days=2.1,
                prediction_min_days=1.5,
                prediction_max_days=2.7,
                confidence_score=84.0,
                risk_level="High"
            ),
            InventoryItem(
                batch_code="SALAD-2026-012",
                product_name="Pre-packed Salad",
                food_category="🥗 Salad / Ready-to-eat",
                quantity_kg=0.4,
                storage_location="Refrigerator",
                packaging_type="Open Container",
                is_opened=True,
                opened_date=datetime.datetime.utcnow() - datetime.timedelta(days=2),
                initial_freshness_score=7.0,
                current_temp=6.0,
                current_humidity=82.0,
                temp_excursion_hours=2.0,
                predicted_remaining_days=1.2,
                prediction_min_days=0.8,
                prediction_max_days=1.6,
                confidence_score=79.0,
                risk_level="High"
            ),
            InventoryItem(
                batch_code="APPLES-2026-009",
                product_name="Fresh Apples",
                food_category="🍎 Fruit",
                quantity_kg=2.0,
                storage_location="Pantry",
                packaging_type="Paper/Cardboard",
                is_opened=False,
                initial_freshness_score=9.0,
                current_temp=18.0,
                current_humidity=65.0,
                temp_excursion_hours=0.0,
                predicted_remaining_days=14.5,
                prediction_min_days=13.0,
                prediction_max_days=16.0,
                confidence_score=90.0,
                risk_level="Low"
            ),
        ]
        db.add_all(sample_items)
        db.commit()
    db.close()

if __name__ == "__main__":
    init_db()
    print("Database initialized successfully!")
