# Employee engagement and burnout signals | Palo Alto Networks case study

This data science internship project uses an interactive Streamlit dashboard to explore employee engagement, job satisfaction, and workload. It helps reviewers identify groups where workload or career support is worth investigating. It does not diagnose burnout or predict who will leave.

## Run locally

From the repository root, with Python 3.11 recommended, make sure the supplied CSV is available at `data/Palo Alto Networks.csv`. If it is not bundled with the repository, place your authorized copy there before launching the app. Then run:

```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Open the local URL printed in the terminal. Use the department, job role, overtime, engagement threshold, and tenure controls to explore the data. The dashboard covers engagement, workload and burnout signals, career stages, and actions managers can take.

## Repository layout

| Path | What it contains |
| --- | --- |
| `app.py` | Streamlit entry point and dashboard layout |
| `src/` | Data validation and preparation, metric calculations, charts, and theme |
| `docs/` | [Executive summary](docs/executive_summary.md) and [research paper](docs/research_paper.md) |
| `docs/research_paper.pdf` | Typeset PDF of the paper (`python scripts/build_paper_pdf.py` rebuilds it) |
| `data/` | Local input directory for the supplied CSV |
| `requirements.txt` | Python dependencies |
| `.streamlit/config.toml` | Streamlit theme settings |

## How the measures work

- **Engagement index (0–100):** Average job involvement, job satisfaction, work environment satisfaction, and workplace relationship satisfaction with equal weights. The original ratings run from 1 to 4; the scale endpoints map to 0 and 100. Low, medium, and high engagement bands are project-defined groupings, not external benchmarks.
- **Burnout indicators:** The project checks for overtime and a work-life balance rating of 1 or 2 out of 4. Both signals mean high, one means medium, and neither means low. These are screening flags for group-level review, not clinical assessments. A low tier does not rule out stress.
- **Other comparisons:** The analysis examines workload (overtime, travel, and commute), career stage (job level, tenure, time in role, and time since promotion), and differences between employees recorded as leaving and those not recorded as leaving.

## Headline findings

These are unfiltered results from the supplied CSV: **1,470 records**, 31 columns, and no blank fields.

| Measure | Result |
| --- | ---: |
| Recorded attrition | 237 of 1,470 (16.1%) |
| Employees recorded as working overtime | 416 of 1,470 (28.3%) |
| Overtime plus low work-life balance | 126 of 1,470 (8.6%); 126 of 416 overtime employees (30.3%) |
| Recorded attrition by overtime status | 127 of 416 with overtime (30.5%) vs. 110 of 1,054 without (10.4%) |
| Average engagement index | 57.4 out of 100 |

The source and observation period have not been independently verified. Treat these as results for the supplied case-study file, not official Palo Alto Networks statistics or annual rates. The comparisons do not establish what caused people to leave. Use group-level results to guide conversations and test improvements; do not use the scores for individual employment decisions. Do not publish the raw dataset without confirming the right to share it.
