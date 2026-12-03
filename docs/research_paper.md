# Employee Engagement, Satisfaction, and Burnout Diagnostic Analysis at Palo Alto Networks

**Author:** Chhaya  
**Dataset:** `Palo Alto Networks.csv` (1,470 employee records, 31 fields)  
**Deliverables:** Exploratory Analysis, KPI Methodology, Interactive Streamlit Dashboard, and Action Plan  

---

## 1. Project Purpose

In high-pressure cybersecurity teams, exhaustion and disengagement usually build up long before an employee resigns. Exit interviews only show what went wrong after someone has already left.

The goal of this project is to move from reactive attrition tracking to early-warning diagnostics. By combining survey satisfaction scores with workload signals like overtime, business travel, and work-life balance, HR teams can spot at-risk departments and career stages early and step in before attrition happens.

---

## 2. Dataset and Validation

The project uses the 1,470-record, 31-column workforce extract (`data/Palo Alto Networks.csv`). Overall historical attrition in the extract is 16.12% (237 employees left, 1,233 stayed).

Before any chart or KPI is calculated, `src/data_prep.py` runs automated validation checks on every load:

1. **Row and field checks:** Confirms all 1,470 rows and zero blank cells across all 31 columns.
2. **Scale validation:** Confirms that the five survey ratings (`JobInvolvement`, `JobSatisfaction`, `EnvironmentSatisfaction`, `RelationshipSatisfaction`, and `WorkLifeBalance`) strictly fall on the 1 to 4 ordinal scale.
3. **Duplicate and target checks:** Confirms zero exact duplicate rows and verifies binary `Attrition` encoding (`0` = Stayed, `1` = Left).
4. **Missing-value safeguard:** Although this extract has no missing values, the feature pipeline median-imputes any absent rating across the four satisfaction items and `WorkLifeBalance` before computing scores so partial survey exports do not break the dashboard.

---

## 3. Methodology and KPI Design

All derived features are computed once in `src/data_prep.py` and aggregated in `src/metrics.py`, ensuring that the dashboard, verification script, and this report quote the exact same figures.

### 3.1 Engagement Index (0–100)

The Engagement Index combines four equal-weighted 1–4 ratings: `JobInvolvement`, `JobSatisfaction`, `EnvironmentSatisfaction`, and `RelationshipSatisfaction`. Each row's mean rating (`m`) is rescaled onto a 0 to 100 scale:

$$\text{Engagement Index} = \operatorname{round}\!\left(\frac{m - 1}{3} \times 100,\; 6\right)$$

Employees are grouped into three bands: **Low** (`< 50`), **Medium** (`50 to < 75`), and **High** (`>= 75`).

### 3.2 Burnout Risk Score and Tiers

Burnout risk pairs workload demand (`OverTime`) with recovery deficit (`WorkLifeBalance`):

$$\text{Burnout Risk Score} = 50 \times \mathbb{I}(\text{OverTime}=\text{Yes}) + 50 \times \frac{4 - \text{WorkLifeBalance}}{3}$$

Each employee is also assigned a screening tier:
- **High:** Working overtime (`Yes`) **and** poor work-life balance (`WorkLifeBalance <= 2`)
- **Medium:** Exactly one of the two signals
- **Low:** No overtime (`No`) **and** healthy balance (`WorkLifeBalance >= 3`)

### 3.3 Supporting KPIs

- **Work-Life Balance Index (0–100):** `WorkLifeBalance` (1–4) rescaled onto 0 to 100.
- **Satisfaction Stability Score (0–100):** Measures how consistent an employee's four normalized satisfaction ratings are (`100 - (population SD / 50) * 100`). Lower scores flag uneven experiences where one high score hides another low one.
- **Workload Stress Indicator (0–100):** Blends overtime (`50` points) with travel frequency (`Non-Travel = 0`, `Travel_Rarely = 25`, `Travel_Frequently = 50`).

### 3.4 Headline Metrics (Full Dataset, n = 1,470)

| KPI / Measure | Organization Value |
| :--- | ---: |
| Engagement Index | **57.44 / 100** |
| Burnout Risk Score | **34.80 / 100** |
| Work-Life Balance Index | **58.71 / 100** |
| Satisfaction Stability Score | **45.25 / 100** |
| Workload Stress Indicator | **41.31 / 100** |
| Low Engagement Share (`< 50`) | **24.0%** (353 employees) |
| High Burnout Share (`OverTime + WLB <= 2`) | **8.6%** (126 employees) |

---

## 4. Key Analytical Findings

### 4.1 Engagement Health and Contextual Attrition

Across the organization, engagement sits in the Medium band (57.44). Half the workforce falls in Medium (54.1%, 795 people), 24.0% sit in Low (353), and 21.9% reach High (322). All four satisfaction items average between 2.71 and 2.73 out of 4, yet individual consistency is modest (Stability 45.25), showing that overall averages mask localized dissatisfaction.

Comparing outcomes descriptively (without claiming cause), employees who **Stayed** (n = 1,233) averaged **58.8 Engagement** and **32.0 Burnout**, whereas employees who **Left** (n = 237) averaged **50.4 Engagement** and **49.2 Burnout**. Attrition drops steadily across engagement bands from **27.2%** in Low to **13.6%** in Medium and **10.2%** in High.

### 4.2 Burnout Pockets and Workload Stress

| Burnout Tier | Employees | Share | Mean Engagement | Attrition Rate |
| :--- | ---: | ---: | ---: | ---: |
| Low | 756 | 51.4% | 56.7 | **9.1%** |
| Medium | 588 | 40.0% | 57.9 | **21.4%** |
| High | 126 | 8.6% | 60.1 | **33.3%** |

A clear pattern appears when looking at **OverTime**, **BusinessTravel**, and **DistanceFromHome**:

- **Overtime paradox:** Employees working overtime (28.3%, 416 people) actually report slightly higher engagement than non-overtime peers (**59.5 vs 56.6**), yet their burnout score jumps from **20.4 to 71.2** and their attrition nearly triples (**30.5% vs 10.4%**). In the most strained cell (`OverTime = Yes` and `WLB = 1`, 22 employees), attrition hits **45.5%** despite high engagement. Engagement tracking alone misses overworked contributors.
- **Travel frequency:** Attrition climbs from **8.0%** (`Non-Travel`) to **15.0%** (`Travel_Rarely`) and **24.9%** (`Travel_Frequently`), even as engagement stays steady around 57–58.
- **Commute distance:** Beyond 10 km, burnout rises (`33.8` at `1-5 km` vs `37.0` at `11-20 km` and `36.0` at `21+ km`), and attrition climbs past **20%**.

### 4.3 Department, Role, and Career Stage Patterns

- **Departments:** Research & Development (n = 961) and Human Resources (n = 63) both average **57.7 Engagement**, slightly ahead of Sales (n = 446, **56.9**). Sales carries higher attrition (**20.6%** vs **13.8%** in R&D).
- **Job roles:** **Managers** show the highest engagement (**58.8**), followed closely by Manufacturing Directors (**58.4**) and Research Scientists (**58.4**). However, **Research Scientists** carry the largest High-burnout concentration (32 employees, **11.0%**), followed by **Sales Executives** (29 employees). **Research Directors** post the lowest engagement (**55.5**) despite very low attrition (2.5%), while **Sales Representatives** (39.8%) and **Laboratory Technicians** (23.9%) show the sharpest attrition.
- **Career stages and stagnation:** Early-role employees (`0-1 yrs` in role) experience **27.9% attrition**, settling down to **7.6%** by `8+ yrs`. For promotion timing, engagement improves up to `3-5 yrs` (**59.4**), then drops for employees waiting **6+ years without a promotion** (**56.5 Engagement**, n = 215), where attrition rebounds from **10.1% to 16.3%**.

---

## 5. How the Project Was Built

The application was structured into clean Python modules so calculations stay separate from charts and UI code:

```text
palo-alto-engagement-burnout/
├── app.py                   # Four-tab Streamlit dashboard and live filters
├── data/                    # Source workforce extract (Palo Alto Networks.csv)
├── src/
│   ├── data_prep.py         # CSV loading, validation, missing-value imputation, KPI features
│   ├── metrics.py           # KPI aggregations, segment tables, and priority watchlist scoring
│   ├── charts.py            # Interactive Plotly and Altair visual builders
│   └── theme.py             # Dark layout styling, KPI cards, and chart templates
├── scripts/
│   ├── verify_numbers.py    # Validates dataset and checks 55 canonical figures
│   └── build_paper_pdf.py   # Generates docs/research_paper.pdf from this report
├── tests/
│   └── test_app.py          # Automated unit, chart, and Streamlit UI tests
└── docs/                    # Project report and government executive summary
```

### Dashboard Modules Implemented in `app.py`

1. **Sidebar Controls:** Interactive filtering by `Department`, `Job role`, `Overtime` status, `Minimum engagement score` slider, `Years at company` range slider, and a `Reset filters` action.
2. **Tab 1 — Engagement Health Overview:** Engagement gauge, 4-dimension radar chart comparing the filtered group against the company baseline, distribution histogram, attrition donut, Stayed vs Left comparison, department bars, and satisfaction item detail table.
3. **Tab 2 — Burnout Risk Dashboard:** Top summary alert cards, risk tier donut, burnout distribution, Overtime x Work-Life Balance heatmap, top High-risk role segments, BusinessTravel stress chart, Overtime vs non-overtime table, role tier mix, and a department-role risk bubble matrix.
4. **Tab 3 — Role & Career Stage:** Job role lollipop comparison, animated Job Level (1–5) department chart, Altair company tenure area-line chart, role tenure trend lines, promotion stagnation chart, commute distance bars, and role stage scoreboard.
5. **Tab 4 — Manager Action Panel:** Alert counts for Low engagement (353), High burnout (126), and Dual-signal cases (23), a role exposure ranking table (`0–100%` unique share in Low engagement or High burnout), a prioritized Top-12 watchlist with CSV download, and a 90-day response guide.

### Verification and Testing

Every calculation in the repository is verified by two automated checks:
- `scripts/verify_numbers.py` validates dataset integrity and asserts **55 expected figures** against `reports/canonical_numbers.json`.
- `tests/test_app.py` tests validation rules, missing-value imputation, metric functions, empty-filter guards across all charts, and live `AppTest` runs of the Streamlit interface.

---

## 6. Practical Priorities and Limitations

### Recommended Next Steps

1. **Immediate (High Burnout & Dual-Signal Cases):** Focus workload reviews and overtime balancing on the 126 High-burnout staff, especially Research Scientists, Sales Executives, Lab Technicians, and the 23 dual-signal employees showing both low engagement and high burnout.
2. **Early-Career Support:** Strengthen onboarding, realistic workload ramp-up, and compensation review for entry-level roles (`0-1 yrs` in role, Sales Representatives, and Lab Technicians).
3. **Travel and Commute Flexibility:** Offer recovery days after heavy business travel and hybrid/flexible options for staff commuting beyond 10–20 km.
4. **Career Progression Check-ins:** Add structured growth and role-scope discussions for employees reaching `6+ years` without promotion and for disengaged senior technical staff.

### Limitations

Because this dataset is a single-point-in-time snapshot without longitudinal timestamps or weekly hours worked, all attrition comparisons describe historical associations rather than proving cause and effect. Scores should guide supportive team-level interventions rather than individual performance evaluations.
