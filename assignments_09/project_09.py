# Video link: https://youtu.be/vEdLZHtWTU4

import requests
from warmup_09 import get_client


#  Step 1: Extract 

def extract_weather():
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

    print("City: Eagle Pass, Texas")
    print("Days retrieved:", len(data["time"]))
    return data

#  Step 2: Transform 

def transform_weather(data):
    records = []

    for i in range(len(data["time"])):
        record = {
            "date": data["time"][i],
            "temperature_2m_max": data["temperature_2m_max"][i],
            "temperature_2m_min": data["temperature_2m_min"][i],
            "precipitation_sum": data["precipitation_sum"][i],
            "wind_speed_10m_max": data["wind_speed_10m_max"][i]
        }

        records.append(record)

    print("Records created:", len(records))
    print("First record:", records[0])
    print("Last record:", records[-1])

    return records

# I expected 365 records because 2023 was not a leap year, and the API returned all 365. Missing records could be caused by unavailable API data.

#  Step 3: Load 

def load_weather(supabase, records):
    response = (
        supabase.table("weather_raw")
        .upsert(records, on_conflict="date")
        .execute()
    )

    print("Rows upserted:", len(response.data))


#  Step 4: Verify 

def verify_weather(supabase):
    response = (
        supabase.table("weather_raw")
        .select("*", count="exact")
        .order("date")
        .execute()
    )

    rows = response.data

    print("Total rows:", response.count)
    print("Earliest date:", rows[0]["date"])
    print("Latest date:", rows[-1]["date"])

    for row in rows:
        if row["date"] == "2023-07-04":
            print("July 4 record:", row)
            break

if __name__ == "__main__":
    supabase = get_client()
    data = extract_weather()
    records = transform_weather(data)
    load_weather(supabase, records)
    verify_weather(supabase)

# Both runs resulted in 366 total rows. This confirms that upsert prevents duplicate records and makes the pipeline idempotent.