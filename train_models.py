import os
import json
import pickle
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split, cross_val_score, KFold
from sklearn.linear_model import Ridge
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
import xgboost as xgb
import shap

from generate_dataset import generate_enhanced_food_dataset

def train_and_evaluate():
    csv_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "enhanced_food_data.csv")
    if not os.path.exists(csv_path):
        df = generate_enhanced_food_dataset(600)
    else:
        df = pd.read_csv(csv_path)

    # One-Hot Encoding for categorical features
    df_encoded = pd.get_dummies(df, columns=["Food_Category", "Packaging_Type"], drop_first=False)

    X = df_encoded.drop("Shelf_Life", axis=1)
    y = df_encoded["Shelf_Life"]

    feature_names = list(X.columns)

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    models = {
        "Linear Regression (Baseline)": Ridge(alpha=1.0),
        "Random Forest Regressor": RandomForestRegressor(n_estimators=150, max_depth=12, random_state=42),
        "XGBoost Regressor (Primary)": xgb.XGBRegressor(n_estimators=150, learning_rate=0.08, max_depth=6, random_state=42)
    }

    metrics_results = {}
    best_model_name = None
    best_r2 = -float("inf")
    best_model_obj = None

    kf = KFold(n_splits=5, shuffle=True, random_state=42)

    print("=== MODEL COMPARISON EVALUATION ===")
    for name, model in models.items():
        model.fit(X_train, y_train)
        preds = model.predict(X_test)

        mae = mean_absolute_error(y_test, preds)
        rmse = np.sqrt(mean_squared_error(y_test, preds))
        r2 = r2_score(y_test, preds)

        cv_scores = cross_val_score(model, X, y, cv=kf, scoring="r2")
        cv_r2_mean = np.mean(cv_scores)

        metrics_results[name] = {
            "MAE": round(float(mae), 4),
            "RMSE": round(float(rmse), 4),
            "R2_Score": round(float(r2), 4),
            "CV_R2_Mean": round(float(cv_r2_mean), 4)
        }
        print(f"[{name}] MAE: {mae:.3f} | RMSE: {rmse:.3f} | R²: {r2:.3f} | 5-Fold CV R²: {cv_r2_mean:.3f}")

        if r2 > best_r2:
            best_r2 = r2
            best_model_name = name
            best_model_obj = model

    print(f"\nBest Performing Model: '{best_model_name}' with R² = {best_r2:.4f}")

    # Feature Ablation Study
    print("\n=== FEATURE ABLATION STUDY ===")
    ablation_results = {}
    
    # Feature groups to ablate
    groups = {
        "No Temperature Features": [c for c in X.columns if "Temperature" in c or "Temp_" in c],
        "No Biological/pH Features": [c for c in X.columns if "pH" in c or "Microbial" in c],
        "No Packaging Features": [c for c in X.columns if "Packaging_Type" in c or "Is_Opened" in c],
    }

    for group_name, drop_cols in groups.items():
        X_train_ablated = X_train.drop(columns=drop_cols)
        X_test_ablated = X_test.drop(columns=drop_cols)

        ablated_model = xgb.XGBRegressor(n_estimators=100, learning_rate=0.08, max_depth=6, random_state=42)
        ablated_model.fit(X_train_ablated, y_train)
        ablated_preds = ablated_model.predict(X_test_ablated)

        ablated_mae = mean_absolute_error(y_test, ablated_preds)
        ablated_r2 = r2_score(y_test, ablated_preds)
        ablation_results[group_name] = {
            "MAE": round(float(ablated_mae), 4),
            "R2": round(float(ablated_r2), 4),
            "R2_Drop": round(float(best_r2 - ablated_r2), 4)
        }
        print(f"Ablation [{group_name}]: MAE = {ablated_mae:.3f}, R² = {ablated_r2:.3f} (Drop of {best_r2 - ablated_r2:.4f})")

    # Fit SHAP Explainer on best tree model
    explainer = shap.TreeExplainer(best_model_obj)
    shap_values = explainer.shap_values(X_test)
    mean_abs_shap = np.abs(shap_values).mean(axis=0)

    shap_importance = dict(sorted(zip(feature_names, mean_abs_shap), key=lambda x: x[1], reverse=True))

    # Save artifacts
    models_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "models")
    os.makedirs(models_dir, exist_ok=True)

    package = {
        "best_model_name": best_model_name,
        "model": best_model_obj,
        "feature_names": feature_names,
        "metrics": metrics_results,
        "ablation": ablation_results,
        "shap_importance": {k: round(float(v), 4) for k, v in list(shap_importance.items())[:10]}
    }

    model_pkl_path = os.path.join(models_dir, "freshsense_model.pkl")
    with open(model_pkl_path, "wb") as f:
        pickle.dump(package, f)

    # Also update legacy root model.pkl for backwards compatibility if loaded by old app
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "model.pkl"), "wb") as f:
        pickle.dump(best_model_obj, f)

    metrics_json_path = os.path.join(models_dir, "model_metrics.json")
    with open(metrics_json_path, "w") as f:
        json.dump({"metrics": metrics_results, "ablation": ablation_results, "best_model": best_model_name}, f, indent=4)

    print(f"\nModel artifacts successfully saved to '{model_pkl_path}' and '{metrics_json_path}'.")

if __name__ == "__main__":
    train_and_evaluate()
