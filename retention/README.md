# PlatefulNZ | RFM segmentation and cohort retention

**Sreenath Suman | Independent study | Synthetic data**

Python, SQLite, scikit-learn, pandas, Power BI and DAX. All amounts are NZD. No employer records or actual business outcomes.

## Which customers return after their first box?

**54.7% at month 3.** Compare mature cohorts first. Use recency, frequency and spend to choose a retention test, not to claim a campaign worked.

Group 1 accounts for 60.1% of revenue. Compare customer tenure before interpreting higher spend as stronger loyalty.

| Group | Buyers | Gap (mo) | Orders | Tenure (mo) | Next step |
|---|---|---|---|---|---|
| Group 1 | 769 | 0.3 | 15.4 | 7.4 | Reward loyalty |
| Group 2 | 604 | 5.0 | 7.7 | 8.9 | Test win back |
| Group 3 | 583 | 0.2 | 3.8 | 2.4 | Support onboarding |
| Group 4 | 444 | 6.0 | 2.2 | 7.4 | Test win back |

Gap is months since last purchase. Orders and tenure are per buyer. Suggested actions are hypotheses, not measured campaign effects.

## Power BI dashboard

[![Power BI: the share of buyers returning each month, active buyers and eligible cohorts in the independent PlatefulNZ simulation](screenshots/PlatefulNZ_Retention.png)](screenshots/PlatefulNZ_Retention.png?raw=true)

## Explore

![PlatefulNZ | RFM segmentation and cohort retention dashboard](Preview.png)

Open **Dashboard.html** locally in a browser. No login, connection or Python installation is needed to use it. Compare the four customer groups, then open month 3. Use the heatmap to see why later cohorts must be excluded from that rate.

## How the analysis works

1. New synthetic purchase panel for January to December. It neither uses nor reproduces the private academic records. The original churn model predicts an outcome. This extension describes repeat purchases.
2. SQL groups customers by first paid month. For each age divide distinct returning buyers by original buyers. Missing future cells stay unobserved. The combined rate is weighted by eligible starting counts.
3. At December close transform each RFM feature with log(1+x), standardise, then run K-Means with 15 initialisations. The best sampled silhouette among 3 to 6 groups favoured 4. Group numbers rank mean spend, not risk.
4. Do not use December segments to predict earlier retention. Spending and frequency both depend on tenure. Compare similar tenure groups and randomise a targeted intervention before making claims.

## Reproduce and check

Use Python 3.12 in a fresh environment in this directory. The seeded generator in [build.py](build.py) creates inputs in memory. [analysis.sql](analysis.sql) runs in SQLite. Assertions stop the build on failed checks.

~~~sh
python -m pip install -r requirements.txt
python build.py
~~~

Result tables: [cluster_selection](results/cluster_selection.csv), [segments](results/segments.csv), [summary](results/summary.csv). Summary grain: one row per cohort and month. Rates in CSV files are proportions, not percentages. The HTML, Power BI source and this overview are generated. Edit the sources before rebuilding.

## Power BI

[Open the standalone Power BI report](PowerBI/PlatefulNZ_Retention.pbix). The PBIX contains the refreshed synthetic snapshot and the revised Desktop layout. Rebuilding the source does not update this snapshot.

Open PowerBI/Study.pbip with its Report and SemanticModel folders intact. Refresh the embedded summary and compare the table with [the SQL and Python output](results/summary.csv). [Measures.dax](PowerBI/Measures.dax) is a grouped query. Where alternative scenarios, stages or cohort ages repeat the same population, measures suppress misleading totals. For a live CSV connection set the text parameter SourcePath to the absolute path of summary.csv and use [the optional query](PowerBI/Refresh-from-CSV.pq).

The Power BI report shows the core summary, not every diagnostic in the HTML.
