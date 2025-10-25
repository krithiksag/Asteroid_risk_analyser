# ------------------------------
# NASA Asteroid Risk Analyzer with MongoDB + Manual Input
# ------------------------------

import streamlit as st
import os
import requests
import pandas as pd
import joblib
from datetime import datetime
from dotenv import load_dotenv
from pymongo import MongoClient
from groq import Groq
from langsmith import Client

# ------------------------------
# 1️⃣ Load environment variables
# ------------------------------
load_dotenv()
API_KEY = os.getenv("API_KEY")
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
LANGSMITH_API_KEY = os.getenv("LANGSMITH_API_KEY")
MONGO_USER = os.getenv("MONGO_USER")
MONGO_PASS = os.getenv("MONGO_PASS")
MONGO_CLUSTER = os.getenv("MONGO_CLUSTER")
MONGO_DB = os.getenv("MONGO_DB")

# ------------------------------
# 2️⃣ Connect to MongoDB
# ------------------------------
mongo_uri = f"mongodb+srv://{MONGO_USER}:{MONGO_PASS}@{MONGO_CLUSTER}.mongodb.net/{MONGO_DB}?retryWrites=true&w=majority"
client = MongoClient(mongo_uri)
db = client[MONGO_DB]
asteroid_col = db["asteroids"]

# ------------------------------
# 3️⃣ Initialize Groq & LangSmith
# ------------------------------
groq_client = Groq(api_key=GROQ_API_KEY)
langsmith_client = Client(api_key=LANGSMITH_API_KEY)

# ------------------------------
# 4️⃣ Load trained risk model
# ------------------------------
model = joblib.load("best_asteroid_risk_model.pkl")

# ------------------------------
# 5️⃣ Streamlit UI
# ------------------------------
st.title("🚀 NASA Asteroid Risk Analyzer")
st.write("Fetch asteroids for a selected date or enter manually, predict risk scores, and view a comparative summary.")
# ------------------------------
# Display the asteroid with the highest risk score so far
# ------------------------------
highest_risk_asteroid = asteroid_col.find_one(sort=[("predicted_risk_score", -1)])
if highest_risk_asteroid:
    st.header("🚨 Highest Risk Asteroid So Far")
    st.write(f"**Name:** {highest_risk_asteroid['name']}")
    st.write(f"**Hazard Status:** {'Hazardous' if highest_risk_asteroid['is_hazardous_numeric'] == 1 else 'Non-Hazardous'}")
    st.write(f"**Diameter (m):** {highest_risk_asteroid['diameter_m']}")
    st.write(f"**Velocity (km/h):** {highest_risk_asteroid['velocity_kmh']}")
    st.write(f"**Miss Distance (km):** {highest_risk_asteroid['miss_distance_km']}")
    st.write(f"**Predicted Risk Score:** {highest_risk_asteroid['predicted_risk_score']:.6f}")

# User selects date
selected_date = st.date_input("Select date for asteroid data:", value=datetime.today())
date_str = selected_date.strftime("%Y-%m-%d")

# Number of asteroids
num_asteroids = st.number_input(
    "Number of asteroids:",
    min_value=1,
    value=5,
    step=1
)

# Manual input checkbox
manual_input = st.checkbox("Manually enter asteroid parameters?")

manual_asteroids = []
if manual_input:
    st.write(f"Enter asteroid data manually (up to {num_asteroids} entries)")
    for i in range(num_asteroids):
        st.subheader(f"Asteroid #{i+1}")
        name = st.text_input(f"Name #{i+1}", value=f"Asteroid_{i+1}", key=f"name_{i}")
        diameter = st.number_input(f"Diameter (m) #{i+1}", min_value=0.0, value=100.0, step=1.0, key=f"diameter_{i}")
        velocity = st.number_input(f"Velocity (km/h) #{i+1}", min_value=0.0, value=50000.0, step=100.0, key=f"velocity_{i}")
        miss_distance = st.number_input(f"Miss distance (km) #{i+1}", min_value=0.0, value=750000.0, step=1000.0, key=f"miss_{i}")
        magnitude = st.number_input(f"Absolute magnitude (H) #{i+1}", min_value=0.0, value=22.0, step=0.1, key=f"mag_{i}")
        hazardous = st.selectbox(f"Hazardous? #{i+1}", options=[0,1], format_func=lambda x: "Non-Hazardous" if x==0 else "Hazardous", key=f"haz_{i}")
        manual_asteroids.append({
            "name": name,
            "diameter_m": diameter,
            "velocity_kmh": velocity,
            "miss_distance_km": miss_distance,
            "absolute_magnitude_h": magnitude,
            "is_hazardous_numeric": hazardous
        })

# ------------------------------
# Fetch & Analyze Button
# ------------------------------
if st.button("Fetch & Analyze Asteroids"):

    if manual_input:
        # ------------------------------
        # Manual input mode (no DB)
        # ------------------------------
        asteroid_df = pd.DataFrame(manual_asteroids)
        if asteroid_df.empty:
            st.warning("No manual asteroid data entered.")
            st.stop()
        st.success(f"Analyzing {len(asteroid_df)} manually entered asteroids...")

    else:
        # ------------------------------
        # Fetch from NASA API and update DB
        # ------------------------------
        st.info(f"Fetching asteroid data for {date_str} from NASA API...")
        url = "https://api.nasa.gov/neo/rest/v1/feed"
        params = {"start_date": date_str, "end_date": date_str, "api_key": API_KEY}
        response = requests.get(url, params=params)
        data = response.json()
        
        if "near_earth_objects" not in data:
            st.error("Failed to fetch data from NASA API. Check API key or date.")
            st.stop()

        # ------------------------------
        # Limit total number of asteroids properly
        # ------------------------------
        all_asteroids = []
        for date in sorted(data["near_earth_objects"].keys(), reverse=True):
            for asteroid in data["near_earth_objects"][date]:
                if asteroid["close_approach_data"]:
                    approach = asteroid["close_approach_data"][0]
                    all_asteroids.append({
                        "name": asteroid["name"],
                        "diameter_m": float(asteroid["estimated_diameter"]["meters"]["estimated_diameter_max"]),
                        "velocity_kmh": float(approach["relative_velocity"]["kilometers_per_hour"]),
                        "miss_distance_km": float(approach["miss_distance"]["kilometers"]),
                        "absolute_magnitude_h": float(asteroid["absolute_magnitude_h"]),
                        "is_hazardous_numeric": int(asteroid["is_potentially_hazardous_asteroid"])
                    })

                    # ✅ Stop if total asteroids reach the limit
                    if len(all_asteroids) >= num_asteroids:
                        break
            if len(all_asteroids) >= num_asteroids:
                break

        asteroid_df = pd.DataFrame(all_asteroids)
        if asteroid_df.empty:
            st.warning("No asteroids found for this date.")
            st.stop()
        st.success(f"Fetched {len(asteroid_df)} asteroids from NASA API.")

        # ------------------------------
        # Update MongoDB
        # ------------------------------
        updated_count, inserted_count = 0, 0
        feature_cols = ["diameter_m", "velocity_kmh", "miss_distance_km", "absolute_magnitude_h", "is_hazardous_numeric"]
        asteroid_df["predicted_risk_score"] = model.predict(asteroid_df[feature_cols])

        for _, row in asteroid_df.iterrows():
            existing = asteroid_col.find_one({"name": row["name"]})
            if existing:
                diff = any(existing[col] != row[col] for col in feature_cols)
                if diff:
                    asteroid_col.update_one({"name": row["name"]}, {"$set": row.to_dict()})
                    updated_count += 1
            else:
                asteroid_col.insert_one(row.to_dict())
                inserted_count += 1

        st.write(f"✅ Updated {updated_count} asteroids in DB.")
        st.write(f"✅ Inserted {inserted_count} new asteroids into DB.")

    # ------------------------------
    # Predict risk scores for manual mode
    # ------------------------------
    if manual_input:
        feature_cols = ["diameter_m", "velocity_kmh", "miss_distance_km", "absolute_magnitude_h", "is_hazardous_numeric"]
        asteroid_df["predicted_risk_score"] = model.predict(asteroid_df[feature_cols])

    # ------------------------------
    # Summary Table
    # ------------------------------
    asteroid_df["Hazard Status"] = asteroid_df["is_hazardous_numeric"].apply(lambda x: "Hazardous" if x==1 else "Non-Hazardous")
    summary_df = asteroid_df[["name","Hazard Status","diameter_m","velocity_kmh","miss_distance_km","predicted_risk_score"]].sort_values(by="predicted_risk_score", ascending=False)
    st.header("🪐 Asteroid Risk Comparison")
    st.dataframe(summary_df.style.format({"predicted_risk_score":"{:.6f}"}))

    # ------------------------------
    # Generate comparative report via Groq
    # ------------------------------
    prompt = f"""
You are a NASA asteroid analyst. Generate a concise comparative report
for the following {len(summary_df)} asteroids:

{summary_df.to_dict(orient='records')}

Include:
- Overall summary
- Top hazards
- Observations & recommendations
"""
    completion = groq_client.chat.completions.create(
        model="openai/gpt-oss-20b",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.4
    )
    report = completion.choices[0].message.content.strip()

    # ------------------------------
    # Log to LangSmith
    # ------------------------------
    dataset_name = "asteroid_risk_reports"
    try:
        dataset = langsmith_client.read_dataset(dataset_name=dataset_name)
    except:
        dataset = langsmith_client.create_dataset(name=dataset_name)

    langsmith_client.create_example(
        dataset_id=dataset.id,
        inputs={"prompt": prompt},
        outputs={"report": report}
    )

    st.header("📝 Comparative Risk Report")
    st.markdown(report)
    st.success("✅ Report generated and logged to LangSmith successfully.")
