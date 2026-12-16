# Video link: https://youtu.be/Jrl81M3qC1Y

import os
import requests
from pathlib import Path
from dotenv import load_dotenv
from supabase import create_client
from openai import OpenAI
from weather_model.classifier import WeatherClassifier
from prefect import task, flow
from prefect.cache_policies import NO_CACHE

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

def get_client():
    url = os.getenv("SUPABASE_URL")
    key = os.getenv("SUPABASE_KEY")
    if not url or not key:
        raise ValueError("Missing Supabase credentials")
    return create_client(url, key)

# Task 1: Extract

@task(retries=2, retry_delay_seconds=10, cache_policy=NO_CACHE)
def extract():
    url = "https://archive-api.open-meteo.com/v1/archive"
    params = {
        "latitude": 28.71,
        "longitude": -100.50,
        "start_date": "2023-01-01",
        "end_date": "2023-12-31",
        "daily": [
            "temperature_2m_max",
            "temperature_2m_min",
            "precipitation_sum",
            "wind_speed_10m_max"
        ],
        "timezone": "America/Chicago"
    }
    response = requests.get(url, params=params, timeout=30)
    response.raise_for_status()
    data = response.json()["daily"]
    records = []
    for i in range(len(data["time"])):
        records.append({
            "date": data["time"][i],
            "temperature_2m_max": data["temperature_2m_max"][i],
            "temperature_2m_min": data["temperature_2m_min"][i],
            "precipitation_sum": data["precipitation_sum"][i],
            "wind_speed_10m_max": data["wind_speed_10m_max"][i]
        })
    print("City: Eagle Pass, Texas")
    print("Records extracted:", len(records))
    return records

# Task 2: Load Raw

@task(retries=2, retry_delay_seconds=5, cache_policy=NO_CACHE)
def load_raw(supabase, records):
    response = (
        supabase.table("weather_raw")
        .upsert(records, on_conflict="date")
        .execute()
    )
    print("Raw records upserted:", len(response.data))

# Task 3: Transform

@task(cache_policy=NO_CACHE)
def transform(supabase):
    raw = supabase.table("weather_raw").select("*").execute().data
    enriched = (
        supabase.table("weather_enriched")
        .select("date")
        .execute()
        .data
    )
    enriched_dates = {row["date"] for row in enriched}
    records = [
        row for row in raw
        if row["date"] not in enriched_dates
    ]
    print("Raw records:", len(raw))
    print("Already enriched:", len(enriched_dates))
    print("Records to process:", len(records))
    if not records:
        print("No new records to transform.")
        return []
    classifier = WeatherClassifier(
        BASE_DIR / "models" / "weather_classifier.pkl"
    )
    predictions = classifier.predict(records)
    client = OpenAI()
    enrichment_records = []
    for i, (record, prediction) in enumerate(
        zip(records, predictions), start=1
    ):
        try:
            response = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {
                        "role": "system",
                        "content": (
                            "Write one short sentence recommending "
                            "whether to run outdoors. Respect the ML "
                            "prediction and explain why using the "
                            "provided weather data."
                        )
                    },
                    {
                        "role": "user",
                        "content": (
                            f"Date: {record['date']}\n"
                            f"Max temperature: {record['temperature_2m_max']} C\n"
                            f"Min temperature: {record['temperature_2m_min']} C\n"
                            f"Precipitation: {record['precipitation_sum']} mm\n"
                            f"Wind speed: {record['wind_speed_10m_max']} km/h\n"
                            f"ML prediction: {prediction.label}"
                        )
                    }
                ],
                max_tokens=80,
                temperature=0.2
            )
            summary = (response.choices[0].message.content or "").strip()
            if not summary or not summary.endswith((".", "!", "?")):
                raise ValueError("Incomplete recommendation")
        except Exception as error:
            print(f"Enrichment failed for {record['date']}: {type(error).__name__}")
            summary = "Recommendation unavailable."
        enrichment_records.append({
            "date": record["date"],
            "good_for_running": prediction.label == "good",
            "confidence": prediction.probability,
            "llm_summary": summary
        })
        if i % 50 == 0 or i == len(records):
            print(f"Enriched {i}/{len(records)} records")
    return enrichment_records

# Task 4: Load Enriched

@task(retries=2, retry_delay_seconds=5, cache_policy=NO_CACHE)
def load_enriched(supabase, enrichment_records):
    if not enrichment_records:
        print("No new records to upsert.")
        return
    response = (
        supabase.table("weather_enriched")
        .upsert(enrichment_records, on_conflict="date")
        .execute()
    )
    print("Enriched records upserted:", len(response.data))

# Prefect Orchestration

@flow(log_prints=True)
def weather_etl():
    supabase = get_client()
    records = extract()
    load_raw(supabase, records)
    enrichment_records = transform(supabase)
    load_enriched(supabase, enrichment_records)
    print("Weather ETL pipeline completed successfully.")

if __name__ == "__main__":
    weather_etl()