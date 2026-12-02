from pathlib import Path
import os
import matplotlib

matplotlib.use("Agg")

import pandas as pd
from scipy.stats import pearsonr
from dotenv import load_dotenv
from smolagents import CodeAgent, OpenAIServerModel, tool

load_dotenv()
api_key = os.getenv("OPENAI_API_KEY")

DATA_DIR = Path("happiness_project")
OUTPUT_DIR = Path("outputs")
OUTPUT_DIR.mkdir(exist_ok=True)

df = None

# Task 1 - Define tools

COLUMN_NAMES = {
    "Country": "country",
    "Regional indicator": "region",
    "Happiness score": "happiness_score",
    "Ladder score": "happiness_score",
    "GDP per capita": "gdp_per_capita",
}
@tool
def load_happiness_data() -> dict:
    """Load and combine the World Happiness datasets from 2015 to 2024.
    Returns:
        A dictionary containing the shape and column names of the dataset.
    """
    global df
    frames = []
    for path in sorted(DATA_DIR.glob("world_happiness_*.csv")):
        year_df = pd.read_csv(path, sep=";", decimal=",")
        year_df = year_df.rename(columns=COLUMN_NAMES)
        year_df["year"] = int(path.stem.split("_")[-1])
        frames.append(year_df)
    if not frames:
        return {"error": "No happiness CSV files were found."}
    df = pd.concat(frames, ignore_index=True)
    return {
        "shape": df.shape,
        "columns": df.columns.tolist(),
    }
@tool
def summarize_column(column: str) -> dict:
    """Return descriptive statistics for a column.
    Args:
        column: Name of the column to summarize.
    Returns:
        A dictionary of descriptive statistics or an error.
    """
    if df is None:
        return {"error": "No data has been loaded."}
    if column not in df.columns:
        return {"error": f"Column '{column}' was not found."}
    return df[column].describe().to_dict()
@tool
def compute_correlation(col1: str, col2: str) -> dict:
    """Compute the Pearson correlation between two numeric columns.
    Args:
        col1: Name of the first column.
        col2: Name of the second column.
    Returns:
        A dictionary containing the correlation coefficient and p-value.
    """
    if df is None:
        return {"error": "No data has been loaded."}
    if col1 not in df.columns or col2 not in df.columns:
        return {"error": "One or both columns were not found."}
    if not pd.api.types.is_numeric_dtype(df[col1]):
        return {"error": f"Column '{col1}' is not numeric."}
    if not pd.api.types.is_numeric_dtype(df[col2]):
        return {"error": f"Column '{col2}' is not numeric."}
    data = df[[col1, col2]].dropna()
    if len(data) < 2:
        return {"error": "Not enough data to calculate correlation."}
    if data[col1].nunique() < 2 or data[col2].nunique() < 2:
        return {"error": "Correlation requires variation in both columns."}
    r, p = pearsonr(data[col1], data[col2])
    return {
        "col1": col1,
        "col2": col2,
        "pearson_r": round(float(r), 4),
        "p_value": round(float(p), 4),
    }
@tool
def get_top_n_countries(column: str, year: int, n: int = 5) -> dict:
    """Return the top countries ranked by a column for a specific year.
    Args:
        column: Column used to rank the countries.
        year: Year to analyze.
        n: Number of countries to return.
    Returns:
        A dictionary containing the top countries or an error.
    """
    if df is None:
        return {"error": "No data has been loaded."}
    if column not in df.columns:
        return {"error": f"Column '{column}' was not found."}
    if not pd.api.types.is_numeric_dtype(df[column]):
        return {"error": "The ranking column must be numeric."}
    if year not in df["year"].values:
        return {"error": f"No data found for {year}."}
    if n <= 0:
        return {"error": "The number of countries must be positive."}
    year_data = df[df["year"] == year]
    top_countries = (
        year_data[["country", column]]
        .dropna()
        .sort_values(by=column, ascending=False)
        .head(n)
    )
    return {
        "year": year,
        "top_countries": top_countries.to_dict(orient="records"),
    }

# Task 2 - Build the agent

model = OpenAIServerModel(
    api_key=api_key,
    model_id="gpt-4o-mini",
)
SYSTEM_PROMPT = """
You are a data analyst assistant for the World Happiness dataset.
Use the available tools for loading data, summarizing columns,
computing correlations, and ranking countries.
Write Python code directly only when the tools are not sufficient,
such as creating custom plots or performing additional analysis.
Only claim results that were actually calculated.
A p-value rounded to zero should not be reported as exactly zero.
Keep answers short and student-friendly.
"""
agent = CodeAgent(
    tools=[
        load_happiness_data,
        summarize_column,
        compute_correlation,
        get_top_n_countries,
    ],
    model=model,
    instructions=SYSTEM_PROMPT,
    additional_authorized_imports=[
        "pandas",
        "matplotlib.pyplot",
        "scipy.stats",
    ],
    max_steps=8,
)


# Task 3 - Guided queries

if __name__ == "__main__":
    queries = [
        "Load the happiness data and tell me its shape and column names.",
        "Summarize the happiness_score column.",
        "What is the correlation between gdp_per_capita and happiness_score? Is it statistically significant?",
        "Show me the top 5 happiest countries in 2020.",
        "Plot happiness_score over the years as a line chart, with one line per region. Save the plot to outputs/happiness_by_region.png.",
    ]
    for query in queries:
        print(f"\n--- Query: {query} ---")
        response = agent.run(
            query,
            reset=False,
            additional_args={"df": df},
        )
        print(response)
    print("\n--- Plot verification ---")
    print(
        "Plot saved:",
        (OUTPUT_DIR / "happiness_by_region.png").exists()
    )

    # Task 4 - My own questions

    print("\n--- My Query 1 ---")
    my_query_1 = "Use get_top_n_countries to find the top 10 happiest countries in 2024."
    response_1 = agent.run(
        my_query_1,
        reset=False,
        additional_args={"df": df},
    )
    print(response_1)
    # The agent used the ranking tool to find the ten happiest countries in 2024.
    print("\n--- My Query 2 ---")
    my_query_2 = """
    Compare the happiness scores of Austria, Finland, and the United States
    from 2015 to 2024. Calculate the change in happiness score for each country
    between those years and create a line chart comparing their trends.
    Save the chart to outputs/country_comparison.png.
    """
    response_2 = agent.run(
        my_query_2,
        reset=False,
        additional_args={"df": df},
    )
    print(response_2)
        # The agent generated its own code to compare the countries, calculate the changes in happiness scores, and create a line chart.
    print(
        "Comparison plot saved:",
        (OUTPUT_DIR / "country_comparison.png").exists()
    )

#  Reflection 

# 1. The agent reported a positive correlation of 0.6313 and correctly identified it as statistically significant. However, it reported the p-value as 0.0 without explaining that it was rounded.

# 2. I was surprised that the agent could recognize its own coding mistakes and correct them without my help. It initially treated a dictionary as a DataFrame but was able to recover and complete the task.

# 3. I would add a tool that compares happiness scores between countries over time. This would make it easier to identify trends without requiring the agent to generate new code each time.