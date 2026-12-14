import time


#  ML vs. LLM in Pipelines 

# Q1
# The ML classifier predicts whether a day is good for running, while the LLM explains the prediction in natural language. The classifier was trained to recognize patterns in weather data, while the LLM is designed to generate text. Swapping them could produce inconsistent predictions, and the classifier cannot generate recommendations.

# Q2
# I would use deterministic code to convert a date to a day of the week because it follows fixed rules.
# I would use an LLM to classify job postings because it can understand freeform text.
# I would use a trained ML model to predict customer churn because labeled training data is available.
# I would use deterministic code to normalize known city names because they can be mapped consistently.
# I would use deterministic code to sum revenue because it requires a simple calculation.

# Q3
# Incremental processing means only processing records that have not been processed before. Reprocessing all 365 records would increase API costs and could overwrite existing recommendations with different results.


#  Prompt Design 

# Q1
system_prompt = (
    "Write exactly two sentences. "
    "The first sentence must state whether the day is good for running "
    "based on the model's prediction. "
    "The second sentence must explain why using the provided weather data."
)

# The validation logic would need to check for exactly two complete sentences instead of one.


# Q2
def call_with_retry(client, messages, max_retries=3):
    for attempt in range(max_retries + 1):
        try:
            return client.chat.completions.create(
                model="gpt-4o-mini",
                messages=messages
            )
        except Exception:
            if attempt < max_retries:
                time.sleep(2)

    return None

# I would use this in a production pipeline to handle temporary API errors without stopping the entire process.