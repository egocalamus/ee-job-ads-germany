# 🔌 What Do Companies Want from Electrical & Electronics Engineers?

**An analysis of 3,459 electrical engineering job ads in Germany (Bundesagentur für Arbeit, December 2026) with Python and pandas.**

Author: **Cüneyd Hamza Ağma**, M.Sc. student in Electrical Engineering at TUHH, Hamburg

![Skills by job area](figures/04_skills_by_area.png)

## Questions
1. **Job areas:** In which areas of electrical engineering are the most jobs?
2. **Places:** Where in Germany are the jobs? How does Hamburg compare?
3. **Employers:** Who is hiring? How many ads come from engineering service / staffing companies?
4. **Skills:** Which skills and tools are asked for most often, per job area?
5. **Salary:** What salaries are written in the ads?
6. **Language:** How often is German required, and is English enough?

## Key findings

| Question | Finding |
|---|---|
| Job areas | General electrical engineering (38%) and **Embedded & software (25%)** have the most ads. Only **2%** are working student / intern ads. |
| Places | Bavaria and Baden-Württemberg have about 40% of the ads, but by city **Berlin, Bremen and Hamburg** are the top 3. |
| Employers | **Every 4th ad** comes from one of 6 engineering service companies (FERCHAU alone: 544 ads); 45% of ads are temporary staffing. |
| Skills | Every area has its own toolbox: **Embedded:** C/C++ (≈50%), microcontrollers, CAN · **Hardware:** PCB design (52%), EMC (36%), Altium (34%) · **Automation:** PLC / TIA Portal (55%) · **Energy:** high / medium voltage (20%). |
| Salary | Median **65,000 €** in ads with a salary (embedded: 67,500 €). Service companies show a salary in 60% of their ads, others in only 17%. |
| Language | **40%** of the ads ask for very good German (C1); only 9% are written in English. |

| | |
|---|---|
| ![Where](figures/02_where.png) | ![Top skills](figures/03_top_skills.png) |
| ![Job areas](figures/01_job_areas.png) | ![Salary](figures/05_salary.png) |

## Data
- **Source:** the public job search of the [Bundesagentur für Arbeit](https://www.arbeitsagentur.de/jobsuche/), the biggest job database in Germany. The interface is documented by the [bundesAPI project](https://github.com/bundesAPI/jobsuche-api).
- Snapshot of **6 December 2026**: 9,279 ads found with 25 keywords → **3,459 engineering / student ads** after removing duplicates and non-engineering jobs, almost all with full text.
- The raw ads are **not included** in this repository (the ad texts belong to the employers). You can download a fresh snapshot with the two scripts below.

## How to run
1. `pip install -r requirements.txt`
2. `python collect_jobs.py` searches the job ads (creates `data/raw_search.jsonl`)
3. `python collect_details.py` downloads the full text of the engineering ads (creates `data/raw_details.jsonl`; takes about 20–30 minutes)
4. Open and run `EE_Job_Ads_Germany.ipynb`

A new download gives today's ads, so the numbers will be a bit different from mine.

## Repository structure
```
├── EE_Job_Ads_Germany.ipynb   # cleaning, skill search, 6 questions, conclusion
├── collect_jobs.py            # step 1: search the job ads
├── collect_details.py         # step 2: full text of the engineering ads
├── figures/                   # charts created by the notebook
├── presentation/              # presentation (PDF)
└── requirements.txt
```

## Methods & tools
Python · requests · pandas (JSON Lines, nested data with `.map()`, groupby, merge, regular expressions for skill search) · Matplotlib

## Challenges & learnings
- **The interface changed** (v4 → v6) during the project, so raw data is saved first and cleaned later.
- **Nested, German data:** locations are lists of dictionaries; salary fields contain errors (0 € to 780,000 €).
- **Text search is tricky:** the skill "CAN" (bus system) first matched the English word *"can"*. Lesson: always read examples of the matches.
- **German and English synonyms:** SPS = PLC, EMV = EMC, Leiterplatte = PCB, so each skill has one search pattern.

## Limitations
- One-day snapshot, not a trend over time.
- Not every company posts on the Bundesagentur portal (especially working student jobs).
- Only about a third of the ads show a salary, mostly from service companies.
