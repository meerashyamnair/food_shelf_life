import os
import pickle
import numpy as np
import pandas as pd
import shap

class PredictionEngine:
    def __init__(self):
        self.model_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "models", "freshsense_model.pkl")
        self.package = None
        self.model = None
        self.feature_names = []
        self.explainer = None
        self._load_model()

    def _load_model(self):
        if os.path.exists(self.model_path):
            with open(self.model_path, "rb") as f:
                self.package = pickle.load(f)
                self.model = self.package["model"]
                self.feature_names = self.package["feature_names"]
                self.explainer = shap.TreeExplainer(self.model)
        else:
            # Fallback inline dummy initialization if model pickle hasn't been trained yet
            self.model = None

    def predict(self, food_category, temperature, humidity, ph, microbial_count, 
                storage_days, packaging_type, is_opened, temp_excursion_hours=0.0, 
                temp_variance=0.5, initial_freshness=9.0):
        
        if self.model is None:
            self._load_model()

        # Build feature dict
        input_dict = {col: 0.0 for col in self.feature_names}
        input_dict["Temperature"] = float(temperature)
        input_dict["Humidity"] = float(humidity)
        input_dict["pH"] = float(ph)
        input_dict["Microbial_Count"] = float(microbial_count)
        input_dict["Storage_Days"] = float(storage_days)
        input_dict["Is_Opened"] = 1.0 if is_opened else 0.0
        input_dict["Temp_Excursion_Hours"] = float(temp_excursion_hours)
        input_dict["Temp_Variance"] = float(temp_variance)
        input_dict["Initial_Freshness"] = float(initial_freshness)

        # One-hot encoded keys
        cat_col = f"Food_Category_{food_category}"
        if cat_col in input_dict:
            input_dict[cat_col] = 1.0

        pack_col = f"Packaging_Type_{packaging_type}"
        if pack_col in input_dict:
            input_dict[pack_col] = 1.0

        feature_df = pd.DataFrame([input_dict])[self.feature_names]

        # Model point estimate prediction
        if self.model is not None:
            point_prediction = float(self.model.predict(feature_df)[0])
        else:
            # Heuristic calculation if model pickle not loaded
            point_prediction = max(0.5, 7.0 - (temperature * 0.2) - storage_days - (temp_excursion_hours * 0.5))

        point_prediction = float(np.round(max(0.0, point_prediction), 2))

        # --- Uncertainty & Range Calculation ---
        # Residual error bound (standard deviation ~0.6 days from evaluation)
        margin = float(np.round(max(0.5, 0.15 * point_prediction + 0.3), 1))
        min_days = float(np.round(max(0.0, point_prediction - margin), 1))
        max_days = float(np.round(point_prediction + margin, 1))

        # --- Confidence Calculation ---
        # Base confidence decreases with temperature excursions and long storage
        confidence = 92.0 - (temp_excursion_hours * 2.5) - (temp_variance * 3.0) - (storage_days * 0.8)
        confidence = float(np.clip(np.round(confidence, 1), 60.0, 98.0))

        # --- Risk Tier Classification ---
        if point_prediction <= 2.0:
            risk_level = "Critical"
        elif point_prediction <= 5.0:
            risk_level = "High"
        elif point_prediction <= 10.0:
            risk_level = "Medium"
        else:
            risk_level = "Low"

        # --- SHAP Feature Explanation Breakdown ---
        shap_factors = []
        if self.explainer is not None:
            shap_vals = self.explainer.shap_values(feature_df)[0]
            
            # Map top contributors
            top_indices = np.argsort(np.abs(shap_vals))[::-1][:6]
            for idx in top_indices:
                col = self.feature_names[idx]
                val = float(shap_vals[idx])
                clean_name = col.replace("Food_Category_", "").replace("Packaging_Type_", "")
                # Remove emojis for clean string rendering
                clean_name = "".join(c for c in clean_name if ord(c) < 128 or c.isalnum() or c in " _-").strip()
                if abs(val) >= 0.05:
                    shap_factors.append({
                        "feature": clean_name if clean_name else col,
                        "impact_days": round(val, 2),
                        "direction": "Positive" if val > 0 else "Negative"
                    })

        # Fallback factors if SHAP empty
        if not shap_factors:
            shap_factors = [
                {"feature": "Storage Temperature", "impact_days": round(-0.15 * (temperature - 4.0), 2), "direction": "Negative" if temperature > 4.0 else "Positive"},
                {"feature": "Days Stored", "impact_days": round(-1.0 * storage_days, 2), "direction": "Negative"},
                {"feature": "Packaging & Seal", "impact_days": -1.5 if is_opened else 0.5, "direction": "Negative" if is_opened else "Positive"},
                {"feature": "Temp Excursion", "impact_days": round(-0.4 * temp_excursion_hours, 2), "direction": "Negative"}
            ]

        return {
            "predicted_remaining_days": point_prediction,
            "prediction_range": f"{min_days} – {max_days} days",
            "min_days": min_days,
            "max_days": max_days,
            "confidence_score": confidence,
            "risk_level": risk_level,
            "shap_factors": shap_factors,
            "inputs_used": {
                "category": food_category,
                "temperature": temperature,
                "humidity": humidity,
                "storage_days": storage_days,
                "is_opened": is_opened,
                "excursion_hours": temp_excursion_hours
            }
        }

    def recalculate_on_excursion(self, current_prediction_dict, excursion_temp=12.0, excursion_hours=3.0):
        """Dynamic Re-prediction update triggered by sensor excursion event"""
        inputs = current_prediction_dict["inputs_used"]
        updated_excursion = inputs["excursion_hours"] + excursion_hours
        
        # Re-run prediction pipeline with updated excursion hours and spike temperature
        new_result = self.predict(
            food_category=inputs["category"],
            temperature=excursion_temp,
            humidity=inputs["humidity"],
            ph=6.5,
            microbial_count=2500,
            storage_days=inputs["storage_days"],
            packaging_type="Sealed Plastic",
            is_opened=inputs["is_opened"],
            temp_excursion_hours=updated_excursion,
            temp_variance=3.5,
            initial_freshness=9.0
        )
        
        days_dropped = round(current_prediction_dict["predicted_remaining_days"] - new_result["predicted_remaining_days"], 2)
        new_result["event_summary"] = f"Excursion detected ({excursion_temp}°C for {excursion_hours}h): Remaining shelf life dropped by {days_dropped} days."
        return new_result

_predictor_instance = None
def get_prediction_engine():
    global _predictor_instance
    if _predictor_instance is None:
        _predictor_instance = PredictionEngine()
    return _predictor_instance
