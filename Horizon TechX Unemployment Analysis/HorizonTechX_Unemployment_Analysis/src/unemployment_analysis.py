"""
==============================================================================
 UNEMPLOYMENT ANALYSIS USING PYTHON - PRODUCTION SCRIPT
==============================================================================
Project     : HorizonTechX - Data Science Internship - Task 2
Author      : Divyam Parashar
             Bachelor of Technology, Computer Science & Engineering (Data Science)
Description : Analyzes an unemployment dataset - cleans it, explores it,
              studies the impact of COVID-19 (if date information is
              available), and produces a written summary report.

IMPORTANT DESIGN NOTE:
    The internship brief states a dataset will be provided, but does not
    guarantee fixed column names. This script NEVER assumes a column is
    called exactly "Unemployment Rate" or "State" - instead it searches
    for likely candidate columns by keyword, and gracefully explains and
    skips any analysis step it cannot perform, rather than crashing.

How to run:
    python src/unemployment_analysis.py
==============================================================================
"""

# ------------------------------------------------------------------------
# 1. IMPORT LIBRARIES
# ------------------------------------------------------------------------
# pandas    -> load and manipulate the dataset as a table
# numpy     -> numerical operations (used for statistics)
# matplotlib/seaborn -> create charts
# pathlib   -> build file paths safely on any operating system
# warnings  -> silence noisy library warnings that don't affect results
# datetime  -> stamp the report with today's date
# ------------------------------------------------------------------------
import warnings
warnings.filterwarnings("ignore")

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path
from datetime import datetime

BASE_DIR = Path(__file__).resolve().parent.parent
DATASET_DIR = BASE_DIR / "dataset"
OUTPUTS_DIR = BASE_DIR / "outputs"
OUTPUTS_DIR.mkdir(exist_ok=True)

sns.set_style("whitegrid")
plt.rcParams["figure.dpi"] = 110

AUTHOR_NAME = "Divyam Parashar"
AUTHOR_DEGREE = "Bachelor of Technology, Computer Science & Engineering (Data Science)"
PROJECT_NAME = "Unemployment Analysis Using Python (HorizonTechX Data Science Internship)"


# ------------------------------------------------------------------------
# 2. LOAD DATASET (auto-discovers the file - never a hardcoded path)
# ------------------------------------------------------------------------
def find_dataset_file():
    """
    Searches the dataset/ folder for a CSV, Excel, or TSV file.
    Returns the path to use, or None if nothing usable was found.
    """
    candidates = (
        list(DATASET_DIR.glob("*.csv"))
        + list(DATASET_DIR.glob("*.xlsx"))
        + list(DATASET_DIR.glob("*.xls"))
        + list(DATASET_DIR.glob("*.tsv"))
    )

    if not candidates:
        print("No dataset found inside dataset folder.")
        return None

    if len(candidates) > 1:
        print("Multiple dataset files found:")
        for f in candidates:
            print(" -", f.name)
        print(f"Using the first one: {candidates[0].name}")

    return candidates[0]


def load_data(path: Path):
    """Loads a CSV, TSV, or Excel file based on its extension."""
    if path is None:
        return None

    suffix = path.suffix.lower()
    if suffix == ".csv":
        df = pd.read_csv(path)
    elif suffix == ".tsv":
        df = pd.read_csv(path, sep="\t")
    elif suffix in (".xlsx", ".xls"):
        df = pd.read_excel(path)
    else:
        print(f"Unsupported file type: {suffix}")
        return None

    print(f"Loaded dataset: {path.name}  |  Shape: {df.shape}")
    return df


# ------------------------------------------------------------------------
# 3. AUTOMATIC COLUMN DETECTION
# ------------------------------------------------------------------------
def _find_column_by_keywords(columns, keyword_tiers):
    """
    Searches column names (case-insensitive) for keywords, tier by tier.
    The first tier that finds ANY match wins (so more specific keywords
    like "unemployment" are preferred over generic ones like "rate").
    Returns the first matching column name, or None if nothing matches.
    """
    lower_map = {c: c.lower() for c in columns}
    for tier in keyword_tiers:
        matches = [c for c in columns if any(k in lower_map[c] for k in tier)]
        if matches:
            return matches[0]
    return None


def detect_columns(df: pd.DataFrame) -> dict:
    """
    Automatically detects the date column, the region/state column, and
    the unemployment-rate column, without assuming any fixed names.
    Prints a clear message for anything it could not detect.
    """
    columns = list(df.columns)

    date_col = _find_column_by_keywords(
        columns, [["date"], ["month", "year", "time", "timestamp"]]
    )
    region_col = _find_column_by_keywords(
        columns, [["state", "region", "province"], ["area", "location", "district"]]
    )
    unemployment_col = _find_column_by_keywords(
        columns, [["unemployment"], ["jobless"], ["rate", "percentage", "percent", "employment"]]
    )

    print("Detected columns:")
    print(f"  Date column          : {date_col if date_col else 'NOT FOUND'}")
    print(f"  Region/State column  : {region_col if region_col else 'NOT FOUND'}")
    print(f"  Unemployment column  : {unemployment_col if unemployment_col else 'NOT FOUND'}")

    return {"date": date_col, "region": region_col, "unemployment": unemployment_col}


# ------------------------------------------------------------------------
# 4. DATA CLEANING
# ------------------------------------------------------------------------
def clean_data(df: pd.DataFrame, detected: dict):
    """
    Cleans the dataset:
        - trims whitespace from column names and text values
        - removes duplicate rows
        - converts the detected date column to real datetime values
        - converts the detected unemployment column to numeric
        - fills missing numeric values with the column median

    Every step is explained via a printed message, and every step
    checks whether the relevant column was actually detected before
    trying to use it - so this never crashes on an unexpected dataset.
    """
    shape_before = df.shape

    # Trim whitespace from column names (a very common real-world issue)
    df.columns = [c.strip() for c in df.columns]
    # Re-detect columns in case trimming changed a name that keyword search needs
    for key in list(detected.keys()):
        if detected[key] is not None:
            detected[key] = detected[key].strip()

    # Trim whitespace from all text (object) columns
    text_cols = df.select_dtypes(include="object").columns
    for col in text_cols:
        df[col] = df[col].astype(str).str.strip()

    # Remove duplicate rows
    df = df.drop_duplicates()

    # Convert the unemployment column to numeric (coerce errors to NaN,
    # then drop rows where it truly failed to convert)
    if detected["unemployment"] and detected["unemployment"] in df.columns:
        df[detected["unemployment"]] = pd.to_numeric(df[detected["unemployment"]], errors="coerce")

    # Convert the date column to real datetime values
    if detected["date"] and detected["date"] in df.columns:
        df[detected["date"]] = pd.to_datetime(df[detected["date"]], errors="coerce", dayfirst=True)

    # Fill missing numeric values with the column median (robust to outliers)
    numeric_cols = df.select_dtypes(include=np.number).columns
    for col in numeric_cols:
        if df[col].isnull().sum() > 0:
            df[col] = df[col].fillna(df[col].median())

    shape_after = df.shape
    print(f"Shape before cleaning: {shape_before}")
    print(f"Shape after cleaning : {shape_after}")

    return df, detected


# ------------------------------------------------------------------------
# 5. EXPLORATORY DATA ANALYSIS
# ------------------------------------------------------------------------
def plot_histogram(df, unemployment_col):
    if not unemployment_col:
        print("Skipping histogram: no unemployment column detected.")
        return
    plt.figure(figsize=(8, 5))
    sns.histplot(df[unemployment_col], kde=False, color="#4C72B0")
    plt.title(f"Histogram of {unemployment_col}", fontsize=13, weight="bold")
    plt.xlabel(unemployment_col)
    plt.ylabel("Count")
    plt.grid(True)
    plt.tight_layout()
    plt.savefig(OUTPUTS_DIR / "unemployment_distribution_hist.png")
    plt.close()


def plot_boxplot(df, unemployment_col):
    if not unemployment_col:
        print("Skipping boxplot: no unemployment column detected.")
        return
    plt.figure(figsize=(6, 6))
    sns.boxplot(y=df[unemployment_col], color="#DD8452")
    plt.title(f"Boxplot of {unemployment_col}", fontsize=13, weight="bold")
    plt.ylabel(unemployment_col)
    plt.grid(True)
    plt.tight_layout()
    plt.savefig(OUTPUTS_DIR / "unemployment_boxplot.png")
    plt.close()


def plot_correlation_heatmap(df):
    numeric_df = df.select_dtypes(include=np.number)
    if numeric_df.shape[1] < 2:
        print("Skipping correlation heatmap: fewer than 2 numeric columns.")
        return
    plt.figure(figsize=(7, 6))
    sns.heatmap(numeric_df.corr(), annot=True, cmap="Blues", fmt=".2f")
    plt.title("Correlation Heatmap", fontsize=13, weight="bold")
    plt.tight_layout()
    plt.savefig(OUTPUTS_DIR / "correlation_heatmap.png")
    plt.close()


def plot_trend(df, date_col, unemployment_col):
    if not date_col or not unemployment_col:
        print("Skipping trend line chart: date or unemployment column not detected.")
        return
    trend = df.dropna(subset=[date_col]).groupby(date_col)[unemployment_col].mean().sort_index()
    if trend.empty:
        print("Skipping trend line chart: no valid dates after cleaning.")
        return
    plt.figure(figsize=(10, 5))
    plt.plot(trend.index, trend.values, color="#4C72B0", marker="o", markersize=3)
    plt.title(f"{unemployment_col} Over Time (Average)", fontsize=13, weight="bold")
    plt.xlabel("Date")
    plt.ylabel(unemployment_col)
    plt.grid(True)
    plt.tight_layout()
    plt.savefig(OUTPUTS_DIR / "unemployment_trend.png")
    plt.close()


def plot_state_comparison(df, region_col, unemployment_col):
    if not region_col or not unemployment_col:
        print("Skipping state comparison: region or unemployment column not detected.")
        return
    avg_by_region = df.groupby(region_col)[unemployment_col].mean().sort_values(ascending=False)
    top10 = avg_by_region.head(10)
    bottom10 = avg_by_region.tail(10).sort_values()

    fig, axes = plt.subplots(1, 2, figsize=(14, 6))
    top10.plot(kind="barh", ax=axes[0], color="#C44E52")
    axes[0].set_title(f"Top 10 Highest Average {unemployment_col}", fontsize=12, weight="bold")
    axes[0].set_xlabel(unemployment_col)
    axes[0].invert_yaxis()

    bottom10.plot(kind="barh", ax=axes[1], color="#55A868")
    axes[1].set_title(f"Top 10 Lowest Average {unemployment_col}", fontsize=12, weight="bold")
    axes[1].set_xlabel(unemployment_col)
    axes[1].invert_yaxis()

    plt.tight_layout()
    plt.savefig(OUTPUTS_DIR / "state_comparison.png")
    plt.close()

    return avg_by_region


def plot_distribution(df, unemployment_col):
    if not unemployment_col:
        print("Skipping distribution plot: no unemployment column detected.")
        return
    plt.figure(figsize=(8, 5))
    sns.histplot(df[unemployment_col], kde=True, color="#8172B2")
    plt.title(f"Distribution of {unemployment_col}", fontsize=13, weight="bold")
    plt.xlabel(unemployment_col)
    plt.ylabel("Density / Count")
    plt.grid(True)
    plt.tight_layout()
    plt.savefig(OUTPUTS_DIR / "unemployment_distribution.png")
    plt.close()


def plot_covid_analysis(df, date_col, unemployment_col):
    """
    Splits the data into Pre-COVID / COVID / Post-COVID periods using the
    detected date column, and compares average unemployment across them.
    COVID period is defined as March 2020 - June 2020 (India's initial
    national lockdown window); this can be adjusted for other countries.
    Skips gracefully if no date column was detected.
    """
    if not date_col or not unemployment_col:
        print("Skipping COVID analysis: date or unemployment column not detected.")
        return None

    data = df.dropna(subset=[date_col]).copy()
    if data.empty:
        print("Skipping COVID analysis: no valid dates after cleaning.")
        return None

    def period_label(d):
        if d < pd.Timestamp("2020-03-01"):
            return "Pre-COVID"
        elif d <= pd.Timestamp("2020-06-30"):
            return "COVID"
        else:
            return "Post-COVID"

    data["Period"] = data[date_col].apply(period_label)
    period_avg = data.groupby("Period")[unemployment_col].mean()
    period_order = [p for p in ["Pre-COVID", "COVID", "Post-COVID"] if p in period_avg.index]
    period_avg = period_avg.reindex(period_order)

    if period_avg.shape[0] < 2:
        print("Skipping COVID analysis: dataset does not span multiple COVID-era periods.")
        return None

    plt.figure(figsize=(7, 5))
    period_avg.plot(kind="bar", color=["#55A868", "#C44E52", "#4C72B0"][:len(period_avg)])
    plt.title(f"Average {unemployment_col} by Period", fontsize=13, weight="bold")
    plt.xlabel("Period")
    plt.ylabel(unemployment_col)
    plt.xticks(rotation=0)
    plt.grid(True, axis="y")
    plt.tight_layout()
    plt.savefig(OUTPUTS_DIR / "covid_analysis.png")
    plt.close()

    return period_avg


# ------------------------------------------------------------------------
# 6. DESCRIPTIVE ANALYSIS
# ------------------------------------------------------------------------
def descriptive_analysis(df, unemployment_col):
    """
    Computes a full set of descriptive statistics for the unemployment
    column, if one was detected.
    """
    if not unemployment_col:
        print("Skipping descriptive analysis: no unemployment column detected.")
        return {}

    series = df[unemployment_col].dropna()
    stats = {
        "mean": series.mean(),
        "median": series.median(),
        "mode": series.mode().iloc[0] if not series.mode().empty else np.nan,
        "std_dev": series.std(),
        "minimum": series.min(),
        "maximum": series.max(),
        "variance": series.var(),
        "q1_25pct": series.quantile(0.25),
        "q3_75pct": series.quantile(0.75),
        "skewness": series.skew(),
        "kurtosis": series.kurtosis(),
    }
    return stats


# ------------------------------------------------------------------------
# 7. KEY INSIGHTS (derived only from the actual data - never invented)
# ------------------------------------------------------------------------
def generate_insights(df, detected, avg_by_region, covid_periods, stats):
    """
    Builds a list of insight strings, using only values actually computed
    from the dataset. Any insight that needs an undetected column is
    simply skipped, so the list length depends on what the dataset offers.
    """
    insights = []
    date_col, region_col, unemployment_col = detected["date"], detected["region"], detected["unemployment"]

    if stats:
        insights.append(
            f"The average {unemployment_col} across all records is "
            f"{stats['mean']:.2f}%, with a median of {stats['median']:.2f}%."
        )
        insights.append(
            f"{unemployment_col} ranges from a minimum of {stats['minimum']:.2f}% "
            f"to a maximum of {stats['maximum']:.2f}% in this dataset."
        )
        insights.append(
            f"The standard deviation of {unemployment_col} is {stats['std_dev']:.2f}, "
            "indicating how much values typically vary from the average."
        )
        skew_desc = "right-skewed (a few unusually high values)" if stats["skewness"] > 0.5 else (
            "left-skewed (a few unusually low values)" if stats["skewness"] < -0.5 else "roughly symmetric"
        )
        insights.append(f"The distribution of {unemployment_col} is {skew_desc} (skewness = {stats['skewness']:.2f}).")

    if region_col and avg_by_region is not None and not avg_by_region.empty:
        highest_region = avg_by_region.idxmax()
        lowest_region = avg_by_region.idxmin()
        insights.append(
            f"{highest_region} has the highest average {unemployment_col} "
            f"in the dataset, at {avg_by_region.max():.2f}%."
        )
        insights.append(
            f"{lowest_region} has the lowest average {unemployment_col} "
            f"in the dataset, at {avg_by_region.min():.2f}%."
        )
        insights.append(
            f"The gap between the highest and lowest region's average "
            f"{unemployment_col} is {(avg_by_region.max() - avg_by_region.min()):.2f} percentage points."
        )
        insights.append(
            f"The dataset covers {avg_by_region.shape[0]} distinct regions/states."
        )

    if covid_periods is not None and len(covid_periods) >= 2:
        for period in covid_periods.index:
            insights.append(f"Average {unemployment_col} during {period} was {covid_periods[period]:.2f}%.")
        if "Pre-COVID" in covid_periods.index and "COVID" in covid_periods.index:
            change = covid_periods["COVID"] - covid_periods["Pre-COVID"]
            direction = "increased" if change > 0 else "decreased"
            insights.append(
                f"{unemployment_col} {direction} by {abs(change):.2f} percentage points "
                "from the Pre-COVID period to the COVID period."
            )
        if "COVID" in covid_periods.index and "Post-COVID" in covid_periods.index:
            change = covid_periods["Post-COVID"] - covid_periods["COVID"]
            direction = "further increased" if change > 0 else "declined"
            insights.append(
                f"{unemployment_col} {direction} by {abs(change):.2f} percentage points "
                "from the COVID period to the Post-COVID period, indicating "
                f"{'continued strain' if change > 0 else 'a degree of recovery'}."
            )

    if date_col and date_col in df.columns:
        valid_dates = df[date_col].dropna()
        if not valid_dates.empty:
            insights.append(
                f"The dataset spans from {valid_dates.min().strftime('%B %Y')} "
                f"to {valid_dates.max().strftime('%B %Y')}."
            )

    if unemployment_col:
        numeric_df = df.select_dtypes(include=np.number)
        if unemployment_col in numeric_df.columns and numeric_df.shape[1] > 1:
            correlations = numeric_df.corr()[unemployment_col].drop(unemployment_col)
            if not correlations.empty:
                strongest = correlations.abs().idxmax()
                insights.append(
                    f"Among the numeric columns, '{strongest}' has the strongest "
                    f"correlation with {unemployment_col} (r = {correlations[strongest]:.2f})."
                )

        # Outlier detection using the IQR method
        if stats:
            iqr = stats["q3_75pct"] - stats["q1_25pct"]
            lower_bound = stats["q1_25pct"] - 1.5 * iqr
            upper_bound = stats["q3_75pct"] + 1.5 * iqr
            outliers = df[(df[unemployment_col] < lower_bound) | (df[unemployment_col] > upper_bound)]
            insights.append(
                f"{len(outliers)} record(s) fall outside the typical (IQR-based) range "
                f"of {lower_bound:.2f}% to {upper_bound:.2f}%, and may represent unusual "
                "spikes or data entry issues worth double-checking."
            )

    insights.append(f"The cleaned dataset contains {df.shape[0]} rows and {df.shape[1]} columns.")

    return insights


# ------------------------------------------------------------------------
# 8. RECOMMENDATIONS (general best-practice guidance, not data-derived)
# ------------------------------------------------------------------------
def generate_recommendations():
    return [
        "Government: Expand targeted skill-development programs in regions "
        "showing persistently high unemployment, focused on locally in-demand skills.",
        "Government: Strengthen employment guarantee and public-works programs "
        "during economic shocks to cushion sudden unemployment spikes.",
        "Regional Planning: Direct infrastructure and industrial investment "
        "toward the lowest-performing regions identified in this analysis.",
        "Industrial Development: Incentivize labor-intensive industries to set "
        "up operations in high-unemployment regions to create local jobs.",
        "Private Sector: Encourage flexible and remote work arrangements that "
        "can absorb labor supply shocks during future disruptions.",
        "Education: Align vocational and higher-education curricula more "
        "closely with employer skill demands to reduce structural unemployment.",
        "Startups: Provide seed funding and incubation support in regions with "
        "high unemployment to stimulate local entrepreneurship and job creation.",
        "Women Employment: Introduce targeted programs (childcare support, "
        "flexible hours) to raise labor force participation among women.",
        "Youth Employment: Expand apprenticeship and internship pipelines to "
        "ease the school-to-work transition for young job seekers.",
        "Economic Planning: Build an early-warning dashboard tracking "
        "unemployment trends monthly, so policy responses can be triggered "
        "before a downturn becomes severe.",
        "Data Infrastructure: Invest in more frequent, granular unemployment "
        "data collection to enable faster, more targeted policy responses.",
    ]


# ------------------------------------------------------------------------
# 9. AUTOMATIC REPORT
# ------------------------------------------------------------------------
def write_summary_report(df, detected, stats, insights, recommendations):
    report_path = OUTPUTS_DIR / "summary_report.txt"

    with open(report_path, "w") as f:
        f.write(f"{PROJECT_NAME}\n")
        f.write("=" * len(PROJECT_NAME) + "\n\n")
        f.write(f"Author: {AUTHOR_NAME} ({AUTHOR_DEGREE})\n")
        f.write(f"Report generated: {datetime.now().strftime('%Y-%m-%d')}\n\n")

        f.write("DATASET OVERVIEW\n" + "-" * 40 + "\n")
        f.write(f"Shape: {df.shape[0]} rows x {df.shape[1]} columns\n")
        f.write(f"Columns: {', '.join(df.columns)}\n")
        f.write(f"Missing values (after cleaning): {int(df.isnull().sum().sum())}\n")
        f.write(f"Duplicate rows (after cleaning): {int(df.duplicated().sum())}\n\n")

        if stats:
            f.write("KEY STATISTICS (Unemployment Column)\n" + "-" * 40 + "\n")
            for key, value in stats.items():
                f.write(f"{key.replace('_', ' ').title()}: {value:.2f}\n")
            f.write("\n")

        f.write("KEY INSIGHTS\n" + "-" * 40 + "\n")
        for i, insight in enumerate(insights, 1):
            f.write(f"{i}. {insight}\n")
        f.write("\n")

        f.write("RECOMMENDATIONS\n" + "-" * 40 + "\n")
        for i, rec in enumerate(recommendations, 1):
            f.write(f"{i}. {rec}\n")
        f.write("\n")

        f.write("CONCLUSION\n" + "-" * 40 + "\n")
        f.write(
            "This automated analysis cleaned the dataset, explored its structure, "
            "and - where the necessary columns were present - examined regional "
            "differences and the impact of COVID-19 on unemployment. The insights "
            "and recommendations above are intended as a starting point for deeper "
            "investigation, not a final policy determination.\n"
        )

    print(f"Summary report saved to: {report_path}")


# ------------------------------------------------------------------------
# 10. MAIN PIPELINE
# ------------------------------------------------------------------------
def main():
    print("Step 1/6: Locating and loading dataset...")
    dataset_path = find_dataset_file()
    df = load_data(dataset_path)
    if df is None:
        print("No dataset available - stopping here. Add a CSV/Excel/TSV file to dataset/ and re-run.")
        return

    print("\nStep 2/6: Detecting relevant columns...")
    detected = detect_columns(df)

    print("\nStep 3/6: Cleaning data...")
    df, detected = clean_data(df, detected)

    print("\nStep 4/6: Running exploratory data analysis...")
    plot_histogram(df, detected["unemployment"])
    plot_boxplot(df, detected["unemployment"])
    plot_correlation_heatmap(df)
    plot_trend(df, detected["date"], detected["unemployment"])
    avg_by_region = plot_state_comparison(df, detected["region"], detected["unemployment"])
    plot_distribution(df, detected["unemployment"])
    covid_periods = plot_covid_analysis(df, detected["date"], detected["unemployment"])

    print("\nStep 5/6: Computing descriptive statistics and insights...")
    stats = descriptive_analysis(df, detected["unemployment"])
    insights = generate_insights(df, detected, avg_by_region, covid_periods, stats)
    recommendations = generate_recommendations()

    print("\nStep 6/6: Writing summary report...")
    write_summary_report(df, detected, stats, insights, recommendations)

    print("\nDone! Check the outputs/ folder for charts and the summary report.")


if __name__ == "__main__":
    main()
