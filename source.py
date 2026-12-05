#!/usr/bin/env python
# coding: utf-8

# # Healthcare Spending and Neurological Disease
# 
# ![Banner](./assets/banner.jpeg)

# ## Topic
# *What problem are you (or your stakeholder) trying to address?*
# 📝 <!-- Answer Below -->

# Neurological conditions like stroke, epilepsy, and dementia are a rising share of disease worldwide, but the resources to treat them aren't spread evenly across countries. This project examines whether higher healthcare spending relates to better health outcomes and lower neurological disease burden. It matters because it shows where investment could help most.

# ## Project Question
# *What specific question are you seeking to answer with this project?*
# *This is not the same as the questions you ask to limit the scope of the project.*
# 📝 <!-- Answer Below -->

# Does higher health spending relate to longer life expectancy and lower neurological disease burden across countries?

# ## What would an answer look like?
# *What is your hypothesized answer to your question?*
# 📝 <!-- Answer Below -->

# I expect countries with higher health spending tend to have longer life expectancy and lower neurological disease burden, likely with diminishing returns. An answer looks like a scatter plot of spending vs. life expectancy with an upward trend line.

# ## Data Sources
# *What 3 data sources have you identified for this project?*
# *How are you going to relate these datasets?*
# 📝 <!-- Answer Below -->

# 1.World Bank API — health spending per capita (SH.XPD.CHEX.PC.CD) [API]<br>
# 2.World Bank API — life expectancy at birth (SP.DYN.LE00.IN) [API] <br>
# 3.IHME Global Burden of Disease — neurological disease burden by country (CSV) [File] <br>
# 4.World Bank API — country income groups (api.worldbank.org/v2/country) [API] <br>

# ## Approach and Analysis
# *What is your approach to answering your project question?*
# *How will you use the identified data to answer your project question?*
# 📝 <!-- Start Discussing the project here; you can add as many code cells as you need -->

# I merge three datasets — health spending and life expectancy (World Bank API) and neurological disease burden (IHME CSV) — on country and year into one table. Then I use correlation and visualizations (scatter plots, heatmap) to see whether higher health spending relates to longer life expectancy and lower disease burden.

# In[1]:


# Start your code here
import requests
import pandas as pd

#-----Source-1(API) : World Bank health spending per capita ---
url1 = "https://api.worldbank.org/v2/country/all/indicator/SH.XPD.CHEX.PC.CD?format=json&per_page=20000"
d1 = requests.get(url1).json()[1]

spending = pd.DataFrame([{"country": x["country"]["value"],
                         "year"   : int(x["date"]),
                         "health_spending" : x["value"]}
                          for x in d1 if x["value"] is not None])

spending = spending[spending["year"] == 2023]

#-----Source-2(API) : World Bank Life Expectancy -----
url2 = "https://api.worldbank.org/v2/country/all/indicator/SP.DYN.LE00.IN?format=json&per_page=20000"
d2 = requests.get(url2).json()[1]

life = pd.DataFrame([{"country" : x["country"]["value"],
                      "year"    : int(x["date"]),
                      "life_expectancy": x["value"]}
                      for x in d2 if x["value"] is not None])


life = life[life["year"] == 2023]

#------Source-3(File):  IHME neurological diseases burden ---
neuro = pd.read_csv("IHME-GBD_2023_DATA.csv")
neuro = neuro[(neuro["cause_name"]  == "Neurological disorders") &
              (neuro["metric_name"] == "Rate") &
              (neuro["measure_name"] == "DALYs (Disability-Adjusted Life Years)")
             ]

neuro = neuro.rename(columns={"location_name": "country",
                              "val"          : "neuro_burden"          
                              })

neuro = neuro[["country", "year", "neuro_burden"]]

# ------Merge all three on country  + year --
df = spending.merge(life, on = ["country", "year"]).merge(neuro, on =["country", "year"])

print("Merged shape:", df.shape, "| Countries:", df["country"].nunique())
print(df.head())



# ## Exploratoy Data Analysis(EDA)
# In this section I explore the merged dataset to understannd its structure, distributions, correlations, and any data quality issues before cleaning.

# In[2]:


print("Shape:", df.shape)
df.info()
df.dtypes


# ###Data Types
# The dataset has 165 rows and 5 columns. 'country' is text, 'year' is an integer, and the three measures are floats.

# In[3]:


df.describe()


# ### Summary Statistics
# The merged dataset contains 165 countries for teh year 2023.
# 
# - **Health spending** ranges from $17.44 to $11783.67 per person, with a mean of 1417.77 but a median of only 489.71. Because the mean is alomost 3 times the median and the standard deviation ($2139.88) is larger than the mean, the data is strongly right-skewed: a small number of wealthy countries spend for more than the rest.
# **Life expectancey** ranges from 54.46 to 86.37 years, with a mean of 73.45 and a median of 74.40. The mean and median are close, so the variable is evenly distributed, slightly skewed toward higher values.
# **Neurological burden** (DALYs per 100,000 people) ranges from 794.81 to 3414.97, with a mean of 1488.37 and a median 1271.40. It is moderately right-skewed, with some countries having much higher burden than most.
# 
# 

# In[4]:


print("Missing values per column:\n", df.isna().sum())
print("\nDuplicate rows:", df.duplicated().sum())
print("Duplicate countries:", df["country"].duplicated().sum())


# #### There is NO missing column or any duplicated values in here.

# In[5]:


spend_c = set(spending["country"])
neuro_c = set(neuro["country"])

print("Countries in spending:", len(spend_c))
print("Countries in IHME:", len(neuro_c))
print("Countries after merge:", df["country"].nunique())

print("\nIn IHME but not matched in World Bank:")
print(sorted(neuro_c - spend_c))


# ### Data Issue: Country Name Mismatches
# The World Bank spending data has 239 entries and the IHME data has 204 countries, but only 165 countries remained after the merge, so 39 countries were lost. This happens because the merge only matches identical names, and the two sources name some countries differently (e.g. "United States of America" vs "United States", "Iran(Islamic Republic of)" vs "Iran, Islamic Rep."). Other countries were lost because they have no 2023 spending data or are small territories the World Bank does not cover. The World Bank count is also inflated by regional aggregates such as "World" and "High income", which are not countries. In the cleaning section, I will standardize country names so important countries like the United States are not dropped from the analysis.

# ### Correlations

# In[6]:


df[["health_spending", "life_expectancy", "neuro_burden"]].corr()


# Health spending and life expectancy have a **strong positive** correlation (0.67): countries that spend more tend to live longer.
# Health spending and neuro burden have a strong positive correlation.

# In[7]:


for col in ["health_spending", "life_expectancy", "neuro_burden"]:
    q1, q3 = df[col].quantile([0.25, 0.75])
    iqr = q3 -q1
    outliers = df[(df[col] < q1 - 1.5*iqr) | (df[col] > q3 + 1.5*iqr)]
    print(f"{col}: {len(outliers)} outliers")
    print(outliers[["country", col]].sort_values(col, ascending=False).head(), "\n")


# ### Outliers
# I used the IQR method (values more than 1.5 × IQR below Q1 or above Q3) to detect outliers.
# 
# - **Health spending** has 18 high outliers, all wealthy countries such as Switzerland ($11,784 per person), Norway, Monaco, and Luxembourg. These are real values, not data errors, and they confirm that spending is heavily right-skewed.
# - **Life expectancy** has no outliers; all countries fall within a normal range.
# - **Neurological burden** has 5 high outliers: Japan, Italy, Germany, Monaco, and Finland. These countries have some of the oldest populations in the world, which suggests that living longer increases the burden of age-related conditions like dementia and stroke.
# 
# Because these outliers are real and important to my question, I will **keep them** rather than remove them. To reduce their effect on the analysis, I will apply a log transformation to health spending in the cleaning section.   

# ## Data Visualizations
# I use two libraries: **Seaborn/Matplotlib** for static statistical charts (histograms, boxplots, heatmap) and **Plotly** for interactive scatter plots where you can hover to see each country's name.

# In[8]:


pip install seaborn plotly nbformat


# In[9]:


import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px

sns.set_theme(style="whitegrid")


# #### Chart1: Distribution of health spending, before and after the log (Seaborn)

# In[10]:


fig, axes = plt.subplots(1, 2, figsize=(12, 4))

sns.histplot(df["health_spending"], bins=30, color="#4C72B0", ax=axes[0])
axes[0].set_title("Health Spending per Person (USD)")
axes[0].set_xlabel("Health spending (USD)")

sns.histplot(np.log10(df["health_spending"]), bins=30, color="#4C72B0", ax=axes[1])
axes[1].set_title("Health Spending (log10 scale)")
axes[1].set_xlabel("log10(health spending)")

plt.tight_layout()
plt.show()


# ### Chart 1: Distribution of Health Spending (Before and After Log Transformation)
# **Chart type:** Histogram (Seaborn)
# **Why this chart:** A histogram groups values into bins and shows how many countries fall into each range, making it the best way to see the shape of a variable's distribution.
# 
# **What it shows:**
# - **Left (original):** Health spending is extremely right-skewed (skewness = 2.16). Most countries are bunched at the low end, under about $1,000 per person, while a long tail stretches out to Switzerland at $11,784. The median country spends only $490, yet the mean is $1,418 because a few rich countries pull it up.
# - **Right (log10 scale):** After applying a base-10 logarithm, the distribution becomes almost perfectly symmetric (skewness = 0.04). Countries are now spread evenly across the range.
# 
# **Insight:** Raw spending would let a handful of wealthy countries dominate any chart or model. This chart justifies using the log of health spending in the rest of my analysis.

# #### Chart2: Boxplots for outliers

# In[11]:


fig, axes = plt.subplots(1, 3, figsize=(14, 4))
cols = ["health_spending", "life_expectancy", "neuro_burden"]
titles = ["Health Spending (USD)", "Life Expectancy (years)", "Neuro Burden (DALYs per 100k)"]

for ax, col, title in zip(axes, cols, titles):
    sns.boxplot(y=df[col], color="#4C72B0", ax=ax)
    ax.set_title(title)
    ax.set_ylabel("")

plt.tight_layout()
plt.show()


# ### Chart 2: Boxplots of All Three Variables
# **Chart type:** Boxplot (Seaborn)
# **Why this chart:** A boxplot summarizes a distribution in five numbers (minimum, Q1, median, Q3, maximum) and plots outliers as individual dots. It is the standard visual for the IQR outlier method I used in the EDA.
# 
# **What it shows:**
# - **Health spending:** The box is squeezed near the bottom, with 18 outlier dots above it — all wealthy countries such as Switzerland, Norway, Monaco, and Luxembourg.
# - **Life expectancy:** No outliers. Values range from 54.5 years (Nigeria) to 86.4 years, with the median at 74.4. The longer lower whisker shows a slight left skew: a group of countries, mostly in Sub-Saharan Africa, have much shorter lives.
# - **Neurological burden:** 5 high outliers — Japan, Italy, Germany, Monaco, and Finland — all rich countries with old populations.
# 
# **Insight:** The outliers are real countries, not data errors, so I keep them. Interestingly, the high outliers for neuro burden are many of the same countries that are high outliers for spending.

# ### Chart 3 Correlatio heatmap
# **Chart type:** Heatmap of Pearson correlation coefficients (Seaborn)
# **Why this chart:** A heatmap displays the correlation between every pair of variables at once. Color shows the direction (red = positive, blue = negative) and the number shows the strength, from -1 to +1.

# In[12]:


corr = df[["health_spending", "life_expectancy", "neuro_burden"]].corr()

plt.figure(figsize=(6, 5))
sns.heatmap(corr, annot=True, fmt=".2f", cmap="coolwarm", vmin=-1, vmax=1, center=0)
plt.title("Correlation Between Variables")
plt.show()


# **What it shows:**
# | Pair | Correlation | Meaning |
# |---|---|---|
# | Health spending & life expectancy | **0.67** | Strong positive |
# | Health spending & neuro burden | **0.74** | Strong positive |
# | Life expectancy & neuro burden | **0.67** | Strong positive |
# 
# When I use the log of spending instead, its correlation with life expectancy rises to **0.85**, confirming the relationship is stronger on a log scale (diminishing returns).
# 
# **Insight:** All three variables move together. Countries that spend more live longer, but they also have a **higher** neurological burden — the opposite of what I expected. A likely explanation is age: people in wealthy countries live long enough to develop age-related conditions like dementia and stroke. This means population age may be a hidden (confounding) variable I should account for.

# ### Chart 4: Spending vs. life expectancy (Plotly,interactive)
# **Chart type:** Interactive scatter plot with a trend line, log-scale x-axis (Plotly)
# **Why this chart:** A scatter plot is the best way to show the relationship between two numeric variables, with each dot representing one country. The log x-axis spreads out the low-spending countries, and Plotly's hover lets me identify any country.
# 

# In[13]:


get_ipython().run_line_magic('pip', 'install statsmodels')



# In[14]:


import plotly.graph_objects as go

x_log = np.log10(df["health_spending"])
slope, intercept = np.polyfit(x_log, df["life_expectancy"], 1)
x_line = np.linspace(x_log.min(), x_log.max(), 100)

fig = px.scatter(
    df, x="health_spending", y="life_expectancy",
    hover_name="country", log_x=True,
    labels={"health_spending": "Health spending per person (USD, log scale)",
            "life_expectancy": "Life expectancy (years)"},
    title="Health Spending vs Life Expectancy (2023)"
)
fig.add_trace(go.Scatter(x=10**x_line, y=slope*x_line + intercept,
                         mode="lines", name="Trend line"))
fig.show()


# **What it shows:**
# - There is a clear upward trend: countries that spend more on health tend to live longer (correlation 0.85 on the log scale).
# - The trend line shows that each **10× increase** in spending is associated with about **8.7 more years** of life expectancy. Because the x-axis is logarithmic, a straight line means **diminishing returns**: going from $20 to $200 per person adds about as many years as going from $1,000 to $10,000.
# - The countries with the lowest life expectancy — Nigeria, Chad, Lesotho, Central African Republic, and South Sudan (54–58 years) — all spend under about $125 per person.
# - Some countries sit well above or below the line. For example, Madagascar spends only $17 per person but reaches 63.6 years, showing that factors other than spending also matter.
# 
# **Insight:** This supports my hypothesis: higher health spending is strongly related to longer life expectancy, with the biggest gains at low spending levels.
# Chart 5: Spending vs. neuro burden

# #### Chart 5: Spending vs. neurological burden
# **Chart type:** Interactive scatter plot with a trend line, log-scale x-axis (Plotly)
# **Why this chart:** Same reasoning as Chart 4. This chart tests the second part of my question, whether higher spending relates to lower neurological burden.
# 

# In[15]:


fig = px.scatter(
    df, x="health_spending", y="neuro_burden",
    hover_name="country", log_x=True, trendline="ols",
    labels={"health_spending": "Health spending per person (USD, log scale)",
            "neuro_burden": "Neurological burden (DALYs per 100k)"},
    title="Health Spending vs Neurological Disease Burden (2023)"
)
fig.show()


# **What it shows:**
# - The trend line goes **up**, not down (correlation 0.74 on the log scale). Each 10× increase in spending is associated with roughly **586 more DALYs per 100,000 people**.
# - The lowest burden is in low-spending countries such as Papua New Guinea, Afghanistan, and Vanuatu (about 800 DALYs per 100k), while the highest is in Japan (3,415), Italy, and Germany.
# 
# **Insight:** This **contradicts** the second part of my hypothesis. Higher spending does not go with lower neurological burden; it goes with higher burden. The most likely reason is that the countries spending the most also have the oldest populations, and neurological disorders such as Alzheimer's and stroke mostly affect older people. Spending helps people live longer, and living longer increases the chance of neurological disease. To compare countries fairly, I may need to use **age-standardized** rates from IHME instead of crude rates.

# ### Key Takeaways from the Visualizations
# 1. Health spending is heavily skewed, so a log transformation is needed.
# 2. Higher spending is strongly linked to longer life expectancy, with diminishing returns (supports my hypothesis).
# 3. Higher spending is linked to **higher**, not lower, neurological burden, likely because of older populations (contradicts my hypothesis).
# 4. Population age appears to be a confounding variable, which I will consider in my cleaning and machine learning plan.

# ## Data Cleaning and Transformation
# In this section I fix the data issues identified during EDA:
# 1. Country names that do not match between sources
# 2. Regional aggregates in the World Bank data
# 3. Missing values
# 4. Duplicate values
# 5. Outliers
# 6. Data types and transformations

# ### Step 1: Fix Country names

# In[16]:


# Map IHME country names to their World Bank spelling
name_map = {
    "United States of America": "United States",
    "Bahamas": "Bahamas, The",
    "Bolivia (Plurinational State of)": "Bolivia",
    "Congo": "Congo, Rep.",
    "Democratic Republic of the Congo": "Congo, Dem. Rep.",
    "Côte d'Ivoire": "Cote d'Ivoire",
    "Republic of Korea": "Korea, Rep.",
    "Egypt": "Egypt, Arab Rep.",
    "Gambia": "Gambia, The",
    "Iran (Islamic Republic of)": "Iran, Islamic Rep.",
    "Kyrgyzstan": "Kyrgyz Republic",
    "Lao People's Democratic Republic": "Lao PDR",
    "Micronesia (Federated States of)": "Micronesia, Fed. Sts.",
    "Palestine": "West Bank and Gaza",
    "Republic of Moldova": "Moldova",
    "Saint Kitts and Nevis": "St. Kitts and Nevis",
    "Saint Lucia": "St. Lucia",
    "Saint Vincent and the Grenadines": "St. Vincent and the Grenadines",
    "Slovakia": "Slovak Republic",
    "Somalia": "Somalia, Fed. Rep.",
    "Türkiye": "Turkiye",
    "United Republic of Tanzania": "Tanzania",
    "Venezuela (Bolivarian Republic of)": "Venezuela, RB",
    "Yemen": "Yemen, Rep.",
}

neuro_clean = neuro.copy()
neuro_clean["country"] = neuro_clean["country"].replace(name_map)
print("Names fixed:", len(name_map))


# ### Step 1: Standardizing Country Names
# During EDA I found that 39 IHME countries were lost in the merge, many only because the two sources spell names differently (e.g. "United States of America" vs "United States"). I created a dictionary that maps 24 IHME names to their World Bank spelling and applied it with `.replace()`. I changed the IHME names (not the World Bank names) because the World Bank is used for two of my three datasets, so this requires fewer changes.

# ### Step 2:Re-merge and remove regions

# In[17]:


# Left merge keeps every IHME country, so missing values become visible
df_clean = (neuro_clean
            .merge(spending, on=["country", "year"], how="left")
            .merge(life, on=["country", "year"], how="left"))

print("Shape after re-merge:", df_clean.shape)


# ##### Step 2: Re-merging and Removing Regional Aggregates
# I re-merged the data starting from the IHME table using a **left merge**, which keeps all 204 IHME countries even if they have no World Bank match. In my original inner merge, unmatched rows silently disappeared; the left merge turns them into visible missing values (NaN) so I can decide how to handle them.
# 
# This also removes the World Bank regional aggregates (e.g. "World", "High income", "Sub-Saharan Africa"). Since IHME only contains countries and territories, any World Bank row that is a region has no match in IHME and is excluded automatically.

# ### Step 3: Handling Missing Values

# In[18]:


print("Missing values per column:")
print(df_clean.isna().sum())

print("\nCountries with missing data:")
print(df_clean[df_clean.isna().any(axis=1)][["country", "health_spending", "life_expectancy"]])


# In[19]:


df_clean = df_clean.dropna().reset_index(drop=True)
print("Shape after dropping missing values:", df_clean.shape)


# 
# After the left merge, 15 countries are missing health spending and 8 of those are also missing life expectancy. They fall into three groups:
# - **Small territories** the World Bank does not report on: Puerto Rico, Guam, American Samoa, Northern Mariana Islands, US Virgin Islands, Bermuda, Greenland, Cook Islands, Niue, Tokelau, and Nauru.
# - **Countries with no 2023 spending data:** Cuba, Ukraine, and North Korea.
# - **Not covered by the World Bank:** Taiwan.
# 
# I chose to **drop** these rows rather than fill them in. Health spending is my main variable, so filling it with an average (imputation) would invent data and could distort the relationships I am testing. Most of these are small territories with tiny populations, so removing them has little effect. After dropping, I have **189 countries**, up from 165 in my original merge, thanks to the name fix.

# ### Step 4: Duplicates

# In[20]:


print("Duplicate rows:", df_clean.duplicated().sum())
print("Duplicate countries:", df_clean["country"].duplicated().sum())

df_clean = df_clean.drop_duplicates()


# #### Handling Duplicates
# I checked for both fully duplicated rows and countries that appear more than once. There are **0 duplicates** in either case, since each source has one value per country for 2023. I still run `drop_duplicates()` as a safety step so the code stays correct if I add more years or data sources later.

# ### Step 5: Handling Outliers
# The IQR method found high outliers in health spending (e.g. Switzerland, Norway, Monaco) and neurological burden (e.g. Japan, Italy, Germany). I am **keeping all outliers** because:
# - They are real, verified values from official sources, not data entry errors.
# - They are exactly the countries my question is about. Removing the highest-spending countries would hide the "diminishing returns" pattern I want to test.
# 
# Instead of removing them, I reduce their influence with a log transformation (next step).

# #### Step 6: Data Types and transformation

# In[21]:


import numpy as np

# Make sure numeric columns are numeric
num_cols = ["health_spending", "life_expectancy", "neuro_burden"]
df_clean[num_cols] = df_clean[num_cols].apply(pd.to_numeric, errors="coerce")

# Country as a category, year as an integer
df_clean["country"] = df_clean["country"].astype("category")
df_clean["year"] = df_clean["year"].astype(int)

# Log transform health spending to fix right skew
df_clean["log_spending"] = np.log10(df_clean["health_spending"])

df_clean.info()


# ##### Data Type Conversion and Transformation
# - **Numeric columns:** I used `pd.to_numeric()` on the three measures to guarantee they are numbers. The World Bank API returns JSON, where values can sometimes come back as text or `None`; `errors="coerce"` turns any bad value into NaN instead of crashing.
# - **Country:** converted from text to the `category` type, since it is a label with a fixed set of values rather than free text.
# - **Year:** confirmed as an integer. Since every row is 2023, the column is constant; I keep it so I can add more years later.
# - **Log transformation:** I created a new column `log_spending = log10(health_spending)`. Health spending was heavily right-skewed (skewness 2.16); after the log it is almost perfectly symmetric (skewness ≈ 0.04). I keep the original column as well, so I still have the real dollar values for interpretation.

# #### Step 7: Final check

# In[22]:


print("Final shape:", df_clean.shape)
print("Missing values:", df_clean.isna().sum().sum())
df_clean.describe()


# ### Cleaning Summary
# | Step | Action | Result |
# |---|---|---|
# | Country names | Mapped 24 IHME names to World Bank spelling | Recovered the US, Egypt, Iran, South Korea, etc. |
# | Regions | Excluded through left merge on IHME countries | No aggregates like "World" remain |
# | Missing values | Dropped 15 countries without spending data | 189 complete countries |
# | Duplicates | Checked and removed | 0 found |
# | Outliers | Kept (real values), reduced with log | No data lost |
# | Data types | Numeric, category, int; added `log_spending` | Ready for analysis |
# 
# The cleaned dataset `df_clean` has **189 countries** and is ready for analysis and machine learning.

# ## Machine Learning Plan
# 
# ### What type of machine learning will I use?
# My project question is about predicting a numeric outcome (life expectancy, neurological burden) from health spending, so I will mainly use **supervised learning – regression**.
# 
# 1. **Linear Regression (main model):** Predict `life_expectancy` from `log_spending`. A linear model on the log of spending captures the "diminishing returns" pattern seen in my scatter plot, and its coefficient is easy to interpret (e.g. "each 10× increase in spending is associated with about 8.7 more years of life").
# 2. **Multiple Linear Regression:** Add more features (e.g. neurological burden, and possibly GDP per capita or share of population over 65) to see whether spending still matters after accounting for other factors.
# 3. **Random Forest Regressor (comparison):** A non-linear model that can capture curved relationships and interactions without me specifying them, to compare against linear regression.
# 4. **K-Means Clustering (unsupervised, optional):** Group countries into clusters such as "low spending / low life expectancy" and "high spending / high life expectancy / high neuro burden" to find natural country profiles.
# 
# I will evaluate regression models using a **train/test split** and metrics such as **R²** and **RMSE (root mean squared error)**.
# 
# ### What challenges do I anticipate?
# 1. **Small dataset:** I only have 189 countries (one row per country for 2023). With so few rows, models can easily overfit, and a single train/test split may give unstable results.
# 2. **Skewed data and outliers:** Health spending is heavily right-skewed with 18 high outliers, which can pull a linear model's line toward a few wealthy countries.
# 3. **Confounding variables:** My EDA showed that richer countries have *higher* neurological burden, most likely because their populations are older. Age, income, and education all affect health outcomes, so a model with only spending could give misleading results.
# 4. **Correlation is not causation:** Even a strong model only shows that spending and life expectancy move together, not that spending causes longer lives. Wealthier countries also have better sanitation, nutrition, and education.
# 5. **Multicollinearity:** My features are strongly correlated with each other (0.67–0.85), which makes it hard to separate each one's individual effect in multiple regression.
# 6. **Only one year of data:** Using 2023 alone means I cannot study changes over time, and the effect of spending on health may take years to appear.
# 
# ### How will I address these challenges?
# | Challenge | Plan |
# |---|---|
# | Small dataset | Use **k-fold cross-validation** (e.g. 5-fold) instead of a single split; keep models simple |
# | Skew and outliers | Use `log_spending` instead of raw spending; compare results with and without outliers |
# | Confounding (age) | Download IHME **age-standardized** rates, and add a World Bank indicator for population aged 65+ (SP.POP.65UP.TO.ZS) |
# | Causation | Describe results as associations, not cause and effect |
# | Multicollinearity | Check correlations before adding features; compare simple vs multiple regression |
# | One year only | Possibly add earlier years (e.g. 2015–2023) from the same APIs to increase the data size |

# ## Prior Feedback and Updates 
# 
# ### Other updates based on my own findings
# - **Fixed country name mismatches:** My original merge silently dropped 39 countries, including the United States. I standardized names and now have 189 countries instead of 165.
# - **Switched to a left merge** so missing data is visible instead of hidden.
# - **Added a log transformation** of health spending to handle strong right skew.
# - **Revised my hypothesis:** I expected higher spending to mean lower neurological burden, but the data shows the opposite, likely because wealthier countries have older populations. I plan to use age-standardized rates to account for this.

# # Checkpoint 3
# 

# ## Machine Learning Implementation
# In this section I build regression models to predict **life expectancy** from health spending, neurological burden, and country income group, following the process: Ask → Prepare → Process → Analyze → Evaluate → Share. 

# In[23]:


import sklearn
print(sklearn.__version__)


# ### Step 1: Issues Identified in EDA
# From Checkpoint 2, these issues need to be handled by the ML pipeline:
# - **Skewed data:** health spending is heavily right-skewed (skewness 2.16) → log transform.
# - **Missing values:** some countries have no 2023 spending data → impute instead of dropping.
# - **Different scales:** spending is in thousands of dollars, neuro burden in hundreds/thousands, so features must be scaled.
# - **Confounding:** wealthier countries have older populations, so I add **income group** as a categorical feature.
# - **Unneeded columns:** `country` is only a label and `year` is always 2023, so both are removed.

# In[24]:


# Country income group from the World Bank (categorical feature)
url3 = "https://api.worldbank.org/v2/country?format=json&per_page=400"
d3 = requests.get(url3).json()[1]

income = pd.DataFrame([{"country": x["name"],
                        "income_group": x["incomeLevel"]["value"]}
                       for x in d3 if x["region"]["value"] != "Aggregates"])

# Start from the data BEFORE dropping missing values
ml_df = (neuro_clean
         .merge(spending, on=["country", "year"], how="left")
         .merge(life, on=["country", "year"], how="left")
         .merge(income, on="country", how="left"))

# Only drop rows where the TARGET is missing
ml_df = ml_df.dropna(subset=["life_expectancy"]).reset_index(drop=True)

print("Shape:", ml_df.shape)
print(ml_df.isna().sum())


# ### Building the ML Dataset
# I added a fourth data source, the World Bank country metadata API, to get each country's **income group** (Low, Lower middle, Upper middle, High income). This gives the model a categorical feature.
# 
# Unlike Checkpoint 2, I do **not** drop all rows with missing values. I only drop the 8 rows where the target (life expectancy) is missing, since a model cannot learn without a target. This leaves **196 countries**, with **7 missing health spending values** (e.g. Cuba, Ukraine, Bermuda). These will be filled in by the imputer in my pipeline, so I keep more data for training.

# ## Step: 2 Train/Test split

# In[25]:


from sklearn.model_selection import train_test_split

X = ml_df[["health_spending", "neuro_burden", "income_group"]]
y = ml_df["life_expectancy"]

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=X["income_group"]
)

print("Train:", X_train.shape, " Test:", X_test.shape)
print("\nIncome groups in train:\n", X_train["income_group"].value_counts(normalize=True).round(2))
print("\nIncome groups in test:\n", X_test["income_group"].value_counts(normalize=True).round(2))


# ### Splitting the Data
# - **Features (X):** health spending, neurological burden, income group. `country` and `year` are removed (a label and a constant).
# - **Target (y):** life expectancy.
# - **80/20 split:** with only 196 countries, I keep 80% (156) for training so the model has enough data to learn, and 20% (40) for testing on unseen countries.
# - **Stratified by income group:** a random split could, by chance, put most high-income countries in one set. Stratifying keeps the same proportion of each income group in both sets, so the test set represents the real world. The output confirms the proportions match.
# - **`random_state=42`:** makes the split the same every run, so results are reproducible.
# - **Split before processing:** I split before imputing or scaling so no information from the test set leaks into training.
# - Because the dataset is small, I will also use **5-fold cross-validation** when comparing models.

# ## Step 3: Processing pipeline
# 

# In[26]:


from sklearn.pipeline import Pipeline
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler, OneHotEncoder, FunctionTransformer

# Health spending: fill missing -> log transform -> scale
spending_pipe = Pipeline([
    ("impute", SimpleImputer(strategy="median")),
    ("log", FunctionTransformer(np.log10, feature_names_out="one-to-one")),
    ("scale", StandardScaler()),
])

# Neuro burden: fill missing -> scale
numeric_pipe = Pipeline([
    ("impute", SimpleImputer(strategy="median")),
    ("scale", StandardScaler()),
])

# Income group: fill missing -> one-hot encode
categorical_pipe = Pipeline([
    ("impute", SimpleImputer(strategy="most_frequent")),
    ("onehot", OneHotEncoder(handle_unknown="ignore")),
])

preprocessor = ColumnTransformer([
    ("spending", spending_pipe, ["health_spending"]),
    ("numeric", numeric_pipe, ["neuro_burden"]),
    ("category", categorical_pipe, ["income_group"]),
])

X_train_prepared = preprocessor.fit_transform(X_train)
print("Before:", X_train.shape, " After:", X_train_prepared.shape)
pd.DataFrame(X_train_prepared, columns=preprocessor.get_feature_names_out()).head()


# ### Data Processing Pipeline
# I used a scikit-learn `ColumnTransformer` so each type of column gets the right processing, all inside one reusable pipeline:
# 
# | Column | Steps | Reason |
# |---|---|---|
# | `health_spending` | Median imputation → log10 → StandardScaler | 7 countries are missing spending; the **median** is used instead of the mean because spending is skewed and the mean is pulled up by rich countries. The **log** fixes the right skew (new feature), and scaling puts it on the same scale as the other features. |
# | `neuro_burden` | Median imputation → StandardScaler | No missing values now, but the imputer protects against missing data in the future. Scaling gives it mean 0 and standard deviation 1. |
# | `income_group` | Most-frequent imputation → OneHotEncoder | Models need numbers, not text. One-hot encoding turns the 4 income groups into 4 columns of 0/1, without implying an order. `handle_unknown="ignore"` prevents errors on unseen categories. |
# 
# **Removed features:** `country` (a unique label, not useful for prediction) and `year` (always 2023).
# 
# The pipeline is **fit only on the training data**, so the medians and scaling values come only from training countries, which prevents data leakage. After processing, the 3 original features become **6 columns** (1 spending + 1 neuro burden + 4 income groups).

# ### Step 4: Train and compare models

# In[27]:


from sklearn.linear_model import LinearRegression, Ridge
from sklearn.ensemble import RandomForestRegressor
from sklearn.neighbors import KNeighborsRegressor
from sklearn.model_selection import cross_val_score
from sklearn.metrics import r2_score, mean_absolute_error, mean_squared_error

models = {
    "Linear Regression": LinearRegression(),
    "Ridge Regression": Ridge(alpha=1.0),
    "Random Forest": RandomForestRegressor(n_estimators=200, max_depth=5, random_state=42),
    "K-Nearest Neighbors": KNeighborsRegressor(n_neighbors=5),
}

results = []
for name, model in models.items():
    pipe = Pipeline([("prep", preprocessor), ("model", model)])

    cv_r2 = cross_val_score(pipe, X_train, y_train, cv=5, scoring="r2")
    pipe.fit(X_train, y_train)

    train_pred = pipe.predict(X_train)
    test_pred = pipe.predict(X_test)

    results.append({
        "Model": name,
        "CV R² (mean)": cv_r2.mean(),
        "Train R²": r2_score(y_train, train_pred),
        "Test R²": r2_score(y_test, test_pred),
        "Test MAE (years)": mean_absolute_error(y_test, test_pred),
        "Test RMSE (years)": np.sqrt(mean_squared_error(y_test, test_pred)),
    })

results_df = pd.DataFrame(results).round(3).sort_values("Test R²", ascending=False)
results_df


# ### Testing Multiple Models
# I tested four regression algorithms, each inside the same pipeline so they get identical preprocessing:
# - **Linear Regression** – simple baseline, easy to interpret.
# - **Ridge Regression** – linear regression with a penalty that handles correlated features (my features are correlated 0.67–0.85).
# - **Random Forest** – many decision trees combined; captures non-linear patterns.
# - **K-Nearest Neighbors** – predicts from the 5 most similar countries.
# 
# **Metrics:**
# - **R²** – share of variation in life expectancy explained (1.0 = perfect).
# - **MAE** – average prediction error in years.
# - **RMSE** – like MAE but penalizes large errors more.
# - **5-fold cross-validation R²** – trains and tests on 5 different splits of the training data, giving a more reliable score on a small dataset.
# 
# **Results:**
# | Model | CV R² | Train R² | Test R² | Test MAE | Test RMSE |
# |---|---|---|---|---|---|
# | Ridge Regression | 0.673 | 0.720 | **0.724** | **2.65 yrs** | **3.42 yrs** |
# | Linear Regression | 0.672 | 0.721 | 0.723 | 2.67 yrs | 3.43 yrs |
# | K-Nearest Neighbors | 0.689 | 0.826 | 0.663 | 2.65 yrs | 3.78 yrs |
# | Random Forest | 0.689 | 0.880 | 0.641 | 2.96 yrs | 3.90 yrs |
# 
# **Observations:**
# - The linear models perform best on the test set, explaining about **72%** of the variation in life expectancy, with an average error of about **2.6 years**.
# - **Random Forest and KNN are overfitting:** their training R² (0.88 and 0.83) is much higher than their test R² (0.64 and 0.66). They memorize the training countries but generalize worse, which is expected with only 156 training rows.
# - The linear models have nearly identical train, CV, and test scores, so they generalize consistently.

# In[28]:


fig, ax = plt.subplots(figsize=(8, 4))
sns.barplot(data=results_df, x="Test R²", y="Model", color="#4C72B0", ax=ax)
ax.set_title("Model Comparison: Test R² (higher is better)")
ax.set_xlim(0, 1)
for i, v in enumerate(results_df["Test R²"]):
    ax.text(v + 0.01, i, f"{v:.3f}", va="center")
plt.tight_layout()
plt.show()


# ### Chart 6: Model Comparison
# **Chart type:** Horizontal bar chart (Seaborn)
# **Why this chart:** Bar charts are the clearest way to compare one number across categories, here the test R² of each model.
# 
# **What it shows:** Ridge (0.724) and Linear Regression (0.723) score highest, ahead of KNN (0.663) and Random Forest (0.641). The more complex models scored lower on the test set because they overfit the small training data, which supports choosing Ridge Regression.

# ##  Step 5: Choose and explain the final model

# In[29]:


final_model = Pipeline([("prep", preprocessor), ("model", Ridge(alpha=1.0))])
final_model.fit(X_train, y_train)

coefs = pd.Series(final_model.named_steps["model"].coef_,
                  index=preprocessor.get_feature_names_out()).round(2)
print("Test R²:", round(r2_score(y_test, final_model.predict(X_test)), 3))
coefs.sort_values()


# ### Choosing a Model
# I chose **Ridge Regression** as my final model because:
# 1. It has the **best test performance** (R² = 0.724, MAE = 2.65 years).
# 2. It **does not overfit**: train (0.72), cross-validation (0.67), and test (0.72) scores are close.
# 3. It is **interpretable**: each coefficient shows how a feature relates to life expectancy, which answers my project question directly.
# 4. Its penalty makes it more stable than plain linear regression when features are correlated.
# 
# **What the model tells me:**
# - **Health spending** has a strong positive effect: a 1 standard deviation increase in log spending is linked to about **+3.1 years** of life expectancy, even after accounting for income group.
# - **Income group** matters a lot: high-income countries are about +3.2 years above average and low-income countries about −3.1 years below.
# - **Neuro burden** has a small positive coefficient. This is not because neurological disease helps people live longer; it reflects that countries with longer lives have older populations with more age-related disease (the confounding found in EDA).
# 
# **Limitations:** the dataset is small (196 countries, one year), and the results show association, not causation. Next steps could include adding the share of the population aged 65+ and IHME age-standardized rates.

# In[30]:


results_test = pd.DataFrame({
    "country": ml_df.loc[X_test.index, "country"],
    "income_group": X_test["income_group"],
    "actual": y_test,
    "predicted": final_model.predict(X_test),
})
results_test["error"] = (results_test["actual"] - results_test["predicted"]).round(1)

fig = px.scatter(
    results_test, x="predicted", y="actual",
    color="income_group", hover_name="country",
    hover_data={"error": True, "predicted": ":.1f", "actual": ":.1f"},
    category_orders={"income_group": ["Low income", "Lower middle income",
                                      "Upper middle income", "High income"]},
    labels={"predicted": "Predicted life expectancy (years)",
            "actual": "Actual life expectancy (years)",
            "income_group": "Income group"},
    title="Ridge Regression: Predicted vs Actual Life Expectancy (Test Set)"
)

# Perfect-prediction line
low = results_test[["actual", "predicted"]].min().min()
high = results_test[["actual", "predicted"]].max().max()
fig.add_shape(type="line", x0=low, y0=low, x1=high, y1=high,
              line=dict(color="gray", dash="dash"))
fig.show()

print("Countries predicted within 3 years:", (results_test["error"].abs() <= 3).sum(), "of", len(results_test))
results_test.sort_values("error").iloc[[0, 1, -2, -1]]


# ### Chart 7: Predicted vs Actual Life Expectancy
# **Chart type:** Interactive scatter plot with a reference line (Plotly)
# **Why this chart:** It is the standard way to evaluate a regression model visually. Each dot is a test-set country the model has never seen. The dashed gray line shows perfect predictions: dots on the line were predicted exactly, dots **below** the line live shorter lives than predicted, and dots **above** live longer. Color shows income group, and hovering shows the country name and error.
# 
# **What it shows:**
# - Most dots are close to the line: **26 of the 40** test countries are predicted within 3 years, which matches the model's average error of 2.65 years.
# - **Biggest under-performers (below the line):** the **United States** is predicted at 84.2 years but actually reaches 78.4 (about −5.8 years) despite having one of the highest health spending levels in the world. The Marshall Islands and Russia are also well below.
# - **Biggest over-performers (above the line):** **Bangladesh** reaches 74.7 years versus a prediction of about 66 (+8.7), and the Maldives, Kuwait, and Nicaragua all live about 6 years longer than predicted.
# 
# **Insight:** Spending explains a lot, but not everything. The US shows that high spending does not guarantee long lives (factors like healthcare access, inequality, and lifestyle matter), while Bangladesh shows that low-cost public health measures can achieve more than spending alone predicts.

# ### Checkpoint 3 updates
# - Added a fourth data source (World Bank income groups) to include a categorical feature.
# - Kept rows with missing spending and handled them with imputation in a scikit-learn pipeline, instead of dropping them.
# - Built a pipeline with imputation, log transformation, scaling, and one-hot encoding.
# - Compared 4 regression models and selected Ridge Regression.

# ## Resources and References
# *What resources and references have you used for this project?*
# 📝 <!-- Answer Below -->

# I import the two World Bank indicators via API and the IHME data from CSV, then merge them on country and year into one table for analysis.<br>
# 
# https://data360.worldbank.org/en/api <br>
# https://vizhub.healthdata.org/gbd-results/
# 
# 
# ##### Resources <br>
# https://seaborn.pydata.org/ <br>
# https://plotly.com/python/ <br>
# https://pandas.pydata.org/docs/ <br>
# https://scikit-learn.org/stable/
# 

# In[31]:


# ⚠️ Make sure you run this cell at the end of your notebook before every submission!
get_ipython().system('jupyter nbconvert --to python source.ipynb')

