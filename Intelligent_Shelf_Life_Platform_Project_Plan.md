# From Expiry Calculator to Intelligent Food Shelf-Life Platform
### A Final-Year Project Evolution Plan

---

## 1. Why the Basic System Isn't Enough

Your current system — food input, storage-condition input, shelf-life prediction, basic dashboard — is a **single-shot lookup/regression tool**, not a system. An evaluator will immediately notice:

- **Static prediction, no adaptation.** Shelf life is calculated once and never revisited, even though real food degrades continuously as conditions change.
- **No uncertainty.** A single number ("6 days") implies false precision. Real spoilage is probabilistic.
- **No explainability.** A black-box number gives an examiner nothing to interrogate — and nothing for you to defend in a viva.
- **No real-world sensing.** Manual entry of temperature/humidity doesn't demonstrate systems thinking or IoT integration, which is expected of a "complete" final-year build.
- **No research rigor.** There's no model comparison, no ablation, no evaluation methodology — this is what separates a project from a research-grade project.
- **No downstream utility.** Predicting a number in isolation doesn't reduce food waste; it needs to feed into decisions (alerts, recipes, inventory).

In short: the basic system answers "what," but a strong final-year project must also answer "how confident," "why," "what changed," and "so what."

---

## 2. The Evolved Project

### Title
**FreshSense: An IoT-Enabled, Explainable AI Platform for Dynamic Food Shelf-Life Prediction and Waste Reduction**

### Problem Statement
Household and small-retail food spoilage is a major contributor to food waste, driven largely by static "best before" labels that ignore actual storage conditions. Consumers and small vendors lack a system that continuously tracks real storage conditions and gives adaptive, explainable, risk-aware estimates of remaining shelf life — leading to both premature disposal (over-caution) and unsafe consumption (under-caution).

### Motivation
- The FAO estimates roughly a third of food produced globally is wasted; a meaningful share happens post-purchase, in homes and small shops, due to poor visibility into freshness.
- Static expiry dates are conservative and product-batch-level, not personalized to actual storage history.
- Cheap IoT sensors and lightweight ML now make continuous, low-cost freshness monitoring feasible for a student-built prototype.

### Innovative Aspects
1. **Dynamic re-prediction loop** — shelf life recalculates as new sensor/user data arrives, not just once at input time.
2. **Explainable, factor-attributed output** — every prediction shows *why*, with quantified contribution per factor.
3. **Uncertainty- and risk-aware output** — a range and a risk tier instead of a false-precision point estimate.
4. **Multi-modal input fusion** — combines tabular storage data, optional IoT sensor streams, and optional image-based visual freshness cues.
5. **Closed-loop waste reduction** — predictions feed directly into inventory, FEFO ordering, recipe suggestions, and waste analytics, not just a dashboard number.

### Objectives
1. Build a shelf-life prediction engine that improves meaningfully over a naive baseline (fixed shelf-life table).
2. Design a dynamic re-prediction mechanism that responds to condition changes in near real time.
3. Integrate low-cost IoT sensing for at least temperature and humidity.
4. Provide explainable, uncertainty-quantified predictions.
5. Build a practical food-inventory and waste-reduction layer on top of predictions.
6. Rigorously evaluate the ML approach against baselines with standard metrics.

### Target Users
- Households wanting to reduce food waste and avoid unsafe consumption.
- Small grocery/kirana stores and hostel/college mess kitchens managing perishable inventory.
- (Secondary) Academic evaluators assessing the ML + systems rigor of the work.

---

## 3. System Architecture (High Level)

```
                      ┌───────────────────────────┐
                      │         User Layer          │
                      │  Mobile/Web App (React/     │
                      │  Flutter) — entry, alerts,  │
                      │  dashboard, recipes          │
                      └─────────────┬───────────────┘
                                    │ REST/GraphQL API
                      ┌─────────────▼───────────────┐
                      │        Backend API Layer     │
                      │   FastAPI — auth, CRUD,      │
                      │   orchestration               │
                      └───┬───────────┬──────────────┘
                          │           │
         ┌────────────────▼───┐   ┌───▼───────────────────┐
         │  Prediction Engine  │   │   Explainability +     │
         │  (ML models,         │   │   Uncertainty Module   │
         │  ensemble/regression)│   │   (SHAP, CIs)           │
         └────────┬─────────────┘   └───────────┬────────────┘
                  │                              │
         ┌────────▼──────────────────────────────▼───────────┐
         │              PostgreSQL Database                    │
         │  products, storage_logs, predictions, sensor_data,   │
         │  users, inventory, waste_log                         │
         └────────┬──────────────────────────────┬────────────┘
                  │                              │
     ┌────────────▼──────────┐      ┌────────────▼──────────────┐
     │   IoT Data Pipeline    │      │  Computer Vision Module    │
     │ ESP32 sensors → MQTT   │      │  (image upload → freshness │
     │ → Gateway → Backend    │      │   scoring, spoilage cues)  │
     └────────────────────────┘      └─────────────────────────────┘
```

**Component explanations**
- **User layer**: entry of new food items, viewing dashboards, alerts, recipe suggestions.
- **Backend API**: single orchestration point; validates input, calls prediction engine, logs to DB, triggers alerts.
- **Prediction engine**: houses the trained ML model(s) plus the dynamic recalculation logic.
- **Explainability module**: wraps the model output with SHAP-based factor attribution and confidence intervals.
- **IoT pipeline**: ESP32 + DHT22 (temp/humidity) publish over MQTT to a lightweight broker; backend subscribes and writes to `sensor_data`.
- **Computer vision module**: optional image upload endpoint; a lightweight CV model flags visual spoilage cues as a *supporting*, not authoritative, signal.

---

## 4. Making the Prediction Intelligent

### Relevant Input Features
| Category | Features |
|---|---|
| Product | Food type/category, initial freshness score, packaging type, opened/unopened |
| Environment | Temperature, humidity, temperature variance/fluctuation over time |
| Time | Storage duration, time since opened |
| Historical | Rolling average conditions, number/severity of past excursions above safe temp |
| Optional | pH/moisture proxies where applicable (e.g., dairy, meat), gas sensor readings |

### Recommended ML Approaches (justified, not hype-driven)
- **Baseline**: Linear/Ridge Regression — establishes a defensible lower bound and is trivially explainable.
- **Primary model**: Random Forest or XGBoost regression — handles nonlinear interactions (e.g., temperature × packaging) well, works with tabular data of modest size, and supports feature importance/SHAP naturally.
- **Time-aware modeling**: since shelf life depends on *cumulative* exposure, engineer time-series features (rolling mean/max temperature, cumulative "degree-hours" above a safe threshold) rather than defaulting to a full time-series architecture — this is more data-efficient for a student-collected dataset.
- **Survival analysis (optional, advanced)**: if you frame "spoilage" as an event, a Cox proportional hazards model or a simple survival-regression can model "time until spoilage risk crosses a threshold," which pairs naturally with the uncertainty/risk output in Section 8.
- **Deep learning**: explicitly **not** recommended for the core tabular prediction — dataset size for a student project won't support it, and a tree ensemble will likely outperform it while being far more explainable. The only justified DL use is the *optional* computer-vision module (Section 6), where a small pretrained CNN (transfer learning) is appropriate because image data genuinely benefits from it.

### Dynamic Re-Prediction Mechanism
Shelf life should **not** be a single output. Design it as a stateful pipeline:

```
Initial prediction (t=0)
      │
      ▼
Continuous monitoring (sensor logs / user updates)
      │
      ▼
Trigger conditions: (a) time interval elapsed, (b) sensor value crosses
threshold, (c) user logs an event (package opened, moved to counter)
      │
      ▼
Recompute features → re-run model → update remaining shelf life
      │
      ▼
Compare to previous estimate → if delta is large, raise alert
```

**Worked example**
- Day 0: Milk stored at 4°C, unopened → predicted remaining shelf life: **7 days** (Confidence 88%, Risk: Low).
- Day 2: Fridge temperature spikes to 12°C for 3 hours (sensor logs excursion) → system recalculates → remaining shelf life drops to **4 days** (Confidence 80%, Risk: Medium), with the explanation attributing −2.5 days to the temperature excursion.
- Day 3: User opens the package → system recalculates again → remaining shelf life drops to **2 days** (Confidence 82%, Risk: Medium-High).

This before/after comparison is exactly the kind of demo an examiner remembers.

---

## 5. IoT Component (Optional but High-Value)

### Sensors
- **DHT22** — temperature + humidity (cheap, reliable, ~±0.5°C accuracy).
- **MQ-3 / MQ-135 gas sensor** (optional) — detects volatile organic compounds/ethylene-adjacent gases as a rough spoilage-adjacent proxy. Use cautiously — see limitations below.

### Data Flow
1. ESP32 reads DHT22 (and optionally gas sensor) every N minutes.
2. Publishes JSON payload (`device_id, temp, humidity, gas_ppm, timestamp`) over MQTT to a broker (e.g., Mosquitto, or a free cloud broker like HiveMQ for prototyping).
3. Backend subscribes to the topic, validates and writes to `sensor_data` table.
4. A scheduled job (or event-driven trigger) feeds recent sensor aggregates into the prediction engine, updating the affected product's remaining shelf life.
5. If a threshold is crossed (e.g., temp > 8°C for > 30 min for a refrigerated item), an alert is pushed to the app.

### Low-Cost Prototype (realistic for a student budget)
- 1× ESP32 dev board (~₹400–600)
- 1× DHT22 sensor (~₹250–350)
- Optional MQ-135 gas sensor (~₹150–200)
- Breadboard + jumper wires + a small enclosure/fridge-safe box
- Total prototype cost: roughly ₹1,000–1,500 for a single-node demo unit — enough to show a live temperature excursion triggering a re-prediction during your viva.

---

## 6. Computer Vision Component (Use Carefully)

**What it can genuinely add:**
- Detecting visible discoloration, mold, or texture change from an uploaded photo, as a **supplementary** freshness signal.
- Comparing multiple images of the same item over time to flag visible change (simple image-diffing or a lightweight CNN classifier trained on a small labeled set — e.g., fresh vs. spoiling vs. spoiled — for 2-3 food categories like bread or fruit, where visual cues are meaningful).

**Critical limitation to state explicitly in your report (this is a strength, not a weakness, if you say it clearly):**
- Many foodborne risks (e.g., bacterial contamination, toxin buildup) are **not visually detectable**. A normal-looking image does **not** mean the food is safe.
- The CV module should therefore only ever be allowed to **lower** a freshness estimate (as a warning signal) or flag uncertainty — it must **never** be the sole justification for extending shelf life or declaring food safe. Frame it as "no visible red flags detected" rather than "confirmed fresh."
- This limitation, stated and engineered into the system logic, is a genuinely strong academic talking point.

---

## 7. Explainable AI Design

Move from a single number to a structured, attributed output:

```
Estimated remaining shelf life: 6 days
Confidence: 84%
Risk level: Low-Medium

Main contributing factors:
  Storage temperature (4°C, stable):     +2.0 days
  Humidity (65%, slightly high):         -1.0 day
  Package opened 1 day ago:              -2.0 days
  Initial freshness score (9/10):        +1.0 day
```

**Techniques**
- **SHAP (TreeExplainer)** for the Random Forest/XGBoost model — gives per-prediction, per-feature contribution values directly usable in the output above.
- **Global feature importance** (mean absolute SHAP value across the dataset) for your report's model-analysis section.
- **Confidence intervals**: use quantile regression (e.g., XGBoost's quantile loss, or a simple residual-based interval from cross-validation) to produce a range rather than a point estimate.

---

## 8. Uncertainty and Risk Representation

Never present a single exact number as ground truth. Structure every output as:

```
Estimated remaining shelf life: 5–7 days
Point estimate: 6 days | Confidence: 86%
Risk level: Medium
```

- **Range**: derived from prediction intervals (quantile regression, or bootstrap over the ensemble's trees).
- **Confidence %**: derived from interval width relative to a calibration baseline, or from out-of-fold residual variance for similar items.
- **Risk level** (Low/Medium/High): a simple rule layer on top of the range and category-specific safety margins (e.g., dairy/meat get stricter risk bands than dry goods).

This framing is honest about model limitations and is something examiners specifically look for.

---

## 9. Food-Waste Reduction Layer

- **"Use soon" alerts**: push notification when remaining shelf life drops below a configurable threshold.
- **Inventory management**: simple CRUD for what's currently stored, quantities, and locations.
- **FEFO logic**: sort inventory/dashboard by soonest-predicted-expiry-first, and surface it prominently.
- **Waste tracking**: log when an item is discarded vs. consumed, tagged with the reason (spoiled / used in time).
- **Recipe suggestions**: simple rule-based or API-based (e.g., match items nearing end-of-quality against a recipe database/API by ingredient overlap).
- **Monthly waste analytics**: dashboard showing waste trend, most-wasted categories, and estimated money value saved/lost — this ties the ML work to a measurable real-world outcome, which strengthens your "impact" narrative.

---

## 10. Research Component for Academic Evaluation

Suggested experiments to include in your report:

1. **Model comparison**: Linear Regression vs. Random Forest vs. XGBoost (and optionally a survival model) on the same train/test split.
2. **Feature importance analysis**: SHAP global importance, discuss which factors dominate per food category.
3. **Ablation study**: remove feature groups one at a time (e.g., drop temperature-fluctuation features, drop packaging feature) and measure performance drop — this demonstrates which inputs actually matter.
4. **Cross-validation**: k-fold (e.g., k=5) to report stable performance estimates, not a single lucky split.
5. **Error analysis**: identify which food categories/conditions the model predicts worst on, and discuss why (e.g., sparse data for that category).
6. **Uncertainty calibration check**: verify that your stated confidence intervals actually contain the true value roughly as often as claimed (e.g., 86% intervals should contain truth ~86% of the time).
7. **Performance under different storage conditions**: stratify test performance by refrigerated vs. room-temperature vs. fluctuating conditions.

### Evaluation Metrics
- **MAE** (mean absolute error, in days) — most interpretable for this problem.
- **RMSE** — penalizes larger errors, useful alongside MAE.
- **R²** — variance explained, useful for comparing models.
- **MAPE** — with caution, since very short shelf lives can inflate percentage error.
- If you add a spoilage-risk classification layer (Low/Medium/High): **accuracy, precision/recall, F1, confusion matrix** — and given safety implications, **recall on the "High risk" class** should be emphasized (a missed high-risk case is worse than a false alarm), echoing the recall-focus approach you used in your Smart School ERP project.

---

## 11. Dataset Strategy

Realistic options, combinable:

- **Public datasets**: search for existing food-spoilage/shelf-life datasets (some exist for specific categories like fruit ripeness image datasets, or USDA/food-science shelf-life tables) to seed baseline food-category parameters.
- **Controlled experiments (recommended core strategy)**: buy a small set of perishable items (e.g., bread, milk, a fruit, a vegetable), store them under 3–4 controlled condition sets (e.g., fridge-stable, fridge-fluctuating, room temp, opened vs. unopened), and log daily observations (visual state, smell where safe to assess, simple freshness scoring) for 1–3 weeks per item. This is the most defensible dataset for your specific claims.
- **IoT-generated data**: once your ESP32 prototype is running, let it log real temperature/humidity time series for the same controlled experiment — this becomes your sensor-side training data and demo data simultaneously.
- **Synthetic data augmentation**: once you have a real "seed" dataset, generate synthetic variations (perturbing temperature/humidity within realistic bounds, varying storage duration) to expand the training set — but always clearly label real vs. synthetic in your report and validate primarily on real data.
- **Combining sources**: use published shelf-life reference tables (typical shelf life per food category under standard conditions) as prior/baseline values, and your controlled experiment + IoT data as the "personalization" layer that adjusts from that baseline.

If time is short: a well-documented controlled experiment across 8–10 food items, each tracked under 2–3 condition variants for 1–2 weeks, is enough to produce a credible dataset for a final-year project.

---

## 12. Feature Set by Priority

### MVP (must have)
- Manual food/storage input, baseline prediction (Random Forest/XGBoost).
- Basic explainability (feature contribution list).
- Uncertainty range + risk level output.
- Dynamic re-prediction on manual condition update.
- Inventory dashboard with FEFO sorting.
- Model evaluation report (MAE/RMSE/R², cross-validation, comparison table).

### Advanced (significantly improves the project)
- Live IoT sensor integration (ESP32 + DHT22) feeding real-time re-prediction.
- Alerting system ("use soon" push/email notifications).
- Waste tracking + monthly analytics dashboard.
- SHAP-based per-prediction explanations (not just static feature importance).

### Innovation (stand-out, use selectively)
- Computer-vision freshness-cue detection (2–3 food categories) with clearly engineered safety limitations.
- Survival-analysis framing for spoilage-risk-over-time.
- Recipe recommendation engine tied to near-expiry inventory.
- Calibration analysis of uncertainty intervals (shows genuine statistical maturity).

Prioritize MVP → Advanced fully; pick **one or two** Innovation items rather than all of them, to keep scope realistic.

---

## 13. Full Architecture (Detailed)

```
IoT Sensors (ESP32 + DHT22/MQ-135)
        │  MQTT publish
        ▼
MQTT Broker / Gateway (Mosquitto)
        │
        ▼
Backend API (FastAPI) ── subscribes to broker, validates, persists
        │
        ├──► PostgreSQL (products, storage_logs, sensor_data,
        │                 predictions, inventory, waste_log, users)
        │
        ├──► Prediction Engine (scikit-learn/XGBoost model,
        │      feature engineering, dynamic recompute trigger)
        │
        ├──► Explainability Layer (SHAP, confidence interval calc)
        │
        └──► Computer Vision Service (optional image endpoint,
               lightweight CNN via transfer learning)
        │
        ▼
Alerts/Notification Service (threshold checks → push/email)
        │
        ▼
Frontend (React web / Flutter mobile) — dashboard, item entry,
        alerts, waste analytics, recipe suggestions
```

**Component-by-component rationale**
- **ESP32/DHT22 → MQTT**: standard, low-power, well-documented pattern for student IoT projects; MQTT is lightweight and easy to demo live.
- **FastAPI backend**: async support suits both IoT ingestion and normal API traffic; auto-generated docs (Swagger) are useful for your report/demo.
- **PostgreSQL**: relational structure fits well-defined entities (products, logs, predictions) and supports the time-series-ish queries you'll need for rolling aggregates.
- **Prediction engine as a separate logical layer**: keeps ML code testable and swappable (you can compare models without touching the API layer).
- **Explainability as its own layer**: reinforces to evaluators that explainability was a designed requirement, not an afterthought.
- **CV as an optional microservice**: keeps it decoupled so the core system still works and is defensible even if CV underperforms.

---

## 14. Development Roadmap (4–6 Months)

| Phase | Duration | Key Deliverable | Essential? |
|---|---|---|---|
| 1. Research & literature review | Weeks 1–2 | Related-work summary, refined problem statement | Yes |
| 2. Dataset collection design | Weeks 2–3 | Experiment protocol, item/condition matrix | Yes |
| 3. Controlled data collection | Weeks 3–6 (parallel with dev) | Raw logs (manual + early IoT) | Yes |
| 4. Data preprocessing | Weeks 5–6 | Cleaned dataset, feature engineering pipeline | Yes |
| 5. Baseline model | Week 6 | Linear regression baseline + metrics | Yes |
| 6. Improved ML model | Weeks 7–8 | RF/XGBoost, cross-validated, tuned | Yes |
| 7. Backend | Weeks 6–9 (parallel) | FastAPI + DB schema + endpoints | Yes |
| 8. Frontend | Weeks 8–11 | Dashboard, entry forms, alerts UI | Yes |
| 9. IoT integration | Weeks 9–12 | ESP32 prototype live-feeding backend | Advanced |
| 10. Explainable AI | Weeks 11–12 | SHAP integration into API responses | Yes |
| 11. Uncertainty/risk layer | Week 12 | Confidence intervals + risk tiers | Yes |
| 12. Computer vision (optional) | Weeks 12–14 | Image endpoint, 2–3 category classifier | Innovation, drop first if behind |
| 13. Testing | Weeks 14–16 | Unit/integration tests, bug fixes | Yes |
| 14. Evaluation & experiments | Weeks 15–17 | Model comparison, ablation, error analysis | Yes |
| 15. Deployment | Week 17 | Hosted demo (cloud VM or PaaS) | Recommended |
| 16. Documentation & report | Weeks 17–19 | Final report, architecture diagrams | Yes |
| 17. Presentation prep | Weeks 19–20 | Demo script, slides, viva prep | Yes |

**If time runs out, drop in this order**: computer vision → recipe recommendations → gas sensor → survival analysis → advanced analytics dashboard. Never drop: baseline vs. improved model comparison, explainability, and evaluation metrics — these are the academic core.

---

## 15. Technology Stack (with Rationale)

| Layer | Technology | Why |
|---|---|---|
| ML | scikit-learn, XGBoost | Best fit for tabular data of realistic student-project size; strong explainability support (SHAP) |
| CV (optional) | PyTorch + a small pretrained backbone (e.g., MobileNet) via transfer learning | Transfer learning works with small labeled image sets, unlike training from scratch |
| Backend | FastAPI | Async-friendly (good for IoT ingestion), auto-generated docs speed up your report/demo |
| Database | PostgreSQL | Relational integrity for structured entities; good support for time-based queries |
| Frontend | React (web) or Flutter (if you want a mobile demo) | Both integrate cleanly with a REST API; choose based on your stronger existing skill (your portfolio site work suggests React is a comfortable choice) |
| IoT | ESP32 + DHT22 (+ optional MQ-135) | Cheapest reliable combination with strong community documentation |
| Messaging | MQTT (Mosquitto broker) | Lightweight, standard for IoT telemetry, easy to demo live |
| Explainability | SHAP | Native TreeExplainer support for RF/XGBoost, well-documented, widely accepted academically |
| Deployment | Render/Railway (backend+DB) or a low-cost cloud VM | Free/cheap tiers sufficient for a demo-scale final-year deployment |

---

## 16. The "Wow Factor" — 3 Features to Highlight

**1. Live dynamic re-prediction demo (IoT-triggered)**
- *Why innovative*: most student projects predict once; showing a prediction change *live* in response to a real temperature spike is a visceral, memorable demo.
- *How it works*: ESP32 reports a temperature excursion → backend recalculates → dashboard updates in real time.
- *Difficulty*: Medium — requires reliable MQTT plumbing and a demo-safe way to simulate a temperature spike (e.g., briefly holding the sensor near a warm object).
- *Viva demonstration*: run the live prototype, physically create a temperature change, and show the dashboard number and explanation update within seconds.

**2. Explainable, uncertainty-quantified output**
- *Why innovative*: moves beyond "black box regression" to something defensible under questioning — you can justify every number.
- *How it works*: SHAP values per prediction + quantile-based confidence interval, rendered as a structured breakdown.
- *Difficulty*: Medium — SHAP integration is well-documented for tree models.
- *Viva demonstration*: pick a live example, show the factor breakdown, and explain how the confidence interval was derived and calibrated.

**3. Honest, limitation-aware computer vision**
- *Why innovative*: most student CV add-ons overclaim ("detects spoilage"); yours explicitly engineers the limitation ("can only ever lower confidence, never confirm safety") — a mature, safety-conscious design choice examiners respect.
- *How it works*: image classifier flags visible spoilage cues as a downward-adjusting signal only.
- *Difficulty*: Medium (small dataset, transfer learning keeps it tractable).
- *Viva demonstration*: show a normal-looking image being correctly *not* over-trusted by the system, alongside a visibly spoiled image correctly lowering the estimate.

---

## 17. Final Deliverables Summary

**1. Final project title**
FreshSense: An IoT-Enabled, Explainable AI Platform for Dynamic Food Shelf-Life Prediction and Waste Reduction

**2. Abstract**
Food spoilage in households and small retail settings is worsened by static, batch-level expiry labeling that ignores real storage conditions. FreshSense addresses this with a dynamic, explainable prediction system that combines tabular storage features, optional IoT sensor streams, and optional image-based cues to continuously re-estimate a food item's remaining shelf life. Predictions are presented with quantified uncertainty and per-factor explanations (via SHAP) rather than a single opaque number, and are tied to a practical inventory and waste-reduction layer (FEFO sorting, use-soon alerts, waste analytics). The system is evaluated against baseline models using standard regression metrics, cross-validation, and ablation studies, and demonstrated live via a low-cost ESP32-based sensor prototype.

**3. Problem statement** — see Section 2.

**4. Objectives** — see Section 2.

**5. Proposed methodology** — controlled experimental data collection (Section 11) → feature engineering incorporating time-fluctuation features (Section 4) → baseline vs. ensemble model comparison → explainability and uncertainty layer → dynamic re-prediction pipeline → optional IoT/CV integration → systematic evaluation (Section 10).

**6. System architecture** — see Sections 3 and 13.

**7. Module list**
Input/Onboarding, Prediction Engine, Dynamic Recompute Trigger, Explainability Module, Uncertainty/Risk Module, IoT Ingestion Service, Computer Vision Service, Inventory & FEFO Module, Alerts/Notifications, Waste Analytics, Recipe Suggestion Engine.

**8. ML methodology** — see Section 4 and 10.

**9. Dataset strategy** — see Section 11.

**10. Evaluation methodology** — see Section 10.

**11. Innovation points** — dynamic re-prediction, explainable + uncertainty-aware output, honest CV limitations, closed-loop waste reduction (Section 2, 16).

**12. Technology stack** — see Section 15.

**13. 4–6 month roadmap** — see Section 14.

**14. Expected results**
- Ensemble model (RF/XGBoost) should meaningfully outperform the linear baseline on MAE/RMSE (target: reduce MAE by 20–40% vs. baseline, exact figures depend on your dataset).
- Ablation should confirm temperature-related features (current + fluctuation) as top contributors, consistent with food science expectations.
- Calibration check should show stated confidence intervals roughly matching empirical coverage.

**15. Future scope**
- Multi-node IoT deployment for full-fridge/shelf monitoring.
- Personalization per household's typical consumption/storage patterns.
- Expanding the CV model to more food categories with a larger labeled dataset.
- Integration with grocery delivery apps for waste-aware reordering.

**16. 2-minute demonstration script**
1. (0:00–0:20) "This is FreshSense — it doesn't just predict expiry once, it tracks it continuously." Open dashboard showing 3 items with current predictions.
2. (0:20–0:50) Select the milk item, show its explainable breakdown (factor contributions, confidence interval, risk level).
3. (0:50–1:20) Trigger a live temperature excursion on the ESP32 prototype; show the dashboard updating the milk's remaining shelf life in real time with an alert firing.
4. (1:20–1:45) Show the waste-analytics view — money saved, FEFO-sorted inventory, a "use soon" recipe suggestion.
5. (1:45–2:00) Close with the model comparison chart (baseline vs. ensemble) to signal the research rigor behind the demo.

**17. 10 Difficult Viva Questions with Strong Answers**

1. *Why not use deep learning for the core prediction?*
   Tabular data of this scale (hundreds to low thousands of samples from controlled experiments) favors tree ensembles, which also give us native, well-validated explainability (SHAP) — a deep net would need far more data and would sacrifice interpretability without a clear accuracy benefit.

2. *How do you know your confidence intervals are trustworthy?*
   We run a calibration check: for held-out data, we measure how often the true remaining shelf life actually falls inside the stated interval, and compare that rate to the claimed confidence level.

3. *What happens if the IoT sensor fails or disconnects?*
   The system falls back to the last known reliable reading combined with elapsed-time decay assumptions, and flags the prediction as lower-confidence until fresh sensor data resumes.

4. *Isn't your dataset too small to generalize?*
   Yes — we're explicit that this is a controlled-experiment, proof-of-concept dataset, not a production-scale one. We mitigate this by combining it with published reference shelf-life values as informative baselines and by being transparent about performance limits in the evaluation section.

5. *Why can't the image-based module confirm food is safe?*
   Because many spoilage risks (bacterial, toxin-based) have no visible signature. We deliberately restrict the CV module to only ever lower confidence, never raise it, to avoid false reassurance — a safety-first design choice.

6. *How is this different from just using the printed expiry date?*
   Printed dates are conservative, batch-level, and static; our system personalizes to the item's actual observed storage history and updates dynamically, which can both catch early spoilage risk and avoid unnecessary early disposal when conditions were favorable.

7. *What's your biggest source of prediction error, and why?*
   Typically food categories with fewer training samples or high individual variability (e.g., delicate fruit) show the highest error — this is confirmed in our stratified error analysis and is an honest limitation we report.

8. *Why Random Forest/XGBoost over a simpler model, given your dataset is small?*
   We compare both — the report shows the linear baseline alongside the ensemble. The ensemble is chosen only where it demonstrably improves metrics via cross-validation; if it didn't, we would report the simpler model as the recommended one. This comparison itself is part of the academic contribution.

9. *How does the system handle conflicting signals (e.g., good sensor readings but a suspicious image)?*
   The risk level takes the more conservative (higher-risk) of the two signals — the CV module can only pull the estimate down, never up, so conflicting signals resolve toward caution rather than averaging away a warning.

10. *What would you do differently with more time/budget?*
    Deploy multiple sensor nodes for multi-location tracking, collect a larger and more diverse dataset across seasons and geographies, and run a real user study to measure actual waste-reduction impact rather than relying on estimated savings.

---

*This plan intentionally keeps the MVP achievable within a semester while giving you clearly labeled "advanced" and "innovation" layers to add as time allows — and an evaluator-ready research and viva story built in from the start.*
