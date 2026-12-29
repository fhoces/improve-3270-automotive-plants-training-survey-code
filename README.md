# Improvement of "Automation, Skill Requirements, and Labour-Use Strategies. High-wage and Low-wage Approaches to High-tech Manufacturing in the Automotive Industry" (Krzywdzinski)

New Technology, Work and Employment 32(3), 2017, pp. 247-267.

**What was improved, and how it was checked: see the report, [IMPROVEMENT-REPORT.md](IMPROVEMENT-REPORT.md).**

This repository holds one improvement made by the census of quantitative analyses of AI and the US economy: Python code, written from the paper
by the census project, for the steps behind Figures 1 and 2 (the choice of highly automated plants, the share of plants in each answer band by
region, the median band and the Mann-Whitney test), with tests on made-up files. Everything is in `improved/`. It holds none of the author's
materials and no input data. The code has never been run on the author's survey.

## Where to get the original materials

- **The paper**: accepted manuscript on EconStor, https://hdl.handle.net/10419/199008. The author published no code and no data for it. Section 2
  of the report lists the places searched.
- **The plant-level survey of employee representatives** (German and Central Eastern European automotive supplier plants, 2015-2016): cited by
  the paper as an unpublished dataset. No public route is known.

## Running

Python 3 with numpy, pandas and scipy. From `improved/`:

    python3 test/test_all.py --out out        # checks on printed values, a hand-made file and made-up files
    python3 test/diagnostics.py out           # other test and median variants on answers rebuilt from the printed figures
    python3 test/plant_errors.py --out out    # planted errors that the checks must catch

With the survey file placed as `survey.dta` or `survey.csv` in a folder:

    python3 code/run_all.py <folder>
    python3 test/test_all.py --real <folder>  # gate on the counts of respondents and selected plants
