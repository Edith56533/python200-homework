from prefect import task, get_run_logger

# Prefect Orchestration

# Question 1
# A task performs an individual operation, while a flow organizes and runs the tasks. I would not decorate the temperature conversion function with @task because it is a simple calculation that does not require monitoring or retries.

# Question 2
# @task(retries=3, retry_delay_seconds=30)

# Question 3
# I would open the failed transform task in the Prefect UI and check its logs. I would expect to find an error message and traceback showing what caused the task to fail.


# Production Patterns

# Question 1
# raise_for_status() raises an error when an API request fails. If the API returns a 500 error, the pipeline stops unless a retry succeeds. Simply printing an error allows the pipeline to continue even though the request failed.

# Question 2
# Upsert prevents duplicate records by updating existing rows and adding new ones. Using insert instead would cause an error if the date already exists.

# Question 3
@task
def load_enriched(enrichment_records: list):
    get_run_logger().info(f"Upserted {len(enrichment_records)} enrichment records.")

# Question 4
# The incremental check skips records that have already been processed. Without it, the pipeline would take longer, cost more in API calls, and could overwrite existing recommendations with different ones.