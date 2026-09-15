import datetime
from database import SessionLocal, InventoryItem, WasteRecord, Alert
from prediction_engine import get_prediction_engine

class InventoryService:
    def __init__(self):
        self.engine = get_prediction_engine()

    def get_fefo_sorted_inventory(self):
        """Returns inventory items sorted by FEFO (First Expired, First Out)"""
        db = SessionLocal()
        items = db.query(InventoryItem).order_by(InventoryItem.predicted_remaining_days.asc()).all()
        result = []
        for item in items:
            result.append({
                "id": item.id,
                "batch_code": item.batch_code,
                "product_name": item.product_name,
                "category": item.food_category,
                "quantity_kg": item.quantity_kg,
                "location": item.storage_location,
                "packaging": item.packaging_type,
                "is_opened": item.is_opened,
                "opened_date": item.opened_date.strftime("%Y-%m-%d") if item.opened_date else "Unopened",
                "current_temp": item.current_temp,
                "current_humidity": item.current_humidity,
                "excursion_hours": item.temp_excursion_hours,
                "predicted_days": item.predicted_remaining_days,
                "range": f"{item.prediction_min_days} – {item.prediction_max_days} days",
                "confidence": item.confidence_score,
                "risk_level": item.risk_level,
                "date_added": item.date_added.strftime("%Y-%m-%d")
            })
        db.close()
        return result

    def add_item(self, product_name, category, quantity_kg, storage_location, packaging_type, initial_freshness=9.0, current_temp=4.0, current_humidity=85.0):
        db = SessionLocal()
        batch_code = f"{product_name.upper()[:4]}-{datetime.datetime.utcnow().strftime('%Y%m%d%H%M%S')}"

        # Calculate initial prediction
        pred = self.engine.predict(
            food_category=category,
            temperature=current_temp,
            humidity=current_humidity,
            ph=6.5,
            microbial_count=2000,
            storage_days=0,
            packaging_type=packaging_type,
            is_opened=False,
            temp_excursion_hours=0.0,
            initial_freshness=initial_freshness
        )

        new_item = InventoryItem(
            batch_code=batch_code,
            product_name=product_name,
            food_category=category,
            quantity_kg=quantity_kg,
            storage_location=storage_location,
            packaging_type=packaging_type,
            is_opened=False,
            initial_freshness_score=initial_freshness,
            current_temp=current_temp,
            current_humidity=current_humidity,
            predicted_remaining_days=pred["predicted_remaining_days"],
            prediction_min_days=pred["min_days"],
            prediction_max_days=pred["max_days"],
            confidence_score=pred["confidence_score"],
            risk_level=pred["risk_level"]
        )

        db.add(new_item)
        db.commit()
        item_id = new_item.id
        db.close()
        return item_id, batch_code, pred

    def toggle_package_opened(self, item_id):
        db = SessionLocal()
        item = db.query(InventoryItem).filter(InventoryItem.id == item_id).first()
        if not item:
            db.close()
            return None

        item.is_opened = True
        item.opened_date = datetime.datetime.utcnow()

        # Recalculate shelf life prediction
        pred = self.engine.predict(
            food_category=item.food_category,
            temperature=item.current_temp,
            humidity=item.current_humidity,
            ph=6.5,
            microbial_count=2500,
            storage_days=1,
            packaging_type=item.packaging_type,
            is_opened=True,
            temp_excursion_hours=item.temp_excursion_hours,
            initial_freshness=item.initial_freshness_score
        )

        old_days = item.predicted_remaining_days
        item.predicted_remaining_days = pred["predicted_remaining_days"]
        item.prediction_min_days = pred["min_days"]
        item.prediction_max_days = pred["max_days"]
        item.confidence_score = pred["confidence_score"]
        item.risk_level = pred["risk_level"]
        item.last_updated = datetime.datetime.utcnow()

        # Log alert
        alert_msg = f"🔓 Packaging Opened Alert: '{item.product_name}' was opened. Predicted shelf life reduced from {old_days} to {pred['predicted_remaining_days']} days."
        alert = Alert(item_id=item.id, alert_type="Package Opened", message=alert_msg, severity="Info")
        db.add(alert)
        db.commit()
        db.close()
        return pred

    def record_waste(self, item_id, waste_reason="Spoiled / Unsafe", cost_per_kg=5.0):
        db = SessionLocal()
        item = db.query(InventoryItem).filter(InventoryItem.id == item_id).first()
        if not item:
            db.close()
            return None

        cost_est = round(item.quantity_kg * cost_per_kg, 2)
        waste = WasteRecord(
            item_id=item.id,
            product_name=item.product_name,
            food_category=item.food_category,
            quantity_kg=item.quantity_kg,
            cost_estimated_usd=cost_est,
            waste_reason=waste_reason,
            status="Discarded" if "Spoiled" in waste_reason else "Consumed In Time"
        )
        db.add(waste)
        db.delete(item)
        db.commit()
        db.close()
        return cost_est

    def get_inventory_recipes(self):
        """Provides smart recipe recommendations prioritizing items nearing expiry"""
        fefo_items = self.get_fefo_sorted_inventory()
        urgent_items = [item for item in fefo_items if item["predicted_days"] <= 4.0]

        recipes = [
            {
                "title": "🥣 Creamy Vegetable & Chicken Stew",
                "target_categories": ["🥛 Milk", "🍖 Meat", "🥦 Vegetables"],
                "prep_time": "25 mins",
                "waste_reduction_impact": "High (Uses dairy, meat & veg near expiry)",
                "ingredients": "Chicken breast, Milk, Spinach, Garlic, Butter, Seasonings.",
                "instructions": "Sauté diced chicken and spinach, stir in fresh milk and simmer gently until thickened."
            },
            {
                "title": "🥗 Fresh Garden Cobb Salad",
                "target_categories": ["🥗 Salad / Ready-to-eat", "🥚 Eggs", "🧀 Dairy"],
                "prep_time": "15 mins",
                "waste_reduction_impact": "Medium (Uses ready salad greens & farm eggs)",
                "ingredients": "Pre-packed salad, hard-boiled eggs, cheese cubes, olive oil, lemon.",
                "instructions": "Toss greens with sliced eggs and cheese dressing for a quick nutrient-dense lunch."
            },
            {
                "title": "🍎 Cinnamon Baked Fruit Crisp",
                "target_categories": ["🍎 Fruit", "🥖 Bakery"],
                "prep_time": "20 mins",
                "waste_reduction_impact": "High (Transforms soft fruits & breadcrumbs)",
                "ingredients": "Apples, stale breadcrumbs, cinnamon, honey, butter.",
                "instructions": "Slice apples, top with buttered breadcrumbs and cinnamon, bake at 180°C for 20 minutes."
            }
        ]
        return recipes, urgent_items

_inventory_instance = None
def get_inventory_service():
    global _inventory_instance
    if _inventory_instance is None:
        _inventory_instance = InventoryService()
    return _inventory_instance
