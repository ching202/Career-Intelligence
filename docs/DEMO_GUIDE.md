# Instructor demonstration guide

Use this as a practice outline, adapting it to what you understand and personally verified. Do not claim the synthetic results describe current hiring.

## Repeatable five-minute walkthrough

Start the app using [the setup guide](GITHUB_SETUP.md). The fixture below is included in the source ZIP, so no external job dataset is required.

| Step | Action | Expected observation / explanation |
| --- | --- | --- |
| 1 | Open Sample data. | 300 fictional records; $122,500 median annual midpoint; 87.3% usable USD salary coverage. State that this is demonstration data. |
| 2 | Select Upload CSV and choose `tests/fixtures/analytics_cases.csv`. | 7 jobs; $100,000 median; 71.4% salary coverage. Five of seven jobs have usable USD pay. |
| 3 | Select Seattle, WA and Remote. | 2 jobs; $90,000 median; 50.0% salary coverage; 100.0% remote share. The denominator is the two filtered jobs. |
| 4 | Open Explore data. | ANNUAL has $90,000 usable pay; MISSING has no usable salary. Missing pay is not zero and the job still counts. |
| 5 | Download current view (ZIP). | Four files: filtered jobs, language demand, location summary, and JSON settings/metrics. JSON records the active Seattle/Remote filters; it is not an automatic restore feature. |
| 6 | Click Reset filters, then switch to Sample data. | 7 fixture jobs return, followed by all 300 sample jobs. |
| 7 | Open the Week 10/11 reports and PRs. | Show the reproduced CSV bug, test results, release source hashes, and limits of automated versus browser checks. Describe assistance and personal contributions accurately. |

If results differ, check which input file is selected and reset all filters before retrying. A downloaded view contains only its filtered records, not the complete original input dataset.

## Discussion outline

1. **Purpose and scope.** Explain the three questions: comparable pay, language mentions, and locations in a job CSV. State that the included data is fictional.
2. **Data pipeline.** Open the CSV and explain one row. Show the input contract, duplicate handling, and why a missing salary does not delete a job.
3. **Interactive analysis.** Launch the app, select Remote and Python, and explain the changing denominators. Compare language any/all behavior.
4. **One calculation.** Explain $40–$60/hour → $50 midpoint → $104,000 annualized, under the 2,080-hour assumption. Explain why the median of these midpoints is not actual earnings.
5. **Transparency.** Open the records and quality report. Show a missing salary and a non-USD example. Download an export with provenance.
6. **Reliability.** Run tests or show an actual recorded test run. Explain one boundary-value test and one UI interaction test. State which manual checks you personally completed.
7. **Architecture and contribution.** Point to data, analytics, chart, and UI modules. Describe your actual changes and learning, distinguish assistance, and show real Git history.

Practice questions:

- Why use the median? How could reporting coverage change its interpretation?
- Why can language percentages sum above 100%?
- Why does JavaScript not count as Java?
- How would you adapt a licensed public dataset to this schema?
- What does an automated AppTest prove, and what still needs a real browser check?
- What limitation would you address next, and how would you test the change?

Personal rehearsal date: ________  Actual rehearsal time: ________

Questions I could explain confidently: ________

Questions needing more study: ________
