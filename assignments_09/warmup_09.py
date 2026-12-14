import os
from dotenv import load_dotenv
from supabase import create_client
from datetime import date

#  Supabase Connection 

# Q1
# Supabase needs the project URL and API key, which can be found in the project dashboard. They should be stored in environment variables instead of the source code to avoid exposing credentials.

# Q2
def get_client():
    load_dotenv()
    url = os.getenv("SUPABASE_URL")
    key = os.getenv("SUPABASE_KEY")
    if not url or not key:
        raise ValueError("Missing SUPABASE_URL or SUPABASE_KEY")
    return create_client(url, key)

# Q3
# RLS controls which rows users can access or modify. We disabled it for this course to make database access simpler. I would keep it enabled in applications that store private information, such as medical records.

#  supabase-py CRUD 

# Q1
def insert_test_record(supabase):
    record = {
        "date": date.today().isoformat(),
        "temperature_2m_max": 22.0,
        "temperature_2m_min": 10.0,
        "precipitation_sum": 0.0,
        "wind_speed_10m_max": 15.0
    }
    response = supabase.table("weather_raw").insert(record).execute()
    print("Inserted:", response.data)

# Running this twice would cause a duplicate primary key error because the date already exists. Using upsert with on_conflict="date" would prevent this error.

# Q2
def get_records_by_date_range(supabase, start, end):
    response = (
        supabase.table("weather_raw")
        .select("*")
        .gte("date", start)
        .lte("date", end)
        .execute()
    )
    return response.data

# Q3

# Insert adds a new record, while upsert adds a record or updates it if it already exists. I would use insert for a new customer and upsert for weather data that may already exist.
def safe_upsert(supabase, records):
    response = (
        supabase.table("weather_raw")
        .upsert(records, on_conflict="date")
        .execute()
    )
    print("Rows affected:", len(response.data))

#  Idempotency 

# Q1
# Idempotency allows a pipeline to run multiple times without creating duplicate records. If a pipeline crashes halfway through, restarting it could duplicate the records that were already loaded.

if __name__ == "__main__":
    supabase = get_client()
    print("Connection successful!")
    insert_test_record(supabase)
    today = date.today().isoformat()
    records = get_records_by_date_range(
        supabase, today, today
    )
    print("Records found:", records)
    safe_upsert(supabase, records)

    