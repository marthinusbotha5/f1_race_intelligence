"""Build the editable research report from actual project data and original notes.

Prerequisite: python scripts/create_report_assets.py
Output: reports/F1_Race_Intelligence_Research_Report.docx
"""
from __future__ import annotations

import sys
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor
from PIL import Image

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"reports/F1_Race_Intelligence_Research_Report.docx"
ASSETS=ROOT/"assets"
NAVY="142238"; DARK="0B1422"; RED="D73950"; LIGHT="ECF0F5"
MUTED="566575"; PALE="F4F6F9"; WHITE="FFFFFF"; GOLD="E6AD45"

doc=Document()
sec=doc.sections[0]
sec.page_height=Inches(11.69);sec.page_width=Inches(8.27)
sec.top_margin=Inches(.84);sec.bottom_margin=Inches(.73)
sec.left_margin=Inches(.89);sec.right_margin=Inches(.83)
sec.header_distance=Inches(.39);sec.footer_distance=Inches(.38)

styles=doc.styles
styles["Normal"].font.name="Aptos"
styles["Normal"].font.size=Pt(9.6)
styles["Normal"].font.color.rgb=RGBColor.from_string(NAVY)
styles["Normal"].paragraph_format.space_after=Pt(7)
styles["Normal"].paragraph_format.line_spacing=1.19
for name,size,space in [("Title",35,15),("Heading 1",17,10),
                        ("Heading 2",12.3,7),("Heading 3",10.3,5)]:
    s=styles[name]
    s.font.name="Aptos Display"
    s.font.size=Pt(size)
    s.font.color.rgb=RGBColor.from_string(NAVY)
    s.font.bold=True
    s.paragraph_format.space_before=Pt(space)
    s.paragraph_format.space_after=Pt(5)
    s.paragraph_format.keep_with_next=True
styles["Subtitle"].font.name="Aptos"
styles["Subtitle"].font.size=Pt(12)
styles["Subtitle"].font.color.rgb=RGBColor.from_string(MUTED)

def shade(cell,fill):
    tcPr=cell._tc.get_or_add_tcPr()
    sh=OxmlElement("w:shd");sh.set(qn("w:fill"),fill);tcPr.append(sh)

def cell_border(cell,side="left",color=RED,size="18"):
    tcPr=cell._tc.get_or_add_tcPr()
    borders=tcPr.first_child_found_in("w:tcBorders")
    if borders is None:
        borders=OxmlElement("w:tcBorders");tcPr.append(borders)
    el=OxmlElement(f"w:{side}")
    el.set(qn("w:val"),"single");el.set(qn("w:sz"),size)
    el.set(qn("w:color"),color);borders.append(el)

def runtext(p,text,bold=False,color=None,size=None,italic=False):
    r=p.add_run(text);r.bold=bold;r.italic=italic
    if color:r.font.color.rgb=RGBColor.from_string(color)
    if size:r.font.size=Pt(size)
    return r

def para(text="",style=None):
    return doc.add_paragraph(text, style=style)

def text_boldlead(lead,text):
    p=doc.add_paragraph()
    runtext(p,lead,True,NAVY)
    runtext(p,text)
    return p

def kicker(text):
    p=doc.add_paragraph()
    p.paragraph_format.space_before=Pt(12)
    p.paragraph_format.space_after=Pt(3)
    runtext(p,text.upper(),True,RED,8.1)
    return p

def h1(code,text):
    kicker(f"{code} / F1 RACE INTELLIGENCE")
    return doc.add_heading(text,level=1)

def h2(text):
    return doc.add_heading(text,level=2)

def equation(text):
    t=doc.add_table(rows=1,cols=1)
    t.autofit=False;t.columns[0].width=Inches(6.44)
    cell=t.cell(0,0)
    shade(cell,PALE);cell_border(cell,"left",RED,"15")
    cell.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
    p=cell.paragraphs[0];p.alignment=WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before=Pt(6);p.paragraph_format.space_after=Pt(6)
    r=p.add_run(text);r.font.name="Cambria Math";r.font.size=Pt(11)
    r.font.color.rgb=RGBColor.from_string(NAVY)
    doc.add_paragraph().paragraph_format.space_after=Pt(1)

def table(headers,rows,widths=None):
    t=doc.add_table(rows=1,cols=len(headers))
    t.style="Table Grid"
    for i,h in enumerate(headers):
        c=t.rows[0].cells[i];shade(c,NAVY)
        p=c.paragraphs[0];p.paragraph_format.space_after=Pt(1)
        r=p.add_run(str(h));r.bold=True;r.font.size=Pt(8.4)
        r.font.color.rgb=RGBColor(255,255,255)
        c.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
    for k,row in enumerate(rows):
        cells=t.add_row().cells
        for i,value in enumerate(row):
            c=cells[i]
            if k%2==0:shade(c,PALE)
            p=c.paragraphs[0];p.paragraph_format.space_after=Pt(1)
            r=p.add_run(str(value));r.font.size=Pt(8.35)
            if i==0:r.bold=True
            r.font.color.rgb=RGBColor.from_string(NAVY if i==0 else MUTED)
            c.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
    doc.add_paragraph().paragraph_format.space_after=Pt(0)
    return t

def fig(filename,caption,max_h=3.15,max_w=6.55):
    src=ASSETS/filename
    im=Image.open(src);w,h=im.size
    width=min(max_w,max_h*w/h)
    p=doc.add_paragraph();p.alignment=WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after=Pt(1)
    p.paragraph_format.keep_with_next=True
    p.add_run().add_picture(str(src),width=Inches(width))
    c=doc.add_paragraph()
    c.alignment=WD_ALIGN_PARAGRAPH.CENTER
    c.paragraph_format.space_after=Pt(10)
    r=c.add_run(caption);r.italic=True;r.font.size=Pt(8)
    r.font.color.rgb=RGBColor.from_string(MUTED)

def bullet(text):
    p=doc.add_paragraph(style="List Bullet")
    p.add_run(text)
    return p

def callout(head,text):
    t=doc.add_table(rows=1,cols=1)
    cell=t.cell(0,0);shade(cell,"F9EDF0");cell_border(cell,"left",RED,"21")
    p=cell.paragraphs[0]
    p.paragraph_format.space_before=Pt(4);p.paragraph_format.space_after=Pt(5)
    runtext(p,head+"  ",True,RED,9)
    runtext(p,text,size=9)
    doc.add_paragraph().paragraph_format.space_after=Pt(0)

def pagebreak():
    doc.add_page_break()

# Header and footer
sec.different_first_page_header_footer=True
header=sec.header.paragraphs[0];header.alignment=WD_ALIGN_PARAGRAPH.RIGHT
runtext(header,"F1 RACE INTELLIGENCE   /   TECHNICAL REPORT",True,MUTED,7.3)
footer=sec.footer.paragraphs[0];footer.alignment=WD_ALIGN_PARAGRAPH.RIGHT
runtext(footer,"MONZA 2024  ·  INDEPENDENT RESEARCH  /  ",False,MUTED,7.2)
field=OxmlElement("w:fldSimple");field.set(qn("w:instr"),"PAGE")
footer._p.append(field)

# Cover — deliberate editorial pacing
doc.add_paragraph().paragraph_format.space_after=Pt(38)
kicker("INDEPENDENT MACHINE LEARNING RESEARCH   •   2024 ITALIAN GRAND PRIX")
p=doc.add_paragraph()
p.paragraph_format.space_before=Pt(11);p.paragraph_format.space_after=Pt(6)
runtext(p,"F1 RACE",True,NAVY,38)
p=doc.add_paragraph()
p.paragraph_format.space_after=Pt(16)
runtext(p,"INTELLIGENCE",True,RED,38)
p=doc.add_paragraph()
p.paragraph_format.space_after=Pt(32)
runtext(p,"From first-principles regression to modelled pit-stop strategy decisions",False,MUTED,15)
line=doc.add_table(rows=1,cols=1);shade(line.cell(0,0),RED)
line.cell(0,0).text=" "
line.cell(0,0).paragraphs[0].paragraph_format.space_after=Pt(0)
doc.add_paragraph().paragraph_format.space_after=Pt(20)
table(
    ["MODELLING DATA","HELD-OUT RMSE","STRATEGIES SEARCHED","PIT-LOSS BREAK-EVEN"],
    [["927 laps","0.9325 seconds","4,768","15.29 seconds"]]
)
doc.add_paragraph().paragraph_format.space_after=Pt(48)
p=doc.add_paragraph()
runtext(p,"RESEARCH PORTFOLIO / VERSION 1.0",True,NAVY,10)
p=para("Built from five Python notebooks, the saved OpenF1 race data, the trained regression coefficients and the original handwritten research notes.")
p.paragraph_format.space_after=Pt(12)
p=para("Scope: 53-lap Monza 2024 strategy modelling. The results are exploratory, not verified Formula 1 race-strategy recommendations.")
p.runs[0].font.size=Pt(9);p.runs[0].font.color.rgb=RGBColor.from_string(MUTED)
pagebreak()

h1("OVERVIEW","Executive summary")
para("The main objective of this project was to investigate whether I could predict Formula 1 lap times using regression, and then use those predictions to compare pit-stop strategies. I wanted to understand the mathematics behind the algorithms rather than simply fit an existing model and accept its output.")
para("I started with a simple linear regression of lap time on tyre age, derived the OLS estimators, and implemented them manually in NumPy. The initial result surprised me: the estimated slope was slightly negative, and tyre age explained only 0.22% of the variation in lap times. I therefore introduced race progression, tyre compounds, driver identity, nonlinear tyre-age effects and interactions to build a more informative model.")
para("An advanced seven-feature model was fitted on 744 laps and evaluated on 183 laps from held-out tyre stints. It achieved a test RMSE of 0.9325 seconds, compared with 1.5318 seconds for the tyre-age-only baseline. Those results are encouraging but remain preliminary: the data comes from one race, and the outlier-filter threshold was computed before the split.")
para("I then used the saved coefficients to simulate full 53-lap races and exhaustively compare 4,768 feasible one- and two-stop strategies. Under a fixed 22-second pit-stop loss, the model selected a one-stop HARD 28 / MEDIUM 25 strategy with a total of 4,521.03 seconds. The two-stop alternative was 6.71 seconds slower. Sensitivity analysis showed that the preferred number of stops changes at a pit loss of approximately 15.29 seconds.")
callout("WHAT THE RESULT MEANS","This is a reproducible, model-based strategy comparison. It is not proof that the same plan would have won the real race.")

h2("Research questions")
bullet("How does tyre age relate to lap time, and why might the simple relationship be misleading?")
bullet("Do race lap, compound, driver effects and nonlinear terms improve the model?")
bullet("How well does a trained model predict laps from tyre stints it has not seen?")
bullet("Which feasible pit strategy minimises predicted total time under explicit assumptions?")

h1("01","Data acquisition and preprocessing")
para("The analysis uses historical race timing and tyre-stint records from the 2024 Italian Grand Prix at Monza, collected using the OpenF1 API. The session was selected by circuit identity, not by taking the first Italian race returned by the API. The original notebook records Monza session key 9590.")
table(["SOURCE / STAGE","OBSERVATIONS","DETAIL"],
    [["Raw lap records","1,009","Lap-level OpenF1 data"],
     ["Raw tyre stints","50","20 drivers; tyres identified by stint"],
     ["Combined data","1,009","Driver number and stint lap interval"],
     ["Unmatched laps","1","Flagged rather than silently assigned"],
     ["Modelling subset","927","Valid lap time + tyre age; pit/outlier filters"],
     ["Compound mix","685 H / 241 M / 1 S","SOFT excluded from strategy optimisation"]])
para("Each recorded lap was matched to the corresponding stint using the driver number and the inclusive interval from lap_start to lap_end. Tyre age was derived as age at the start of the stint plus laps elapsed since stint start. The notebook used pit-out flags, a consecutive-lap pit-in heuristic and an exploratory upper-IQR filter to form the modelling dataset.")
equation("Tyre age at lap i = age at stint start + lap number − stint start lap")
fig("01_actual_laps.png","Figure 1. Recorded lap times used in the modelling subset.",2.7)
callout("DATA QUALITY","The initial global outlier threshold was calculated before the train/test split. Future work should learn cleaning thresholds only from training data and evaluate the full pipeline without leakage.")

h1("02","Ordinary least squares: understanding the maths")
para("The first model used tyre age as the only explanatory variable. OLS chooses the line that minimises the sum of squared residuals. The squaring matters because positive and negative residuals should not cancel each other out, while larger errors receive greater penalties.")
equation("ŷᵢ = β̂₀ + β̂₁ Aᵢ          RSS = Σᵢ (yᵢ − ŷᵢ)²")
equation("β̂₁ = Σᵢ (Aᵢ − Ā)(yᵢ − ȳ) / Σᵢ (Aᵢ − Ā)²       β̂₀ = ȳ − β̂₁ Ā")
para("I derived these equations by differentiating RSS with respect to the intercept and slope and setting both partial derivatives to zero. The manual NumPy implementation was checked against NumPy and Scikit-learn, and the coefficients matched up to numerical precision.")
table(["BASELINE RESULT","VALUE"],[
    ["Intercept","84.8851 s"],
    ["Tyre-age slope","−0.006732 s per lap of tyre age"],
    ["Training RMSE","1.2479 s"],
    ["Training R²","0.0022 (0.22%)"],
    ["Classical p-value for slope","0.1513"],
    ["95% classical slope interval","[−0.015933, 0.002468]"],
])
fig("note_01_surprising_slope.png",
    "From my handwritten notes, page 3: the unexpectedly negative slope and the initial interpretation.",1.32)
para("The negative coefficient was not convincing evidence that older tyres improve performance. Fuel consumption and other race factors change alongside tyre age. The classical slope test also relies on independent errors, which is questionable for consecutive laps from the same driver.")

h2("From scalar calculus to matrix regression")
para("For multiple regression I used the design matrix X, the response vector y and the coefficient vector β. The residual vector is y − Xβ. Expanding the squared length and taking the gradient gives the normal equations. This also provides a geometric interpretation: the OLS residual is orthogonal to the columns of the design matrix.")
equation("RSS(β) = (y − Xβ)ᵀ(y − Xβ)       ∇β RSS = −2Xᵀ(y − Xβ)")
equation("XᵀX β̂ = Xᵀy")
fig("note_02_matrix_derivation.png",
    "Original handwritten derivation, page 7: matrix RSS, the normal equations and residual orthogonality.",2.52)

h1("03","Advanced regression and model comparison")
para("The model was extended in stages. Race lap number was introduced as a proxy for changing race progression; compound dummies were added with HARD as the reference; and driver dummies captured persistent differences between drivers and their cars. A quadratic tyre-age term and a MEDIUM-by-age interaction allowed the predicted age relationship to vary.")
para("After introducing race lap number, the estimated tyre-age coefficient became positive. This was an important lesson: the simple slope was mixing tyre age with other variables. The model still remains observational and does not isolate a causal tyre-wear effect.")
table(["MODEL SPECIFICATION","TRAIN RMSE","R²","ADJ. R²"],
      [["Simple / age", "1.2479","0.0022","0.0011"],
       ["+ Race progression","0.8970","0.4845","0.4833"],
       ["+ Tyre compounds","0.8876","0.4952","0.4930"],
       ["+ Driver effects","0.5715","0.7907","0.7854"],
       ["+ Quadratic age","0.5698","0.7919","0.7864"],
       ["+ Age × MEDIUM","0.5682","0.7931","0.7874"]])
fig("02_model_ladder.png",
    "Figure 2. Chapter 4 model development: in-sample RMSE for each specification.",2.65)
para("The biggest improvements came from race progression and driver identity. Adding the quadratic and interaction terms produced smaller improvements in training fit. The full Chapter 4 interaction model and the Chapter 5 deployed model are not identical: the latter deliberately excludes driver dummies.")
para("The preliminary VIF analysis showed large values for tyre age (11.6461) and its square (11.0834), consistent with their mathematical relationship. These VIFs were calculated on four selected predictors, not the complete design matrix.")

h1("04","Out-of-sample prediction")
para("A random split of individual laps would mix neighbouring laps from the same tyre stint between training and testing. Instead, I grouped laps by driver and stint, then assigned whole groups to either split. The resulting dataset contained 744 training laps and 183 test laps, with zero overlapping stint groups.")
table(["MODEL","TRAIN RMSE","TEST RMSE","TRAIN R²","TEST R²"],
      [["Tyre age only","1.1678","1.5318","0.0033","−0.0050"],
       ["Advanced (7 features)","0.8845","0.9325","0.4282","0.6275"]])
fig("03_holdout_rmse.png",
    "Figure 3. Group-held-out evaluation, reproduced from the notebook results.",2.9)
para("The advanced model reduced test RMSE by approximately 39.1% relative to the simple baseline. The training-test RMSE gap was relatively small, although a single split is not enough to rule out overfitting. The reported test R² is measured against the mean of the test set, so it can exceed the training R² when their distributions differ.")
callout("INTERPRETATION","The 0.9325-second test RMSE describes unseen tyre stints from Monza, not unseen circuits or seasons. It is not a race-time confidence interval.")
h2("Saved prediction model")
equation("t̂ = β₀ + β₁A + β₂R + β₃M + β₄S + β₅A² + β₆(A·M)")
para("The app loads the original seven coefficients saved in advanced_model.npz; it does not retrain at launch. HARD and MEDIUM are supported. SOFT is omitted from strategy search because only one SOFT modelling observation was available.")
table(["FEATURE ORDER IN SAVED ARTIFACT","MEANING"],
    [["intercept","Constant baseline"],
     ["tyre_age","Age at start of current lap"],
     ["lap_number","Absolute race lap"],
     ["medium / soft","Compound dummy indicators"],
     ["tyre_age_sqaured","Squared age (spelling preserved in saved file)"],
     ["age_medium","Age × MEDIUM interaction"]])

h1("05","Mathematical race strategy optimisation")
para("The next question was whether I could use the regression model to compare tyre and pit-stop strategies. I represented a strategy by a sequence of compounds and stint lengths. Every feasible plan must complete all 53 laps, contain one or two pit stops, use both HARD and MEDIUM, and have at least five laps per stint.")
equation("S = {(C₁, L₁), …, (Cₖ, Lₖ)}         Σₖ Lₖ = 53")
equation("T(S) = Σₖ Σⱼ t̂ₖⱼ + (K−1)·P         S* = argmin T(S)")
para("Here P is the effective additional time lost per pit stop. It is not simply the car's stationary pit-box time. My base scenario uses P = 22 seconds as an illustrative assumption, not a verified Monza constant.")
fig("note_03_strategy_objective.png",
    "Original notes, page 12: the objective, strategy representation and time calculation.",2.5)
h2("Search results")
table(["SEARCH RESULT","STRATEGY","MODELLED TOTAL"],
    [["Candidate strategies","4,768 feasible plans","One or two stops"],
     ["Best one stop","HARD 28 → MEDIUM 25","4,521.03 s"],
     ["Best two stops","MEDIUM 15 → HARD 19 → HARD 19","4,527.74 s"],
     ["Difference","One stop faster","6.71 s"]])
fig("04_strategy_pace.png","Figure 4. Predicted lap-time evolution for representative leading strategies.",2.65)
para("The simulator predicted 4,499.03 seconds of racing laps for the leading one-stop strategy. Adding its one 22-second stop gives 4,521.03 seconds. Internal checks confirmed that race laps total 53 and tyre age resets when a fresh stint begins.")
callout("AN IMPORTANT TIE","Some compound orders are effectively tied under the model because tyre age restarts at zero each stint and the race-lap term affects all compounds equally. The displayed order is one representative optimum, not necessarily a unique solution.")

h1("06","Strategy sensitivity and model limitations")
para("A pit-stop strategy should not be judged at only one assumed pit loss. With one stop, total race time rises by P; with two stops, it rises by 2P. The leading strategy in each stop-count category therefore stays the same as P changes, but the preferred number of stops can switch.")
equation("One stop: T₁(P) = 4499.03 + P       Two stops: T₂(P) = 4483.74 + 2P")
equation("T₁(P) = T₂(P)   ⇒   P ≈ 15.29 seconds")
fig("05_pit_sensitivity.png",
    "Figure 5. Sensitivity to effective pit-stop loss: the two strategies exchange preference near 15.29 s.",2.9)
fig("note_04_pit_break_even.png",
    "From my handwritten notes, page 13: working through the break-even pit-stop calculation.",1.4)
h2("Limitations that matter")
bullet("The model was fitted to historical observations from a single Grand Prix. Different tracks, years and weather conditions may behave very differently.")
bullet("The preprocessing outlier threshold was defined before splitting, so the held-out evaluation is preliminary rather than fully leakage-free.")
bullet("There is only one SOFT tyre observation; the dashboard therefore restricts optimisation to HARD and MEDIUM.")
bullet("Tyre compounds and pit-stop choices were not randomly assigned. The regression coefficients are predictive associations, not guaranteed causal tyre effects.")
bullet("The simulation omits traffic, safety cars, tyre availability, variable stop losses and competition from other cars.")
bullet("A 0.93-second lap prediction error cannot be treated as a 0.93-second uncertainty interval for the difference between two full-race strategies.")

h1("07","Software architecture and reproducibility")
para("The finished application separates the original experiments from reusable Python modules. The saved coefficients are loaded once, predictions are generated using the exact training feature order, and the optimiser enumerates feasible strategies without modifying the source data.")
table(["COMPONENT","PURPOSE"],
      [["src/model.py","Loads coefficients; validates feature order; predicts lap times"],
       ["src/simulation.py","Validates stints; tracks tyre age, laps, pit loss and totals"],
       ["src/optimisation.py","Enumerates plans, finds minima and computes sensitivity"],
       ["app.py","Streamlit strategy lab, lap explorer and research dashboard"],
       ["tests/","Regression tests against notebook baseline results"],
       ["notebooks/","Original five research and experimentation notebooks"],
       ["assets/","Original handwritten excerpts and generated figures"]])
h2("Reproducing the dashboard")
equation("python -m pip install -r requirements.txt      →      streamlit run app.py")
para("The 53-lap race is deliberately fixed because the fitted model was developed using Monza 2024. The app exposes pit-loss and stint-length assumptions without pretending to support other circuits. Model data and the saved coefficient file are included in the project package.")
h2("Development decisions")
bullet("Keep the raw data and notebooks intact as a clear audit trail.")
bullet("Use a deterministic exhaustive search rather than a black-box optimiser: 4,768 strategies are computationally manageable.")
bullet("Check the reference result of 4,521.03 seconds and the one- versus two-stop comparison automatically.")
bullet("Distinguish in-sample results from held-out prediction results throughout the dashboard.")

h1("CONCLUSION","Conclusions and next steps")
para("The project started with a simple question about tyre age and lap time. The first model was not particularly useful by itself. That was the reason to investigate the omitted variables, derive the mathematics more carefully, and build a stronger predictive model.")
para("The final prototype connects statistical learning with optimisation: it estimates lap times, creates complete 53-lap simulations, compares feasible pit strategies and shows how sensitive the answer is to assumptions. The most useful lesson is that a mathematically optimal result is only as reliable as the model and assumptions behind it.")
h2("Recommended next research")
bullet("Repeat the full data and model pipeline for several circuits and seasons, then evaluate on entirely unseen races.")
bullet("Refit preprocessing rules inside training folds; use race-level validation and uncertainty-aware model selection.")
bullet("Add observed pit-stop durations, tyre set history, traffic, weather and safety-car windows.")
bullet("Compare modelled race time with historical complete-race performance before claiming real-world strategy effectiveness.")
bullet("Introduce tyre inventory constraints and uncertainty ranges before making strategy recommendations.")
h2("Sources and provenance")
para("Primary source: the uploaded Project 1 archive, including five executed notebooks, the processed Monza dataset, the saved regression model and 13 pages of original handwritten research notes.")
para("Historical race-data provider: OpenF1 API (https://openf1.org/). Mathematical study references used during the learning process include Introduction to Statistical Learning with Python and Mathematics for Machine Learning. Model outputs are explicitly identified as in-sample, grouped-held-out, or simulated.")
para("Original handwritten excerpts reproduced from the original 13-page handwritten research report: page 3 (initial OLS interpretation), page 7 (matrix derivation), page 12 (strategy formulation), and page 13 (pit-loss break-even).")

OUT.parent.mkdir(parents=True,exist_ok=True)
doc.save(OUT)
print("Created:",OUT, "bytes:",OUT.stat().st_size)
