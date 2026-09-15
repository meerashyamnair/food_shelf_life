import datetime
import random
import numpy as np
from database import SessionLocal, StorageReading, InventoryItem, Alert
from prediction_engine import get_prediction_engine

class IoTService:
    def __init__(self):
        self.engine = get_prediction_engine()

    def generate_current_reading(self, device_id="ESP32_DEV_01", base_temp=4.0, base_humidity=85.0):
        """Simulates live ESP32 DHT22 sensor readings with slight fluctuations"""
        temp_noise = np.random.normal(0, 0.2)
        hum_noise = np.random.normal(0, 0.8)
        gas_ppm = float(np.round(np.random.normal(150.0, 15.0), 1))

        current_temp = float(np.round(base_temp + temp_noise, 1))
        current_humidity = float(np.round(base_humidity + hum_noise, 1))

        reading = {
            "device_id": device_id,
            "temperature": current_temp,
            "humidity": current_humidity,
            "gas_ppm": gas_ppm,
            "timestamp": datetime.datetime.utcnow().strftime("%H:%M:%S")
        }

        # Store in database
        db = SessionLocal()
        db_reading = StorageReading(
            device_id=device_id,
            temperature=current_temp,
            humidity=current_humidity,
            gas_ppm=gas_ppm,
            is_simulated=True
        )
        db.add(db_reading)
        db.commit()
        db.close()

        return reading

    def inject_temperature_excursion(self, item_id, spike_temp=12.0, duration_hours=3.0):
        """Simulates a live IoT temperature excursion event for a specific item"""
        db = SessionLocal()
        item = db.query(InventoryItem).filter(InventoryItem.id == item_id).first()
        if not item:
            db.close()
            return None

        # Update item excursion record
        old_predicted_days = item.predicted_remaining_days or 7.0
        item.current_temp = spike_temp
        item.temp_excursion_hours += duration_hours

        # Re-run prediction engine dynamically
        res = self.engine.predict(
            food_category=item.food_category,
            temperature=spike_temp,
            humidity=item.current_humidity,
            ph=6.5,
            microbial_count=2500,
            storage_days=2,
            packaging_type=item.packaging_type,
            is_opened=item.is_opened,
            temp_excursion_hours=item.temp_excursion_hours,
            temp_variance=3.5,
            initial_freshness=item.initial_freshness_score
        )

        item_name = item.product_name
        batch_code = item.batch_code
        item_id_val = item.id

        item.predicted_remaining_days = res["predicted_remaining_days"]
        item.prediction_min_days = res["min_days"]
        item.prediction_max_days = res["max_days"]
        item.confidence_score = res["confidence_score"]
        item.risk_level = res["risk_level"]
        item.last_updated = datetime.datetime.utcnow()

        days_dropped = round(old_predicted_days - res["predicted_remaining_days"], 2)

        # Create alert entry
        alert_msg = f"🌡️ Thermal Excursion Alert: ESP32 recorded {spike_temp}°C for {duration_hours}h on '{item_name}' ({batch_code}). Predicted shelf life dropped by {days_dropped} days to {res['predicted_remaining_days']} days."
        
        alert = Alert(
            item_id=item_id_val,
            alert_type="Excursion",
            message=alert_msg,
            severity="Error" if res["risk_level"] in ["High", "Critical"] else "Warning"
        )
        db.add(alert)
        db.commit()
        db.close()

        return {
            "item_name": item_name,
            "batch_code": batch_code,
            "spike_temp": spike_temp,
            "duration_hours": duration_hours,
            "old_predicted_days": old_predicted_days,
            "new_predicted_days": res["predicted_remaining_days"],
            "days_dropped": days_dropped,
            "new_risk_level": res["risk_level"],
            "alert_message": alert_msg
        }

    def get_active_alerts(self):
        db = SessionLocal()
        alerts = db.query(Alert).order_by(Alert.timestamp.desc()).limit(10).all()
        result = [
            {
                "id": a.id,
                "type": a.alert_type,
                "message": a.message,
                "severity": a.severity,
                "timestamp": a.timestamp.strftime("%Y-%m-%d %H:%M")
            } for a in alerts
        ]
        db.close()
        return result

_iot_instance = None
def get_iot_service():
    global _iot_instance
    if _iot_instance is None:
        _iot_instance = IoTService()
    return _iot_instance
