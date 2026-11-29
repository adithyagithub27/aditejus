# Practical A5 (worked example)
Prompt: "Make a simple loan repayment calculator app. Inputs: loan amount in dollars, interest rate per year, term in months. Show the monthly payment, total interest and total paid, formatted like $25,000.00. Formula: payment = P*r*(1+r)^n / ((1+r)^n - 1) with r = annual rate / 12 / 100."
Known answers (computed with that formula):
| Loan | Rate | Months | Payment | Total interest |
|---|---|---|---|---|
| $25,000 | 9% | 36 | $794.99 | $3,619.76 |
| $8,000 | 12% | 12 | $710.79 | $529.48 |
| $200,000 | 6.5% | 360 | $1,264.14 | $255,088.98 |
Pass = the artifact matches to the cent. In the course recording (2026-11-15, Sonnet 5.5) the artifact showed $794.99 and $3,619.76 for the first case: pass. A common failure: using the annual rate as the monthly rate (payment far too high); the 36-month test catches it at once.
Round 2 check: inputs stack on a 375 px phone screen. Round 3: $ symbol and thousands commas. Shared: no (private by default).
