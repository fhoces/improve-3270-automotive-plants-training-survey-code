# Improvement report: Automation, Skill Requirements, and Labour-Use Strategies

| | |
|---|---|
| Study | Automation, Skill Requirements, and Labour-Use Strategies. High-wage and Low-wage Approaches to High-tech Manufacturing in the Automotive Industry |
| Authors | Martin Krzywdzinski, 2017 |
| Version used | Accepted manuscript of the article in New Technology, Work and Employment 32(3), 247-267, from EconStor, https://hdl.handle.net/10419/199008 |
| Census score before | 2 of 6: method described in detail (the author's own survey of employee representatives in car supplier plants, with the questions, the answer options, the choice of plants and the tests printed); no code or data published |
| Census score after | 3 of 6: code for the steps from the survey answers to Figures 1 and 2, written from the paper; mark "our code, never run on the authors' data" |
| Date | 29 December 2026 |
| Done by | Claude Opus 5.5, under the census project's improvement protocol |
| Cost | 5.05 dollars at API list prices: 2.62 for the searches, the code and its checks and 2.43 for the second check and this repository |

## 1. Summary
The paper's main result rests on a survey of employee representatives that the paper cites as an unpublished dataset, and no code was published.
This repository adds Python code, written from the paper, for the steps from a plant-level survey file to Figures 1 and 2: the choice of highly automated plants, the share of plants in each answer band by region, the median band and the Mann-Whitney test.
It has run only on made-up files and on answers rebuilt from the printed figures, so the new score means that the method can now be run as written, not that the result was reproduced from the survey.

## 2. What the authors published
The article, with the survey questions, the answer bands (Table 2), the rule for choosing plants (pp. 253-254) and the shares of plants in each band (Figures 1 and 2). No data and no code.
Searched on 29 December 2026: GitHub repositories by the author's name and by title words (none); DataCite, by the census project's search tool and by author name (50 records of the author, none a dataset of this survey); Zenodo by creator and by free text (none); the GESIS data search (refused the script, 403).
The census had searched on 25 December 2026: the author's institute pages, the institute's dataset page, the project pages, the 2019 project report on the same survey, ORCID, Zenodo, Hugging Face and three web searches, all without a dataset. The publisher's page refused the script.

## 3. What was improved
`code/` holds the steps. `survey_fig.py` reads a plant-level file (Stata or CSV), keeps plants whose automation answer is "strongly" or "predominantly" automated, maps the country code to Germany or Central Eastern Europe (CEE), drops blanks of the outcome at hand only, and computes for each region the share of plants in each band, the median band and a two-sided Mann-Whitney test between the regions. `run_all.py` runs it for the outcome of Figure 1 (jobs that need at most one week of training) and of Figure 2 (jobs that need a multi-year vocational education).
`code/settings.json` holds every open choice as a named switch with its place in the paper.
`test/` holds the checks, a generator of made-up files shaped like the file the paper describes (Table 2 variable names, one row per plant, blanks in every variable, shuffled rows), and a script that plants errors in a copy of the code.

## 4. How it was checked
All checks were run by the builder on 29 December 2026 and again by a second agent, who first wrote its own version of the steps from the paper and the frozen note and ran it on the same made-up files: counts, shares, medians and test results agree with ours on four made-up files (three CSV, one Stata).
- The rule for each check was written down before any code ran, with the clock. One rule was amended after the first run and before any test statistic was computed (see below); the amendment is dated in the frozen note.
- Answers rebuilt from the printed figures. The shares printed in Figures 1 and 2 fit whole numbers of plants: 73 German and 25 CEE plants for Figure 1, 74 and 23 for Figure 2. Each pair sums to the number of answers that Table 2 gives for the variable (98 and 97). One printed share (20.6 in the German bar of Figure 1) is 0.05 above the exact share of 15 of 73 plants (20.55, which plain rounding shows as 20.5); rounding that bar so that it sums to 100 gives the printed digits. No single rounding rule fits both figures, as the CEE bar of Figure 2 sums to 99.9. The first rule (plain rounding of every share) found no number of plants below 400 and stopped the run before any test was computed; the rule was then amended, with the clock, to accept a gap of up to 0.06. The amendment touches only this check on printed numbers, not the code or the score.
- On these rebuilt answers our code gives the printed median bands (0-19 per cent in Germany and 40-59 per cent in CEE for Figure 1; 40-59 and 0-19 for Figure 2) and the printed test results: p = 0.001586 against the printed 0.0016 (Figure 1) and p = 0.011755 against 0.0118 (Figure 2). This tests our code only. It is a last step on numbers the paper prints, so it does not raise the score.
- A small hand-made file, with every answer worked out by hand, including mixed-production plants, a blank automation answer, blanks in the outcomes and all four CEE countries: counts, shares, medians and the test agree (the test against SciPy).
- Three made-up full files: our code agrees with a second version written with plain loops and SciPy's test. The same file saved as Stata and as CSV gives the same figures.
- Eleven planted errors were each caught by the checks: the automation cut too wide (mixed production kept) or too narrow (strongly automated only), Hungary put in Germany, Hungary dropped, the median of the bands computed as a rounded mean, blanks coded as zero or as the lowest band, the test without its correction for ties, and shares computed over all plants with blanks included; and two added by the second check, which at first passed every check: Stata value labels read in place of the codes, and an automation cut written as "at most 2", which would keep answers coded as missing (0 or a negative number). A check was added for each (a Stata file with value labels, and a hand-made file with such codes).
- A gate for the authors' file (respondents and selected plants by region) is written but could not be run. It would also show a reversed coding of the automation answer, as the selected plants would then not match the printed counts.

## 5. What it does not do
It does not reproduce any number from the survey: the survey file is not public, and the code has never been run on it. The made-up files mean nothing, and no result of them is reported.
It does not cover the bivariate analysis of Table 3, the mixed-effects ordered logit models of Tables 4 to 6, or Figures 3 and 4 (fixed-term contracts and agency work, seven bands).
It does not test the case studies, which are interviews.

## 6. Choices the paper does not state
Each is a switch in `code/settings.json`; `out/choices.tsv` lists them with their place in the paper.
- Which automation codes are kept: codes 1 and 2, if the file codes the five answers in the order the paper lists them (p. 253). The codes of the real file are not printed.
- How a median that falls between two bands is reported: Stata's rule (the average of the two middle answers when their number is even, shown as "between" two bands) by default, with the lower or upper middle answer as options. On the rebuilt answers all three rules give the same bands.
- The variant of the Mann-Whitney test: the normal approximation with the correction for ties and no continuity correction (as Stata's ranksum), chosen before any run because the paper names Stata for its regressions (p. 256). On the rebuilt answers, the exact test gives 0.0013 and 0.0113 and the continuity variant gives 0.0016 and 0.0119; only the default gives both printed values.
- The number of German respondents expected by the gate: 145 (the article, p. 253) or 142 (the 2019 project report on the same survey, pp. 16-17). The code itself reports the number it finds.
- Blanks are dropped for each variable on its own, as Table 2 gives a different number of answers for each variable. No weights.

## 7. How to get the data
The plant-level survey of employee representatives in German and CEE automotive supplier plants (2015-2016, project "Perspectives of the Automotive Supplier Industry", funded by the Hans Böckler Foundation) is cited by the paper as unpublished; no public route is known. It was not obtained. Place it as `survey.dta` or `survey.csv` in an inputs folder.

## 8. How to run it
Python 3.11 with NumPy 1.26, pandas 2.2 and SciPy 1.13.
From the folder `improved/`:
- With the authors' file: `python3 code/run_all.py <inputs folder>`; then `python3 test/test_all.py --real <inputs folder>` for the gate on counts.
- The checks: `python3 test/test_all.py --out out`, `python3 test/diagnostics.py out`, `python3 test/plant_errors.py --out out`.
Without a survey file the run stops with a message.

## 9. Files
- `improved/code/`: `survey_fig.py`, `run_all.py`, `settings.json`.
- `improved/test/`: `test_all.py`, `make_fake.py`, `plant_errors.py`, `diagnostics.py`, `targets.json` (the printed values used by the checks).
- `improved/out/`: `checks.txt`, `planted.txt`, `diagnostics.tsv`, `choices.tsv`.
- `improved/log/frozen.txt`: the rules written before the run, with the dated amendment.
- `improved/inputs/SOURCES.tsv`: the inputs and where they are (no data).
- `improved/README.md`: a guide to these folders.

## Note of 29 December 2026: the 10 percent match rule

On 29 December 2026 the project lead changed the census project's match rule: a re-run number matches when it is within 10 percent of the printed number and in the same direction. The condition that it also round to the printed digits was dropped, and a printed bound is compared as the printed number. The rules for a match stated in this file are those in force when it was written (within 4 percent, and in some cases rounding to the printed digits). Under the new rule the level of this study, 3 of 6, does not change.
