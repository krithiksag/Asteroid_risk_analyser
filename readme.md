#  NASA Asteroid Risk Analyzer

 **Live App:**  
 [Launch Streamlit App](https://asteroidriskanalyser-sdrfqh5csjmzmu4vqn9chl.streamlit.app/)

---

##  Project Overview
The **NASA Asteroid Risk Analyzer** predicts potential asteroid risks using **NASA’s NeoWs API**, a **Machine Learning model**, and **MongoDB Atlas** — visualized interactively through **Streamlit** and summarized using an **LLM (Groq API)**.

This project combines **real-time space data**, **AI-based risk prediction**, and **LLM-generated reports** to deliver clear and insightful asteroid risk assessments.

---

##  Part 1 — Model Training Pipeline

###  Objective
Train a machine learning model that can predict an **asteroid risk score** based on NASA’s asteroid parameters.

###  Steps
1. **Fetch Asteroid Data** using the [NASA NeoWs Browse API](https://api.nasa.gov/neo/rest/v1/neo/browse?api_key=DEMO_KEY)
2. **Feature Engineering**
   - Diameter (m)  
   - Velocity (km/h)  
   - Miss Distance (km)  
   - Absolute Magnitude (H)  
   - Hazard Flag (0 or 1)
3. **Compute a Custom Risk Score**
   ```python
   df["risk_score"] = (
       df["diameter_m"] * df["velocity_kmh"] / df["miss_distance_km"]
   ) * (1 + 0.2 * df["is_hazardous_numeric"])
Train Multiple Regression Models

Linear Regression

Ridge / Lasso

Random Forest

Gradient Boosting

XGBoost

SVR

Evaluate & Save Best Model

Metrics: R² and MAE


Output

asteroid_data_with_risk.csv

best_asteroid_risk_model.pkl

## Part 2 — Streamlit Application
# Objective
Interactive web app for:

Fetching real-time asteroid data from NASA

Predicting asteroid risk scores

Syncing data with MongoDB Atlas

Generating LLM-powered comparative summaries

# Key Features
 Date Picker: Choose a specific date to analyze

 Asteroid Count: Specify how many asteroids to fetch

 Risk Prediction: Uses your trained ML model

 MongoDB Integration: Automatically updates and syncs data

 Groq LLM: Creates comparative summaries of asteroid risks

 LangSmith Logging: Tracks LLM interactions

# Workflow
Fetch Data from NASA API

Predict Risk Scores


Check & Update MongoDB

If asteroid exists → Update

Else → Insert as new document

Generate Comparative LLM Report


# Display

Ranked table of asteroid risks

AI-generated summary
##  Project Screenshots

###  Streamlit App Interface
![Streamlit UI](assets/streamlit_app_ui.png)

###  Risk Score Table
![Risk Table](assets/risk_table.png)

###  AI Summary Output
![AI Summary](assets/ai_summary_output.png)

### Manual Input
![User Input](assets/manual.png)



# Technologies Used
Python

Streamlit

Scikit-learn

Pandas / NumPy

MongoDB Atlas

Groq API

LangSmith

NASA NeoWs API

 Deployment
 Launch App:
 https://asteroidriskanalyser-sdrfqh5csjmzmu4vqn9chl.streamlit.app/

👨‍💻 Author
Krithik Sagala