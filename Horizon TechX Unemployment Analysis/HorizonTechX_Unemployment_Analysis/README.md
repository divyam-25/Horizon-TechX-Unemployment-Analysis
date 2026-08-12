# 📊 Unemployment Analysis Using Python

**Horizon TechX Data Science Internship**

A beginner-friendly, dataset-agnostic analysis of unemployment data —
covering data cleaning, exploratory data analysis, COVID-19 impact
analysis, and data-driven insights and recommendations.

---

## 📌 Project Overview

Unemployment is one of the most closely watched economic indicators,
shaping decisions for governments, businesses, and economic planners
alike. This project builds a complete, automated pipeline that loads an
unemployment dataset, cleans it, explores it visually, studies the
impact of COVID-19, and reports its findings — without assuming any
fixed column names or a specific dataset.

## ❓ Problem Statement

Unemployment can shift sharply during economic shocks and vary widely
between regions, but these patterns are hard to see in raw spreadsheet
form. This project answers: how has unemployment changed over time
(especially around COVID-19), which regions are consistently better or
worse off, and what recommendations follow from the data?

## 🎯 Objectives

- Understand the dataset's structure and quality.
- Clean the dataset (duplicates, missing values, inconsistent formatting).
- Perform exploratory data analysis (EDA) with professional visualizations.
- Visualize unemployment trends over time and across regions.
- Analyze the impact of COVID-19 on unemployment.
- Discover meaningful trends and correlations.
- Generate data-driven insights and practical recommendations.

## 📊 Dataset Description

The notebook and script **never hardcode a filename or column names**.
On startup, they search `dataset/` for any CSV, Excel, or TSV file, and
automatically detect which column represents dates, regions/states, and
the unemployment rate by keyword matching — so the same code adapts to
different real-world unemployment datasets without modification.

**Note:** the internship brief states a dataset will be provided, but
none was attached to this task. `dataset/Unemployment_Analysis_Sample.csv`
currently contains a **representative sample dataset** (725 synthetic
monthly records across 12 regions, January 2019 – June 2021, including a
realistic COVID-era spike and typical real-world messiness — extra
whitespace in column names, a few duplicates, a handful of missing
values) so the project runs end-to-end and produces real results. Drop
the official dataset into `dataset/` and every part of the pipeline will
re-run without any code changes.

## 🛠️ Technologies Used

- **Language:** Python 3.11+
- **Environment:** Jupyter Notebook

## 📚 Python Libraries

| Library | Purpose |
|---|---|
| `pandas` | Data loading & manipulation |
| `numpy` | Numerical operations & statistics |
| `matplotlib` | Plotting |
| `seaborn` | Statistical visualizations |
| `plotly` | Available for optional interactive charts |
| `jupyter` | Running the notebook |
| `openpyxl` | Reading `.xlsx` Excel files, if provided |

## 🔄 Project Workflow

```
Locate & Load Dataset → Dataset Overview → Automatic Column Detection
   → Data Cleaning → Exploratory Data Analysis (7 visualizations)
   → Descriptive Analysis → Key Insights → Recommendations
   → Automatic Summary Report
```

## 🧹 Data Cleaning

- Trims whitespace from column names and text values.
- Removes duplicate rows.
- Converts the detected unemployment column to numeric (invalid entries
  become missing values rather than crashing the notebook).
- Converts the detected date column to real datetime values.
- Fills remaining missing numeric values with the column median.

## 🔍 Exploratory Data Analysis

Seven visualizations, each saved automatically to `outputs/`:
Histogram, Boxplot, Correlation Heatmap, Time Trend Line Chart, Region
(state) Comparison, Distribution Plot, and COVID-19 Period Comparison.
Any chart that needs a column the dataset doesn't have is skipped with a
clear message — never faked.

## 💡 Insights & Recommendations

The notebook generates **17 key insights** computed directly from the
loaded dataset (never invented numbers) and **11 business/policy
recommendations** spanning government, industry, education, and
regional planning. See `outputs/summary_report.txt` or **Sections 11–12**
of the notebook for the full list.

## 📁 Folder Structure

```
HorizonTechX_Unemployment_Analysis/
│
├── dataset/
│   └── Unemployment_Analysis_Sample.csv   # Sample dataset (replace with the official one)
│
├── notebook/
│   └── Unemployment_Analysis.ipynb        # Full, executed, step-by-step analysis
│
├── src/
│   └── unemployment_analysis.py           # Clean, modular, reusable pipeline script
│
├── outputs/
│   ├── unemployment_trend.png
│   ├── covid_analysis.png
│   ├── correlation_heatmap.png
│   ├── unemployment_distribution.png
│   ├── state_comparison.png
│   ├── unemployment_boxplot.png           # bonus chart
│   ├── unemployment_distribution_hist.png # bonus chart
│   └── summary_report.txt
│
├── README.md
├── requirements.txt
└── .gitignore
```

## ⚙️ Installation

```bash
cd HorizonTechX_Unemployment_Analysis
python -m venv venv
source venv/bin/activate      # on Windows: venv\Scripts\activate
pip install -r requirements.txt
```

## ▶️ How to Run

**Option A — Notebook (recommended):**
```bash
jupyter notebook notebook/Unemployment_Analysis.ipynb
```
Then `Kernel → Restart & Run All`.

**Option B — Script:**
```bash
python src/unemployment_analysis.py
```

Both regenerate every chart and the summary report in `outputs/`.

## 📈 Project Output

On the sample dataset: average unemployment rate of **10.88%** (median
9.98%), ranging from 3.36% to 35.31%; a sharp rise from **8.49%**
(Pre-COVID) to **18.50%** (COVID period), followed by a partial recovery
to **11.12%** (Post-COVID); Tamil Nadu highest at 15.42%, Kerala lowest
at 7.10%.

## ✅ Conclusion

This project delivers a complete, resilient unemployment-analysis
pipeline that adapts to whatever real dataset is dropped into it —
cleaning, visualizing, and reporting on unemployment trends, regional
disparities, and the COVID-19 shock, without ever assuming a fixed
schema or inventing findings the data doesn't support.

## 🚀 Future Scope

- Interactive dashboards (Plotly Dash / Streamlit).
- Publish to Power BI for wider organizational access.
- Machine learning forecasting of near-term unemployment trends.
- Real-time data feed integration.
- Automated, recurring government/organizational reporting.

## 👤 Author

**Divyam Parashar**
Bachelor of Technology, Computer Science & Engineering (Data Science)
Horizon TechX Data Science Internship
