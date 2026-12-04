# F1 Race Intelligence

**From mathematical regression to pit-stop strategy optimisation.**

An independent machine learning research project using historical Formula 1 data from the **2024 Italian Grand Prix at Monza**. I developed the regression mathematics from first principles, implemented the algorithms in Python and then used the fitted model to compare complete race strategies.

![F1 Race Intelligence: project overview](assets/portfolio_preview.png)

## Run the interactive dashboard

Install Git and **Python 3.12**, then clone the repository and open its root.

~~~sh
git clone https://github.com/marthinusbotha5/f1_race_intelligence.git
cd f1_race_intelligence
~~~

**Windows (PowerShell)**

~~~powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
~~~

**macOS or Linux**

~~~sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m streamlit run app.py
~~~

Open <http://localhost:8501> or the local address Streamlit prints. Press Ctrl+C to stop the server. The commands call the virtual environment's Python directly, so PowerShell activation is optional.

The app loads the fitted coefficients and processed lap data bundled in `data/processed/`. Startup works offline after installation and requires no API key or training run.

### What the app does

- **Strategy Lab** — optimises one- and two-stop strategies for Monza 2024, changes the effective pit-stop loss, compares lap-time and cumulative-time predictions, and exports CSV results.
- **Lap Intelligence** — investigates HARD and MEDIUM tyre-age forecasts at a selected race lap.
- **Model Research** — shows the actual processed observations, model-comparison results, held-out evaluation and explicit limitations.

**Scope:** 53-lap Monza race; HARD and MEDIUM tyres; dry race; pit-stop time loss is a *user-controlled assumption*. This is a **research prototype**, not verified real-world race advice.

## Research highlights

| Result | Value |
|---|---:|
| Raw OpenF1 lap observations | 1,009 |
| Modelling observations | 927 |
| Drivers | 20 |
| Held-out training/test split (grouped by stint) | 744 / 183 |
| Advanced test RMSE | **0.9325 seconds** |
| Simple baseline test RMSE | 1.5318 seconds |
| Improvement in held-out RMSE | ~39.1% |
| Strategies searched at default settings | **4,768** |
| One-stop model optimum | **HARD 28 → MEDIUM 25** |
| Predicted time at 22-second pit loss | **4,521.03 seconds** |
| Best two-stop model time | 4,527.74 seconds |
| Pit-loss break-even | **~15.29 seconds** |

Scores from Chapter 4 were calculated **in-sample** and should not be confused with Chapter 5 held-out scores. The advanced seven-feature deployed model excludes driver dummy variables, even though the best Chapter 4 in-sample model includes them.

## How the project developed

1. **Data engineering:** acquired OpenF1 timing and stint records, matched laps to tyre stints and calculated tyre age. Filtered missing values, pit-related laps and exploratory slow-lap outliers.
2. **OLS from scratch:** derived the simple least-squares estimators, implemented them manually and checked the results against Scikit-learn.
3. **Advanced regression:** introduced race progression, tyre compound, driver dummies, quadratic tyre age and an interaction term.
4. **Validation:** separated tyre stints into training and test sets so adjacent observations from the same stint never appeared in both.
5. **Strategy engine:** constructed a race-time objective and exhaustively searched feasible one- and two-stop strategies.
6. **Productisation:** refactored the code into modules, tested it against reference notebook outputs and built this Streamlit app.

## Project files

~~~text
.
├── .gitignore
├── .streamlit/                   # Dashboard theme and server settings
├── app.py                        # Streamlit dashboard
├── launch_dashboard.bat          # Optional Windows launcher
├── README.md
├── requirements.txt
├── requirements-research.txt
├── assets/                       # Preview, figures and handwritten excerpts
├── data/
│   └── processed/
│       ├── advanced_model.npz    # Seven fitted OLS coefficients and feature names
│       └── monza_2024_regression.pk1
├── notebooks/                    # Five research notebooks
├── reports/                      # PDF, editable DOCX, model card and experiment log
├── scripts/                      # Validation and report/preview generation
├── src/                          # Prediction, simulation and strategy search
└── tests/                        # Numerical regression tests
~~~

**Legacy filenames.** The research notebooks saved pickle files as `.pk1` (digit **1**). The app and notebooks use `pandas.read_pickle` with those original filenames.

The first notebook can acquire the historical OpenF1 data and write raw files under `data/raw/`. It requires network access and API availability. Use the bundled processed dataset and coefficients to reproduce the published baseline.

## Verify the results

Run these commands from the project root. Use the virtual environment's Python in place of `python` if you did not activate the environment.

~~~sh
python scripts/validate_project.py
python -m pip install -r requirements-research.txt
python -m pytest tests -q
~~~

The tests check the saved feature order, lap predictions, the 53-lap race totals, pit-stop arithmetic, tyre-age resets, the search-space size and the historical grouped split.

### Rebuild the report

Run these commands after installing the research requirements. They use the bundled data, coefficients and handwritten excerpts.

~~~sh
python scripts/create_report_assets.py
python scripts/build_report.py
~~~

Convert the generated DOCX to PDF with Microsoft Word or LibreOffice if needed. To regenerate the handwritten crops from your own copy of the original source PDF, pass `--handwritten-notes PATH` to `create_report_assets.py`.

## Methodological limitations

**Read these before interpreting the optimisation results.**

- **Only Monza 2024:** the model was not evaluated on unseen Grands Prix, different circuits or different seasons.
- **Potential preprocessing leakage:** the original global IQR filtering threshold was calculated before the train/test split, so the held-out scores are preliminary.
- **Limited SOFT data:** only one SOFT modelling observation was available, so SOFT predictions are excluded.
- **Observational data:** tyre compound choices and pit-stop strategies were not random experiments; the coefficients do not establish causal effects.
- **Simplified race:** traffic, safety cars, weather, tyre availability, variable pit losses and opponents' responses are not modelled.
- **Strategy ties:** some stint orders have the same predicted total within floating-point precision because the model's race-lap effect is additive.
- **No calibrated race-time uncertainty:** per-lap RMSE is not an error bound for a full-race strategy difference.

The optimiser selects the **fastest plan under the fitted model and stated assumptions**—not a guaranteed optimal real Formula 1 strategy.

## Deployment

To deploy on **Streamlit Community Cloud**:

1. Push this project to a GitHub repository. The processed dataset and the `.npz` artifact must be committed; raw data is not needed to start the app.
2. In Streamlit Community Cloud, choose *New app* and select the repository.
3. Set the entry point to `app.py` and the Python version to **3.12**.
4. Deploy. The root `requirements.txt` installs the dashboard dependencies.

## Research report and handwritten excerpts

The PDF report covers the research question, mathematical derivations, validation and strategy analysis. The four handwritten excerpts used in the report are included in `assets/`.

- [Technical report (PDF)](reports/F1_Race_Intelligence_Research_Report.pdf)
- [Editable report (DOCX)](reports/F1_Race_Intelligence_Research_Report.docx)
- [Experiment log](reports/experiment_log.md)

Historical data courtesy of **OpenF1** ([openf1.org](https://openf1.org/)). Independent student/research project; not affiliated with Formula 1, the FIA or any Formula 1 team.
