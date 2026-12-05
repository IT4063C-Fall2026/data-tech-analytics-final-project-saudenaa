# Healthcare Spending and Neurological Disease


## Project Overview
This project examines whether countries that spend more on healthcare have longer life expectancy and lower neurological disease burden (stroke, epilepsy, dementia, and other neurological disorders).

**Project question:** Does higher health spending relate to longer life expectancy and lower neurological disease burden across countries?

### Data Sources
| # | Source | Type | Data |
|---|---|---|---|
| 1 | World Bank API (SH.XPD.CHEX.PC.CD) | API | Health spending per person (USD) |
| 2 | World Bank API (SP.DYN.LE00.IN) | API | Life expectancy at birth |
| 3 | IHME Global Burden of Disease 2023 | CSV file | Neurological disorder burden (DALYs per 100,000) |
| 4 | World Bank Country API | API | Country income group |

### Approach
1. **Collect and merge** the four sources on country and year (2023).
2. **EDA and visualization** – summary statistics, distributions, correlations, outliers (Seaborn, Matplotlib, Plotly).
3. **Cleaning** – standardized 24 country names that differed between sources (recovering countries such as the United States), handled missing values, checked duplicates, and log-transformed skewed spending.
4. **Machine learning** – a scikit-learn pipeline (imputation, log transform, scaling, one-hot encoding) and comparison of four regression models: Linear Regression, Ridge, Random Forest, and K-Nearest Neighbors.

### Key Findings
- Higher health spending is strongly linked to **longer life expectancy** (correlation 0.85 with log spending), with **diminishing returns**: the biggest gains happen at low spending levels.
- Contrary to my hypothesis, higher spending is linked to **higher** neurological burden. This is likely because wealthier countries have older populations, and neurological disorders mostly affect older people.
- **Ridge Regression** was the best model, explaining about **72%** of the variation in life expectancy with an average error of about **2.6 years**. Random Forest and KNN overfit the small dataset.

### Limitations
- Only one year (2023) and about 196 countries.
- The results show association, not causation.
- Crude neurological rates are affected by population age; age-standardized rates would allow a fairer comparison.

---

## Self Assessment and Reflection

<!-- Edit the following section with your self assessment and reflection -->

### Self Assessment
<!-- Replace the (...) with your score -->

| Category          | Score    |
| ----------------- | -------- |
| **Setup**         | 10 / 10 |
| **Execution**     | 20 / 20 |
| **Documentation** | 10 / 10 |
| **Presentation**  | 30 / 30 |
| **Total**         | 70 / 70 |

### Reflection
<!-- Edit the following section with your reflection -->

#### What went well?
Collecting data from both APIs and a CSV file and merging them into one table worked well. The visualizations clearly showed the relationship between spending and life expectancy, and building a scikit-learn pipeline made the machine learning steps organized and repeatable.


#### What did not go well?
My first merge silently dropped 39 countries, including the United States, because the World Bank and IHME spell country names differently. I did not notice this until EDA. I also had environment problems: some libraries (statsmodels, plotly, scikit-learn) were missing from my notebook kernel, and I had to install them and restart the kernel.

#### What did you learn?
I learned to always check how many rows survive a merge, how to use a log transformation for skewed data, and how to build a pipeline that handles missing values, scaling, and categorical data. I also learned that data can contradict a hypothesis: my results on neurological burden pointed to population age as a confounding variable.

#### What would you do differently next time?
I would check merges and country names right away, use age-standardized disease rates from the start, add more years of data to increase the dataset size, and set up my project environment with all the required libraries before starting.

---

---

## Getting Started
### Installing Dependencies
This project uses `pipenv` to manage dependencies:

```bash
pipenv install
```

Packages used in this project:
- `pandas`, `numpy`, `requests`
- `matplotlib`, `seaborn`, `plotly`, `statsmodels`
- `scikit-learn`
- `ipykernel`, `jupyter`, `notebook`

To add a package:
```bash
pipenv install <package-name>
```

## Helpful Resources:
* [Markdown Syntax Cheatsheet](https://docs.github.com/en/get-started/writing-on-github/getting-started-with-writing-and-formatting-on-github/basic-writing-and-formatting-syntax)
* [Dataset options](https://it4063c.github.io/guides/datasets)
* [scikit-learn documentation](https://scikit-learn.org/stable/)


