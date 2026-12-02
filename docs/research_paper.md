# Employee Engagement, Satisfaction, and Burnout Diagnostic Analysis at Palo Alto Networks

**Document:** `docs/research_paper.md`  
**Dataset:** `Palo Alto Networks.csv` ($N = 1{,}470$ employees, 31 variables, 0 missing values)  
**Scope:** Exploratory Data Analysis, Composite Index Methodology, Burnout Segmentation, Workload & Career-Stage Diagnostics, and Prioritised Human-Centred Recommendations  

---

## Abstract

High-performance cybersecurity organizations face sustained operational intensity where employee burnout and disengagement frequently precede voluntary turnover. Traditional HR analytics rely on lagging attrition metrics that surface problems only after talent has decided to leave. Using cross-sectional workforce data from Palo Alto Networks ($N = 1{,}470$; overall attrition rate $16.12\%$, $n = 237$), this study constructs a unified **Engagement Index (0–100)** from four validated 1–4 ordinal experience scales and pairs it with a three-tier **Burnout Risk** classification anchored on overtime exposure ($28.3\%$, $n = 416$) and poor work-life balance ($\text{WLB} \le 2$, $28.8\%$, $n = 424$).

Three headline findings emerge:

1. **Engagement is moderate and unevenly distributed:** The organization-wide Engagement Index averages **57.44** ($\text{SD} = 16.80$, median $= 58.33$), with **24.0%** of employees ($n = 353$) in the **Low Engagement ($<50$)** band—a segment exhibiting a **27.20%** attrition rate versus **10.25%** in the High Engagement ($\ge 75$) band.
2. **Burnout risk concentrates sharply in a 126-employee pocket:** Employees experiencing both overtime and poor work-life balance (**High Burnout**, $n = 126$, $8.6\%$ of headcount) record a **33.33%** attrition rate—**3.65×** the Low Burnout tier ($9.13\%$). Within the extreme cell ($\text{OverTime} = \text{Yes}$ and $\text{WLB} = 1$, $n = 22$), attrition reaches **45.45%** despite an above-average Engagement Index of **67.05**, revealing an **"engaged burnout"** pattern where committed contributors overextend and exit.
3. **Workload intensity and promotion lag compound risk:** Overtime workers ($30.5\%$ vs. $10.4\%$ attrition, $\chi^2 = 87.56, p = 8.16 \times 10^{-21}$), frequent business travelers ($24.9\%$ vs. $8.0\%$ for non-travelers), very long commuters ($21\text{–}29$ units: $22.1\%$ attrition, $31.9\%$ Low Engagement), mid-career Level 3 staff ($55.81$ Engagement, $27.1\%$ Low Engagement), and employees waiting $6+$ years since last promotion ($56.51$ Engagement, $16.3\%$ attrition) represent the highest-leverage preventive intervention targets.

All attrition comparisons are explicitly **descriptive and cross-sectional**, not causal. The paper closes with a prioritised, human-centred intervention roadmap grounded in Job Demands–Resources (JD–R) theory and burnout prevention literature.

---

## 1. Introduction & Diagnostic Purpose

In cybersecurity and enterprise technology, talent retention is both a productivity imperative and an operational security concern. Reactive exit-interview programs diagnose turnover only after institutional knowledge is lost. This diagnostic study shifts the analytical lens upstream—from **reactive attrition modeling** to **preventive employee experience monitoring**—by:

1. Validating and normalizing multi-dimensional satisfaction and involvement scales into a single, reproducible **Engagement Index (0–100)**.
2. Segmenting the workforce into actionable **Burnout Risk Tiers** (Low, Medium, High) using observable workload and recovery signals (`OverTime` and `WorkLifeBalance`).
3. Quantifying how **workload stressors** (overtime, business travel, commute distance) and **career-stage dynamics** (job level, company tenure, role tenure, promotion lag) relate to engagement and turnover.
4. Establishing a transparent **KPI framework** that feeds directly into the organization's live Streamlit diagnostic dashboard.

---

## 2. Data Validation & Exploratory Data Analysis (EDA)

### 2.1 Dataset Integrity & Schema Validation

The source dataset (`Palo Alto Networks.csv`) contains **$1{,}470$ employee records** across **31 fields** with **zero missing values** ($0$ nulls across all $45{,}570$ cells). All five 1–4 ordinal experience scales (`JobInvolvement`, `JobSatisfaction`, `EnvironmentSatisfaction`, `RelationshipSatisfaction`, `WorkLifeBalance`) were validated to lie strictly within $\{1, 2, 3, 4\}$ with no out-of-range values. `Attrition` is encoded as a binary indicator (`0` = Stayed, $n = 1{,}233$, $83.88\%$; `1` = Left, $n = 237$, $16.12\%$).

### 2.2 Workforce Profile & Continuous Distributions

| Variable | Mean | SD | Median | IQR (25th–75th) | Min | Max |
| :---- | ----: | ----: | ----: | ----: | ----: | ----: |
| Age (years) | 36.92 | 9.14 | 36.0 | 30.0 – 43.0 | 18 | 60 |
| DistanceFromHome | 9.19 | 8.11 | 7.0 | 2.0 – 14.0 | 1 | 29 |
| MonthlyIncome (USD) | 6,502.93 | 4,707.96 | 4,919.0 | 2,911.0 – 8,379.0 | 1,009 | 19,999 |
| TotalWorkingYears | 11.28 | 7.78 | 10.0 | 6.0 – 15.0 | 0 | 40 |
| YearsAtCompany | 7.01 | 6.13 | 5.0 | 3.0 – 9.0 | 0 | 40 |
| YearsInCurrentRole | 4.23 | 3.62 | 3.0 | 2.0 – 7.0 | 0 | 18 |
| YearsSinceLastPromotion | 2.19 | 3.22 | 1.0 | 0.0 – 3.0 | 0 | 15 |
| YearsWithCurrManager | 4.12 | 3.57 | 3.0 | 2.0 – 7.0 | 0 | 17 |
| NumCompaniesWorked | 2.69 | 2.50 | 2.0 | 1.0 – 4.0 | 0 | 9 |
| PercentSalaryHike (%) | 15.21 | 3.66 | 14.0 | 12.0 – 18.0 | 11 | 25 |
| TrainingTimesLastYear | 2.80 | 1.29 | 3.0 | 2.0 – 3.0 | 0 | 6 |

**Demographic & Structural Composition:**

- **Departments:** Research & Development ($n = 961$, $65.4\%$), Sales ($n = 446$, $30.3\%$), Human Resources ($n = 63$, $4.3\%$).
- **Gender:** Male ($n = 882$, $60.0\%$), Female ($n = 588$, $40.0\%$).
- **Marital Status:** Married ($n = 673$, $45.8\%$), Single ($n = 470$, $32.0\%$), Divorced ($n = 327$, $22.2\%$).
- **Overtime Exposure:** $416$ employees ($28.3\%$) work overtime (`OverTime = Yes`); $1{,}054$ ($71.7\%$) do not.
- **Business Travel:** `Travel_Rarely` ($n = 1{,}043$, $71.0\%$), `Travel_Frequently` ($n = 277$, $18.8\%$), `Non-Travel` ($n = 150$, $10.2\%$).

### 2.3 Ordinal Experience Scale Distributions

| Experience Dimension (1–4 Scale) | Rating 1 (%) | Rating 2 (%) | Rating 3 (%) | Rating 4 (%) | Raw Mean (SD) | Normalized Mean (0–100) | Low (1–2) Share |
| :---- | ----: | ----: | ----: | ----: | ----: | ----: | ----: |
| `JobInvolvement` | 83 (5.6%) | 375 (25.5%) | 868 (59.0%) | 144 (9.8%) | 2.73 (0.71) | 57.66 | 31.2% |
| `JobSatisfaction` | 289 (19.7%) | 280 (19.0%) | 442 (30.1%) | 459 (31.2%) | 2.73 (1.10) | 57.62 | 38.7% |
| `EnvironmentSatisfaction` | 284 (19.3%) | 287 (19.5%) | 453 (30.8%) | 446 (30.3%) | 2.72 (1.09) | 57.39 | 38.8% |
| `RelationshipSatisfaction` | 276 (18.8%) | 303 (20.6%) | 459 (31.2%) | 432 (29.4%) | 2.71 (1.08) | 57.07 | 39.4% |
| `WorkLifeBalance` | 80 (5.4%) | 344 (23.4%) | 893 (60.7%) | 153 (10.4%) | 2.76 (0.71) | 58.71 | 28.8% |

While all five dimensions cluster tightly around a raw mean of $2.71\text{–}2.76$, their dispersion differs markedly: `JobSatisfaction`, `EnvironmentSatisfaction`, and `RelationshipSatisfaction` are bimodal/flat ($\text{SD} \approx 1.08\text{–}1.10$, with nearly **39%** of employees scoring 1 or 2), whereas `JobInvolvement` and `WorkLifeBalance` concentrate heavily at rating 3 ($\approx 60\%$).

---

## 3. KPI Framework & Engagement Index Construction

### 3.1 Methodology & Theoretical Grounding

To make ordinal survey items comparable on an intuitive $0\text{–}100$ scale without floating-point boundary drift, the **Engagement Index** is computed from the row mean of the four 1–4 experience dimensions, min-max normalized to $[0, 100]$, and rounded to 6 decimal places prior to band assignment:

$$\bar{x}_i = \frac{1}{4}\left(\text{JobInv}_i + \text{JobSat}_i + \text{EnvSat}_i + \text{RelSat}_i\right), \qquad \text{EngagementIndex}_i = \operatorname{round}\!\left(\frac{\bar{x}_i - 1}{3} \times 100,\; 6\right)$$

For dimension-level diagnostics, each individual item $x_{ij}$ is normalized via $z_{ij} = \frac{x_{ij} - 1}{3} \times 100 \in \{0, 33.33, 66.67, 100\}$.

**Psychometric Note (Formative vs. Reflective Construct):** Pairwise Pearson correlations among the four raw engagement dimensions are near zero ($|r| \le 0.034$ across all pairs). Consequently, the Engagement Index functions as a **formative composite index**—aggregating four distinct, non-redundant facets of workplace experience (task absorption, role satisfaction, physical/cultural environment, and interpersonal climate) rather than a single unidimensional latent trait. This aligns with multi-component engagement frameworks (Kahn, 1990; Schaufeli et al., 2002) and justifies tracking **Satisfaction Stability** alongside the mean score so that an employee with high job satisfaction ($100$) and poor environment satisfaction ($0$) is not masked by a middling average ($50$).

### 3.2 KPI Definition Table

| KPI | Formula / Operational Definition | Scale | Org-Wide Mean (SD) | Diagnostic Purpose |
| :-------- | :------------------------ | :-------: | :--------: | :--------- |
| **Engagement Index** | $\operatorname{round}\!\left(\frac{\bar{x}_i - 1}{3} \times 100,\; 6\right)$ across `JobInvolvement`, `JobSatisfaction`, `EnvironmentSatisfaction`, `RelationshipSatisfaction` | 0–100 (higher = better) | **57.44** (16.80) | Unified measure of overall employee experience health |
| **Burnout Risk Score** | $50 \times \mathbb{I}(\text{OverTime}=\text{Yes}) + 50 \times \frac{4 - \text{WorkLifeBalance}}{3}$ | 0–100 (higher = worse) | **34.80** (25.70) | Continuous early-warning indicator of chronic overwork + poor recovery |
| **Work-Life Balance Index** | Mean of `WorkLifeBalance` (raw 1–4; also expressible as 0–100 normalized) | 1–4 (0–100) | **2.76** (0.71) [58.71] | Tracks perceived capacity to recover outside work |
| **Satisfaction Stability Score** | $100 - \left(\frac{\sigma_{\text{pop}}(z_{i,1..4})}{50} \times 100\right)$, where $50$ is the max possible SD on $[0,100]$ | 0–100 (higher = more consistent) | **45.25** (20.30) | Detects polarized experience (e.g., liking the role but disliking the environment) |
| **Workload Stress Indicator** | $50 \times \mathbb{I}(\text{OverTime}=\text{Yes}) + 50 \times \text{TravelScore}$, where Non-Travel $= 0$, Rarely $= 0.5$, Frequently $= 1.0$ | 0–100 (higher = worse) | **41.31** (26.65) | Quantifies combined intensity of overtime and business travel |

### 3.3 Engagement Index Bands

Employees are segmented into three engagement bands using the rounded Engagement Index: **Low ($<50$)**, **Medium ($50\text{–}<75$)**, and **High ($\ge 75$)**.

| Engagement Band | Headcount ($n$) | Share of Workforce | Mean Engagement | OverTime Rate | Mean WLB (1–4) | Attrition ($n$) | Attrition Rate |
| :---- | ----: | ----: | ----: | ----: | ----: | ----: | ----: |
| **Low ($<50$)** | 353 | 24.0% | 34.99 | 22.7% | 2.77 | 96 | **27.20%** |
| **Medium ($50\text{–}<75$)** | 795 | 54.1% | 58.31 | 28.3% | 2.76 | 108 | **13.58%** |
| **High ($\ge 75$)** | 322 | 21.9% | 79.89 | 34.5% | 2.76 | 33 | **10.25%** |
| **Organization Total** | **1,470** | **100.0%** | **57.44** | **28.3%** | **2.76** | **237** | **16.12%** |

**Key Observation:** Nearly one-quarter of the workforce ($24.0\%$, $n = 353$) falls into the Low Engagement band, yet this cohort accounts for **40.5% of all departures** ($96 / 237$), with an attrition rate (**27.20%**) more than **2.65×** the High Engagement band (**10.25%**). Notably, overtime prevalence *increases* with engagement band ($22.7\% \to 28.3\% \to 34.5\%$), indicating that highly engaged employees are disproportionately absorbing overtime—creating a secondary burnout vulnerability even among top-band contributors.

---

## 4. Burnout Risk Segmentation

Following the Job Demands–Resources (JD–R) model (Bakker & Demerouti, 2007) and Maslach & Leiter's (2016) burnout framework, chronic job demands (`OverTime = Yes`) combined with depleted recovery (`WorkLifeBalance <= 2`) define three actionable burnout tiers:

- **High Burnout Risk:** `OverTime = Yes` **AND** `WorkLifeBalance <= 2`
- **Medium Burnout Risk:** `OverTime = Yes` **OR** `WorkLifeBalance <= 2` (exclusively one stressor)
- **Low Burnout Risk:** `OverTime = No` **AND** `WorkLifeBalance >= 3`

### 4.1 Burnout Tier Summary

| Burnout Tier | Headcount ($n$) | Share | Mean Engagement | Mean WLB | Median Income (USD) | Attrition ($n$) | Attrition Rate | Relative Risk vs. Low |
| :---- | ----: | ----: | ----: | ----: | ----: | ----: | ----: | ----: |
| **Low** | 756 | 51.4% | 56.67 | 3.15 | 4,890 | 69 | **9.13%** | 1.00× |
| **Medium** | 588 | 40.0% | 57.85 | 2.46 | 4,998 | 126 | **21.43%** | 2.35× |
| **High** | 126 | 8.6% | 60.12 | 1.83 | 4,602 | 42 | **33.33%** | **3.65×** |

### 4.2 OverTime × WorkLifeBalance Interaction Matrix

| OverTime | WLB = 1 (Poor) | WLB = 2 (Fair) | WLB = 3 (Good) | WLB = 4 (Excellent) |
| :---- | :----: | :----: | :----: | :----: |
| **No** ($n = 1{,}054$) | $n = 58$ · Attr: **25.86%** · Eng: 50.86 | $n = 240$ · Attr: **10.83%** · Eng: 57.92 | $n = 639$ · Attr: **8.45%** · Eng: 56.65 | $n = 117$ · Attr: **12.82%** · Eng: 56.77 |
| **Yes** ($n = 416$) | $n = 22$ · Attr: **45.45%** · Eng: **67.05** | $n = 104$ · Attr: **30.77%** · Eng: 58.65 | $n = 254$ · Attr: **28.74%** · Eng: 58.86 | $n = 36$ · Attr: **33.33%** · Eng: 61.57 |

**Diagnostic Insight — The "Engaged Burnout" Paradox:** Even when `WorkLifeBalance` is rated Good (3) or Excellent (4), `OverTime = Yes` elevates attrition to **28.7%–33.3%**. When `OverTime = Yes` collides with `WLB = 1`, attrition surges to **45.45%** ($10/22$) *despite* the highest mean Engagement Index in the matrix (**67.05**). Relying on an engagement score alone would miss this cohort entirely; pairing Engagement with Burnout Risk is essential.

### 4.3 Cross-Tabulation: Engagement Band × Burnout Tier (Attrition Rate %)

| Engagement Band | Low Burnout | Medium Burnout | High Burnout |
| :---- | :----: | :----: | :----: |
| **High ($\ge 75$)** | 4.1% ($n=146$) | 12.9% ($n=140$) | **25.0%** ($n=36$) |
| **Medium ($50\text{–}<75$)** | 6.3% ($n=411$) | 17.7% ($n=317$) | **38.8%** ($n=67$) |
| **Low ($<50$)** | 18.6% ($n=199$) | **39.7%** ($n=131$) | **30.4%** ($n=23$) |

High Engagement provides a strong buffer when burnout is Low ($4.1\%$ attrition), but **does not immunize** employees against High Burnout ($25.0\%$ attrition—a **6.1×** jump).

---

## 5. Workload & Stress Analysis

### 5.1 Overtime vs. Non-Overtime

| OverTime Status | $n$ (%) | Mean Engagement | Low Eng % | Mean WLB | High Burnout % | Attrition ($n$) | Attrition Rate |
| :---- | ----: | ----: | ----: | ----: | ----: | ----: | ----: |
| **No** | 1,054 (71.7%) | 56.63 | 25.9% | 2.77 | 0.0% | 110 | **10.4%** |
| **Yes** | 416 (28.3%) | 59.48 | 19.2% | 2.73 | 30.3% | 127 | **30.5%** |

Overtime is the single strongest categorical correlate of turnover in the dataset ($\chi^2 = 87.56, p = 8.16 \times 10^{-21}$): overtime employees account for **28.3%** of headcount but **53.6%** of all departures ($127/237$).

### 5.2 Business Travel Frequency

| Business Travel | $n$ (%) | Mean Engagement | Low Eng % | OverTime % | High Burnout % | Attrition ($n$) | Attrition Rate |
| :---- | ----: | ----: | ----: | ----: | ----: | ----: | ----: |
| **Non-Travel** | 150 (10.2%) | 57.83 | 22.7% | 23.3% | 6.7% | 12 | **8.0%** |
| **Travel_Rarely** | 1,043 (71.0%) | 57.15 | 24.4% | 28.3% | 9.0% | 156 | **15.0%** |
| **Travel_Frequently** | 277 (18.8%) | 58.30 | 23.1% | 31.0% | 7.9% | 69 | **24.9%** |

Attrition scales monotonically with travel frequency—more than tripling from **8.0%** (`Non-Travel`) to **24.9%** (`Travel_Frequently`), while overtime prevalence rises from $23.3\%$ to $31.0\%$.

### 5.3 Commute Distance Bands

| Commute Band (`DistanceFromHome`) | $n$ (%) | Mean Engagement | Low Eng % | Mean WLB | OverTime % | High Burnout % | Attrition Rate |
| :---- | ----: | ----: | ----: | ----: | ----: | ----: | ----: |
| **1–5 (Short)** | 632 (43.0%) | 57.38 | 22.5% | 2.79 | 27.2% | 8.7% | **13.8%** |
| **6–10 (Moderate)** | 394 (26.8%) | 57.59 | 23.6% | 2.75 | 27.2% | 6.6% | **14.5%** |
| **11–20 (Long)** | 240 (16.3%) | 57.88 | 22.1% | 2.73 | 31.7% | 9.6% | **20.0%** |
| **21–29 (Very Long)** | 204 (13.9%) | 56.78 | **31.9%** | 2.74 | 29.9% | **10.8%** | **22.1%** |

Employees commuting $21\text{–}29$ units ($n = 204$) exhibit the **highest Low-Engagement rate (31.9%)**, the **highest High-Burnout concentration (10.8%)**, and a **22.1%** attrition rate (vs. $13.8\%$ for short commutes), underscoring commute friction as an actionable lever for hybrid/flexible scheduling.

---

## 6. Department, Role & Career-Stage Engagement Analysis

### 6.1 Department & Job Role Breakdown

| Department / Job Role | $n$ (%) | Mean Engagement | Low Eng % | Mean WLB | OverTime % | High Burnout ($n$, %) | Attrition ($n$, %) | Median Income (USD) |
| :------------ | ----: | ----: | ----: | ----: | ----: | ----: | ----: | ----: |
| **Research & Development** | **961 (65.4%)** | **57.67** | **23.3%** | **2.73** | **28.2%** | **85 (8.8%)** | **133 (13.8%)** | **4,374** |
| — Research Scientist | 292 (19.9%) | 58.36 | 22.9% | 2.68 | 33.2% | 32 (**11.0%**) | 47 (16.1%) | 2,887 |
| — Laboratory Technician | 259 (17.6%) | 56.60 | 23.9% | 2.72 | 23.9% | 24 (9.3%) | 62 (**23.9%**) | 2,886 |
| — Manufacturing Director | 145 (9.9%) | 58.39 | 20.0% | 2.77 | 26.9% | 11 (7.6%) | 10 (6.9%) | 6,447 |
| — Healthcare Representative | 131 (8.9%) | 58.21 | 23.7% | 2.70 | 28.2% | 8 (6.1%) | 9 (6.9%) | 6,811 |
| — Research Director | 80 (5.4%) | **55.52** | **31.2%** | 2.86 | 28.7% | 7 (8.8%) | 2 (2.5%) | 16,510 |
| **Sales** | **446 (30.3%)** | **56.89** | **26.5%** | **2.82** | **28.7%** | **39 (8.7%)** | **92 (20.6%)** | **5,754** |
| — Sales Executive | 326 (22.2%) | 57.03 | 27.3% | 2.80 | 28.8% | 29 (8.9%) | 57 (17.5%) | 6,231 |
| — Sales Representative | 83 (5.6%) | 56.02 | 26.5% | 2.89 | 28.9% | 6 (7.2%) | 33 (**39.8%**) | 2,579 |
| **Human Resources** | **63 (4.3%)** | **57.67** | **17.5%** | **2.92** | **27.0%** | **2 (3.2%)** | **12 (19.0%)** | **3,886** |
| — Human Resources (IC) | 52 (3.5%) | 56.89 | 19.2% | 2.92 | 25.0% | 2 (3.8%) | 12 (23.1%) | 3,093 |
| **Cross-Dept: Manager** | 102 (6.9%) | 58.82 | 17.6% | 2.77 | 26.5% | 7 (6.9%) | 5 (4.9%) | 17,454 |

*Note: `Manager` ($n = 102$) spans R&D ($54$), Sales ($37$), and HR ($11$) and is shown separately for role-level clarity while included in department totals.*

**Role-Level Highlights:**

- **Acute Attrition & Pay-Compression Roles:** `Sales Representative` (**39.8%** attrition, median income $\$2{,}579$) and `Laboratory Technician` (**23.9%** attrition, $\$2{,}886$, $9.3\%$ High Burnout).
- **Highest Burnout Concentration:** `Research Scientist` (**11.0%** High Burnout, $n = 32$; **33.2%** overtime; lowest WLB at $2.68$).
- **Quiet Disengagement at Seniority:** `Research Director` has the **lowest Engagement Index (55.52)** and **highest Low-Engagement share (31.2%)** across all nine roles, yet only **2.5%** attrition—a classic "golden handcuffs" retention pattern where disengagement erodes leadership effectiveness rather than triggering immediate exit.

### 6.2 Career-Stage & Stagnation-Linked Disengagement

| Career-Stage Dimension | Segment | $n$ (%) | Mean Engagement | Low Eng % | OverTime % | High Burnout % | Attrition Rate |
| :---- | :---- | ----: | ----: | ----: | ----: | ----: | ----: |
| **Job Level** | Level 1 (Entry) | 543 (36.9%) | 57.52 | 22.1% | 28.7% | 9.9% | **26.3%** |
| | Level 2 (Mid-Junior) | 534 (36.3%) | 57.52 | 26.0% | 27.3% | 6.9% | 9.7% |
| | **Level 3 (Mid-Senior)** | **218 (14.8%)** | **55.81** | **27.1%** | 28.9% | 8.3% | **14.7%** |
| | Level 4 (Senior) | 106 (7.2%) | 59.43 | 19.8% | 31.1% | **11.3%** | 4.7% |
| | Level 5 (Executive) | 69 (4.7%) | 58.21 | 20.3% | 26.1% | 7.2% | 7.2% |
| **Years at Company** | 0–2 yrs | 342 (23.3%) | 57.36 | 24.6% | 30.4% | **10.2%** | **29.8%** |
| | 3–5 yrs | 434 (29.5%) | 56.84 | 26.0% | 29.3% | 9.2% | 13.8% |
| | 6–10 yrs | 448 (30.5%) | 58.15 | 22.3% | 26.8% | 7.6% | 12.3% |
| | 11–20 yrs | 180 (12.2%) | 57.41 | 21.7% | 23.9% | 6.1% | 6.7% |
| | 21+ yrs | 66 (4.5%) | 57.07 | 25.8% | **33.3%** | 9.1% | 12.1% |
| **Years in Current Role** | 0–1 yrs | 301 (20.5%) | 57.34 | 25.9% | 30.9% | 9.0% | **27.9%** |
| | 2–4 yrs | 611 (41.6%) | 57.15 | 24.1% | 28.8% | **10.0%** | 16.2% |
| | 5–7 yrs | 295 (20.1%) | 57.85 | 24.1% | 25.4% | 7.1% | 11.5% |
| | 8+ yrs | 263 (17.9%) | 57.76 | 21.7% | 27.4% | 6.5% | 7.6% |
| **Years Since Last Promotion** | 0 yrs | 581 (39.5%) | 56.66 | 26.0% | 29.4% | 8.6% | 18.9% |
| | 1–2 yrs | 516 (35.1%) | 58.11 | 22.9% | 28.1% | 8.3% | 14.7% |
| | 3–5 yrs | 158 (10.7%) | 59.39 | 18.4% | 25.3% | 9.5% | 10.1% |
| | **6+ yrs** | **215 (14.6%)** | **56.51** | **25.6%** | 27.9% | 8.4% | **16.3%** |

**Stagnation-Linked Disengagement Patterns:**

1. **Mid-Career Trough (Job Level 3):** Level 3 employees ($n = 218$) post the **lowest Engagement Index (55.81)** and **highest Low-Engagement share (27.1%)**, alongside a rebound in attrition ($14.7\%$ vs. $9.7\%$ at Level 2).
2. **Promotion-Lag Cliff ($6+$ Years Since Last Promotion):** Engagement rises from $0$ to $3\text{–}5$ years post-promotion ($56.66 \to 59.39$, Low Engagement falling $26.0\% \to 18.4\%$) while attrition drops ($18.9\% \to 10.1\%$), but after **6+ years without promotion** ($n = 215$), Engagement drops sharply to **56.51**, Low Engagement rebounds to **25.6%**, and attrition climbs back to **16.3%**.
3. **Early-Tenure Vulnerability ($0\text{–}2$ Years):** Nearly **30%** ($29.8\%$) of employees in their first two years leave, coinciding with elevated overtime ($30.4\%$) and High Burnout ($10.2\%$).

---

## 7. Engagement vs. Attrition (Descriptive, Non-Causal Comparison)

> **Methodological Caveat:** Because `Palo Alto Networks.csv` is a single-wave, cross-sectional dataset without longitudinal timestamps, all differences between employees who stayed and employees who left are **strictly descriptive**. They cannot establish whether low engagement or burnout *caused* attrition, or whether unmeasured factors (e.g., external job offers, compensation benchmarks, or manager quality) drove both.

| Metric | Stayed ($n = 1{,}233$) Mean (SD) | Left ($n = 237$) Mean (SD) | Difference (Left − Stayed) | Cohen's $d$ | Welch's $t$-test $p$-value |
| :---- | ----: | ----: | ----: | ----: | ----: |
| **Workload Stress Indicator (0–100)** | 38.14 (25.18) | 57.81 (28.04) | **+19.67** | **+0.738** | $8.99 \times 10^{-21}$ |
| **Burnout Risk Score (0–100)** | 32.04 (24.29) | 49.16 (28.03) | **+17.12** | **+0.653** | $1.07 \times 10^{-16}$ |
| **Engagement Index (0–100)** | 58.79 (16.09) | 50.42 (18.60) | **−8.36** | **−0.481** | $3.78 \times 10^{-10}$ |
| `MonthlyIncome` (USD) | 6,832.74 (4,818.21) | 4,787.09 (3,640.21) | −2,045.65 | −0.479 | $4.43 \times 10^{-13}$ |
| `Age` (years) | 37.56 (8.89) | 33.61 (9.69) | −3.95 | −0.425 | $1.38 \times 10^{-8}$ |
| `YearsAtCompany` | 7.37 (6.10) | 5.13 (5.95) | −2.24 | −0.372 | $2.29 \times 10^{-7}$ |
| `JobInvolvement` (1–4) | 2.77 (0.69) | 2.52 (0.77) | −0.25 | −0.343 | $4.68 \times 10^{-6}$ |
| `JobSatisfaction` (1–4) | 2.78 (1.09) | 2.47 (1.12) | −0.31 | −0.281 | $1.05 \times 10^{-4}$ |
| `EnvironmentSatisfaction` (1–4) | 2.77 (1.07) | 2.46 (1.17) | −0.31 | −0.274 | $2.09 \times 10^{-4}$ |
| `DistanceFromHome` | 8.92 (8.01) | 10.63 (8.45) | +1.72 | +0.209 | $4.14 \times 10^{-3}$ |
| `WorkLifeBalance` (1–4) | 2.78 (0.68) | 2.66 (0.82) | −0.12 | −0.163 | $0.0305$ |
| `RelationshipSatisfaction` (1–4) | 2.73 (1.07) | 2.60 (1.13) | −0.13 | −0.123 | $0.0897$ |
| **Satisfaction Stability (0–100)** | 45.62 (20.42) | 43.32 (19.63) | −2.30 | −0.115 | $0.1020$ |

**Synthesis:** Effect sizes ($|d|$) are largest for **Workload Stress ($d = +0.738$)** and **Burnout Risk ($d = +0.653$)**, followed by **Engagement Index ($d = -0.481$)**. Among individual engagement facets, `JobInvolvement`, `JobSatisfaction`, and `EnvironmentSatisfaction` show statistically significant gaps between leavers and stayers ($p < 0.001$), whereas `RelationshipSatisfaction` ($p = 0.090$) is comparatively weak.

---

## 8. Prioritised, Human-Centred Recommendations

Grounded in the diagnostic findings above, interventions are ranked by **immediate risk reduction** and **affected headcount**:

| Priority | Target Segment | Evidence Anchor | Human-Centred Intervention | Success Metric (90–180 Days) |
| :-----: | :------------ | :------------ | :------------------ | :---------- |
| **P1** | **High Burnout Pocket** ($n = 126$, especially `OverTime=Yes` & `WLB=1`, $n = 22$) | 33.3% attrition (45.5% in WLB=1); 60.1–67.1 Engagement ("engaged burnout") | Institute mandatory workload rebalancing, overtime caps/rotation, and protected recovery windows; train managers to spot overextended high-performers before exhaustion peaks. | Reduce High Burnout share from 8.6% to $<5\%$; lift WLB $\ge 3$ among affected staff. |
| **P2** | **Entry-Level & Early-Tenure Staff** (Level 1: $n=543$; 0–2 yrs: $n=342$; Sales Reps & Lab Techs) | 26.3%–39.8% attrition; 10.2% High Burnout in 0–2 yrs; 24.6% Low Engagement; median income $\$2.6\text{k–}\$2.9\text{k}$ | Redesign first-24-month onboarding with structured mentoring, realistic ramp-up quotas, and transparent Level 1 $\to$ Level 2 progression milestones; review entry-level pay bands. | Cut 0–2 yr attrition by 5–8 percentage points; stabilize Engagement $\ge 60$. |
| **P3** | **Frequent Travelers & Very Long Commuters** (Travel Frequently: $n=277$; Commute 21–29: $n=204$) | 24.9% attrition (frequent travel); 22.1% attrition & 31.9% Low Engagement (long commute) | Expand hybrid/remote flexibility for employees commuting $>20$ units; pair frequent travel with post-trip recovery days and virtual-first meeting defaults. | Reduce Low Engagement in 21–29 commute band from 31.9% to $<24\%$. |
| **P4** | **Mid-Career & Promotion-Stagnant Cohort** (Level 3: $n=218$; 6+ yrs no promotion: $n=215$; Research Directors: $n=80$) | Lowest Engagement (55.5–56.5); 25.6%–31.2% Low Engagement; attrition rebound to 16.3% | Introduce dual-track career ladders (IC principal/fellow tracks), lateral rotation opportunities, and formal 3-year career-growth reviews so advancement is not bottlenecked by management slots. | Lift Level 3 and 6+-yr-lag Engagement Index above 60.0. |
| **P5** | **Organization-Wide Preventive Monitoring** ($N = 1{,}470$) | 24.0% Low Engagement ($n=353$, 40.5% of departures); near-zero inter-dimension correlations | Deploy quarterly pulse surveys feeding the live Streamlit dashboard; trigger confidential manager check-ins whenever an employee's Engagement Index drops $<50$ or Burnout Tier enters High. | Quarterly dashboard adoption across 100% of people managers; proactive intervention before exit intent. |

---

## 9. Limitations & Future Work

1. **Cross-Sectional Design:** Single-point-in-time data precludes causal inference and prevents tracking individual engagement trajectories over time.
2. **Self-Reported Ordinal Scales:** 1–4 Likert items compress nuance and may be subject to response-style bias; future waves should incorporate 5- or 7-point validated instruments (e.g., UWES-9) and qualitative pulse text.
3. **Unmeasured Confounders:** External labor market demand, manager-specific leadership ratings, and actual weekly hours worked (beyond binary `OverTime`) are not captured in the current schema.

---

## 10. References

1. **Bakker, A. B., & Demerouti, E. (2007).** The Job Demands-Resources model: State of the art. *Journal of Managerial Psychology*, 22(3), 309–328. https://doi.org/10.1108/02683940710733115
2. **Harter, J. K., Schmidt, F. L., & Hayes, T. L. (2002).** Business-unit-level relationship between employee satisfaction, employee engagement, and business outcomes: A meta-analysis. *Journal of Applied Psychology*, 87(2), 268–279. https://doi.org/10.1037/0021-9010.87.2.268
3. **Kahn, W. A. (1990).** Psychological conditions of personal engagement and disengagement at work. *Academy of Management Journal*, 33(4), 692–724. https://doi.org/10.2307/256287
4. **Maslach, C., & Leiter, M. P. (2016).** Understanding the burnout experience: Recent research and its implications for psychiatry. *World Psychiatry*, 15(2), 103–111. https://doi.org/10.1002/wps.20311
5. **Schaufeli, W. B., Salanova, M., González-Romá, V., & Bakker, A. B. (2002).** The measurement of engagement and burnout: A two sample confirmatory factor analytic approach. *Journal of Happiness Studies*, 3(1), 71–92. https://doi.org/10.1023/A:1015630930326
