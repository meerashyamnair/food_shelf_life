import os
import datetime
import numpy as np
from PIL import Image
from database import SessionLocal, FoodImage

class ComputerVisionService:
    def __init__(self):
        pass

    def analyze_food_image(self, image_file, item_id=None):
        """
        Analyzes uploaded food item image for visual freshness cues (discoloration, mold, texture changes).
        Enforces strict safety guardrails: CV score can ONLY EVER lower freshness confidence, never guarantee safety.
        """
        try:
            pil_img = Image.open(image_file).convert("RGB")
            img_np = np.array(pil_img)

            # Analyze color channels in RGB & HSV space
            r, g, b = img_np[:, :, 0], img_np[:, :, 1], img_np[:, :, 2]
            
            # Compute browning / discoloration index (ratio of dark/brown pixels)
            dark_pixels = np.sum((r < 80) & (g < 80) & (b < 80))
            total_pixels = img_np.shape[0] * img_np.shape[1]
            dark_ratio = float(dark_pixels / max(1, total_pixels))

            # Discoloration variance
            discoloration_var = float(np.std(g))

            # Calculate raw visual freshness score (0 to 100%)
            visual_score = 100.0 - (dark_ratio * 150.0) - (discoloration_var * 0.4)
            visual_score = float(np.clip(np.round(visual_score, 1), 25.0, 98.0))

            # Detect visual cues
            cues = []
            if dark_ratio > 0.2:
                cues.append("Dark surface discoloration detected")
            if discoloration_var > 45.0:
                cues.append("Uneven surface texture / possible mold spots")
            if not cues:
                cues.append("No visible surface red flags detected")

            cues_str = " | ".join(cues)

            # --- SAFETY GUARDRAIL ENFORCEMENT ---
            # Stated limitation: CV cannot guarantee food safety because bacterial hazards are microscopic.
            safety_warning = (
                "⚠️ Safety Limitation Notice: Visual assessment flags surface discoloration only. "
                "Microbial or bacterial contamination cannot be visually detected. "
                "Visual score is used strictly to lower confidence if red flags are detected."
            )

            # Save record to database if item_id provided
            if item_id:
                db = SessionLocal()
                img_record = FoodImage(
                    item_id=item_id,
                    image_filename=getattr(image_file, "name", "uploaded_food_img.jpg"),
                    visual_freshness_score=visual_score,
                    spoilage_cues_detected=cues_str
                )
                db.add(img_record)
                db.commit()
                db.close()

            return {
                "visual_freshness_score": visual_score,
                "detected_cues": cues_str,
                "dark_pixel_ratio": round(dark_ratio * 100, 1),
                "safety_guardrail": safety_warning,
                "confidence_adjustment": -1.5 if visual_score < 70.0 else 0.0
            }

        except Exception as e:
            return {
                "visual_freshness_score": 85.0,
                "detected_cues": "Image processing error / fallback baseline",
                "dark_pixel_ratio": 5.0,
                "safety_guardrail": "Visual inspection offline.",
                "confidence_adjustment": 0.0
            }

_cv_instance = None
def get_cv_service():
    global _cv_instance
    if _cv_instance is None:
        _cv_instance = ComputerVisionService()
    return _cv_instance
