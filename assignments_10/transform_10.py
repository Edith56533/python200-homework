# Video link:https://youtu.be/75QbZEScYd0

import os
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


#  Step 1: Incremental Read 

@task(cache_policy=NO_CACHE)
def read_weather(supabase):
    raw = supabase.table("weather_raw").select("*").execute().data

    enriched = (
        supabase.table("weather_enriched")
        .select("date")
        .execute()
        .data
    )

    enriched_dates = {row["date"] for row in enriched}

    unprocessed = [
        row for row in raw
        if row["date"] not in enriched_dates
    ]

    print("Raw records:", len(raw))
    print("Already enriched:", len(enriched))
    print("Records to process:", len(unprocessed))

    return unprocessed


#  Step 2: ML Transform 

@task(cache_policy=NO_CACHE)
def classify_weather(records):
    if not records:
        print("No new records to classify.")
        return []

    classifier = WeatherClassifier(
        BASE_DIR / "models" / "weather_classifier.pkl"
    )

    predictions = classifier.predict(records)
    enriched = []

    for record, prediction in zip(records, predictions):
        enriched.append({
            "date": record["date"],
            "good_for_running": prediction.label == "good",
            "confidence": prediction.probability
        })

    good_days = sum(
        row["good_for_running"] for row in enriched
    )

    scores = [row["confidence"] for row in enriched]

    print("Good running days:", good_days)
    print(
        f"Probability range: {min(scores):.3f} - {max(scores):.3f}"
    )

    return enriched

#  Step 3: LLM Transform 

SYSTEM_PROMPT = (
    "Write exactly one short sentence recommending whether "
    "to run outdoors based on the weather and the ML prediction. "
    "Respect the prediction and use only the provided weather data. "
    "Do not invent information or include extra commentary."
)

def build_user_message(record, prediction):
    recommendation = (
        "good" if prediction["good_for_running"] else "skip"
    )

    return (
        f"Date: {record['date']}\n"
        f"Maximum temperature: {record['temperature_2m_max']} C\n"
        f"Minimum temperature: {record['temperature_2m_min']} C\n"
        f"Precipitation: {record['precipitation_sum']} mm\n"
        f"Maximum wind speed: {record['wind_speed_10m_max']} km/h\n"
        f"ML prediction: {recommendation}\n"
        f"Probability of good conditions: {prediction['confidence']:.2f}"
    )


@task(cache_policy=NO_CACHE)
def enrich_weather(records, enriched):
    if not enriched:
        print("No new records to enrich.")
        return enriched

    client = OpenAI()

    for i, (record, prediction) in enumerate(
        zip(records, enriched), start=1
    ):
        try:
            response = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {
                        "role": "user",
                        "content": build_user_message(record, prediction)
                    }
                ],
                max_tokens=80,
                temperature=0.2
            )

            summary = (
                response.choices[0].message.content or ""
            ).strip()

            if not summary or not summary.endswith((".", "!", "?")):
                raise ValueError("Incomplete recommendation")

            prediction["llm_summary"] = summary

        except Exception as error:
            print(f"Enrichment failed for {record['date']}: {type(error).__name__}")
            prediction["llm_summary"] = "Recommendation unavailable."

        if i % 50 == 0 or i == len(enriched):
            print(f"Enriched {i}/{len(enriched)} records")

    return enriched

#  Step 4: Load 

@task(cache_policy=NO_CACHE)
def load_enriched(supabase, enriched):
    if not enriched:
        print("No new records to upsert.")
        return

    response = (
        supabase.table("weather_enriched")
        .upsert(enriched, on_conflict="date")
        .execute()
    )

    print("Rows upserted:", len(response.data))

#  Step 5: Verify 

def verify_enriched(supabase):
    response = (
        supabase.table("weather_enriched")
        .select("*", count="exact")
        .order("date")
        .execute()
    )

    rows = response.data

    print("Total enriched rows:", response.count)
    print("\nSample records:")

    for row in rows[:5]:
        print(
            row["date"],
            row["good_for_running"],
            row["confidence"],
            row["llm_summary"]
        )

    good_days = sum(
        row["good_for_running"] for row in rows
    )

    print("\nGood running days:", good_days)

# The recommendations matched the model's predictions, but they were very generic. January 4 had moderate temperatures, no rain, and low wind speeds, so the recommendation to run outdoors made sense. January 2 had higher temperatures and stronger winds, but the recommendation only said not to run outdoors without explaining why. A more specific prompt requiring a weather-related reason could improve the recommendations.

#  Prefect Orchestration 

@flow(log_prints=True)
def weather_transform():
    supabase = get_client()

    records = read_weather(supabase)
    enriched = classify_weather(records)
    enriched = enrich_weather(records, enriched)
    load_enriched(supabase, enriched)
    verify_enriched(supabase)


if __name__ == "__main__":
    weather_transform()

#  Step 8: Reflection 

# My classifier was trained using weather data from Eagle Pass, which is also the city I used in Week 9. If I used data from a different city, the predictions might be less accurate because weather patterns can vary by location. The LLM adds a recommendation but does not change the classifier's prediction. This keeps the prediction consistent, although an incorrect prediction could still lead to a poor recommendation. When processing 50000 records, my main concerns would be API costs and processing time. I would use incremental processing and batch requests to reduce unnecessary API calls and improve efficiency.