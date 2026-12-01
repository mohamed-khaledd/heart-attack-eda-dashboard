# Heart Disease Indicators Analysis & Dashboard (CDC 2022)

**Team Members:** Mohamed Khaled · Mohamed Hesham · Ebrahim Ahmed

An exploratory data analysis (EDA) and interactive Streamlit dashboard based on the **CDC 2022 BRFSS US Health Survey** (445,132 raw respondents; 441,891 cleaned records) examining how self-reported heart attack prevalence varies across demographics, lifestyle habits, BMI, and chronic health conditions.

## Live App
- **Streamlit Dashboard:** [Open Live App](https://heart-disease-dashboard-project.streamlit.app)

---

## Research Questions
How does the sample prevalence of a past heart attack (`HadHeartAttack == "Yes"`, overall baseline **5.7%**) vary across key risk indicators—and do these patterns hold within the same age groups?

1. **Demographics (Q1–Q2):** How does prevalence change with age and sex, and do differences across US states and race/ethnicity groups remain after adjusting for age?
2. **Lifestyle Habits (Q3–Q5):** How are smoking status, physical activity, sleep duration, and alcohol use associated with heart attack history?
3. **Body Measurements (Q6):** How does prevalence vary across BMI categories, both overall and within age bands?
4. **Health Conditions (Q7–Q8):** Which chronic conditions show the strongest associations, and how does prevalence scale with multiple conditions (multimorbidity)?

---

## Key Findings
- **Age is the dominant factor:** Prevalence rises monotonically from **0.46% (18–24)** to **14.06% (80+)**—roughly a **30x** increase—making age the primary confounder across almost all variables.
- **Persistent sex gap:** Males report higher prevalence than females overall (**7.43% vs. 4.13%**) and within every age group.
- **Geography vs. age:** Appalachian and South-Central states (**West Virginia 8.52%**, **Kentucky 7.97%**, **Arkansas 7.94%**, **Tennessee 7.36%**, **Oklahoma 7.35%**) remain at the top after direct age standardisation, while older-population states like **Florida** drop from 3rd crude (**7.67%**) to 8th age-adjusted (**6.67%**).
- **Race & ethnicity (Q2b):** Crude rates are shaped by age mix (41.4% of White vs. 16.0% of Hispanic respondents are 65+). After direct age standardisation, **Multi Racial (8.73%)**, **Other Race (6.75%)**, and **Hispanic (6.12%)** exceed **White (5.55%)** and **Black (5.30%)**, and males remain higher than females in all 5 groups (1.35–1.88x).
- **Smoking:** Never-smokers have the lowest rate (**3.81%**) in every age band. Former smokers (**8.64%**) appear close to daily smokers (**8.91%**) in crude rates only because they are older; within the same age group, daily smokers sit consistently higher.
- **Physical activity, sleep & alcohol:** Inactive adults show roughly **2x** higher prevalence (**9.24% vs. 4.55%**) across all 13 age groups. Sleep follows a **U-shape**, lowest at **7 h (3.97%)** and more than double at **≤5 h (8.46%)** and **≥9 h (8.89%)**. Non-drinkers show higher prevalence than drinkers (**7.55% vs. 4.06%**), likely reflecting the *sick-quitter* effect rather than a protective effect.
- **BMI:** Lowest in Normal weight (**4.59%**). The crude plateau above BMI 30 disappears within age groups (40+), where prevalence climbs steadily across Obesity classes I–III.
- **Chronic conditions (Q7):** **Angina** (crude PR 15.7; age-standardised **13.28**) and **Stroke** (5.5; **4.76**) show the strongest links, followed by **COPD** (3.6; **2.82**), **Kidney Disease** (3.5; **2.71**), and **Diabetes** (3.4; **2.49**), with **Asthma** weakest (1.3; **1.48**).
- **Multimorbidity:** Prevalence jumps **28x** from **1.29% (0 conditions)** to **36.25% (5+ conditions)**, and the steep climb holds even when excluding Angina and Stroke (**2.30%** to **20.34%**).

---

## Limitations
- **Cross-sectional & self-reported:** Captures *ever had* associations only—cannot establish causation, temporal order, or risk over time, and excludes fatal cases (survivorship bias).
- **Coarse binary variables:** `AlcoholDrinkers` and `PhysicalActivities` are Yes/No indicators without dose, frequency, or intensity.
- **Missing values:** 44.7% of raw rows had at least one missing value; rows were dropped only for missing `HadHeartAttack`, and each chart uses available records for its columns.

---

## Run Locally
```bash
uv sync
uv run streamlit run app.py