# Improvement report: AI-exposed jobs deteriorated before ChatGPT

| | |
|---|---|
| Study | AI-exposed jobs deteriorated before ChatGPT |
| Authors | Morgan R. Frank, Alireza Javadian Sabet, Lisa Simon, Sarah H. Bana and Renzhe Yu, 2026 |
| Version used | arXiv 2601.02554, version posted 16 October 2026 |
| Census score before | 4 of 7: by the census rule that scores the more open of two outputs, the level rested on Table 1 (built on the authors' public Course-Skill Atlas, code not published); the headline, Fig. 1A, was at 3 of 7 |
| Census score after | 7 of 7: Fig. 1A rebuilt from raw public data with code written by the census project; 41 of 44 quarters within 4 percent (accepted as a match by the project lead); mark "our code" |
| Date | 10 December 2026 |
| Done by | Claude Opus 5.5 (code and checks), under the census project's improvement protocol |
| Cost | 6.42 dollars at list prices (code and checks 5.63, advice 0.79); the plan, written earlier, not included |

## 1. Summary
The paper's headline, Fig. 1A, shows by quarter how much lower or higher the risk of unemployment is in occupations
fully exposed to AI than in unexposed ones, from 2015 to 2025: the gap closes from early 2022, before ChatGPT. The
authors published no code for it. This repository rebuilds the figure from the Department of Labor's claims file, the
BLS state employment files and the exposure scores the paper prints, and gets within 4 percent of the figure's points
in 41 of 44 quarters, with the same low point (2022Q1: -87.2 against -87.6) and the same rise after it.

## 2. What the authors published
No code for Fig. 1A. The supplement prints the exposure scores by occupation and by group, and the regression behind
the figure (Eq. S5). The first author's GitHub repository holds a demonstration file of monthly risk by state and group,
and four of the authors published the Course-Skill Atlas used in Table 1. See `original/README.md`.

## 3. What was improved
Code, written from the paper, that maps the claims file's occupation columns to the 22 major groups, builds state
employment by group from the OEWS files, computes the monthly unemployment risk by state and group, and fits Eq. S5
(log risk on quarter indicators and their interaction with group exposure) to give the figure's percent differences.
Two exposure inputs: the scores printed in Table S2 (tier 1), and scores rebuilt from the task labels of Eloundou and
others (tier 2), which reproduce all 923 values of Table S1 and all 22 of Table S2.

## 4. How it was checked
- Against the figure: the 44 points of Fig. 1A were read from the PDF's vector drawing (each axis calibrated on six
  tick marks). Ours are within 4 percent in 41 of 44 quarters (median gap 2.2 percent, correlation 0.969), in both
  tiers. The misses: 2025Q4 (ours +17.7, figure -23.3; that quarter holds October 2025 alone), 2023Q3 (4.6 percent off)
  and 2023Q4 (4.1 percent off). The project lead accepted this as a match.
- Against the first author's demonstration file: the claim counts are equal in all 76,525 state, group and month cells.
  Its risk uses another denominator than the paper's formula, so the risk itself could not be compared.
- The census project ran the chain again from this repository's copy: the match files came out byte for byte the same.

## 5. What it does not do
It does not explain the 2025Q4 miss. It does not compute the standard errors of Eq. S5 or the risk for 2010 to 2014
(no OEWS state file before May 2014). Diagnostics on the paper's appendix tables (break dates, the federal funds model)
agree in part and are in `improved/out/diagnostics.csv`.

## 6. Choices the paper does not state
Each is in `improved/out/choices.tsv` with its options. The main ones: which May OEWS file serves each month (rule A:
the same calendar year; rule B, a diagnostic, gives 40 of 44); cells with zero claimants dropped (dropping the state and
group pair whole gives 27 of 44); monthly cells, not quarterly means (quarterly means give 20 of 44); the claims file of
10 December 2026, as the authors' download date is not stated.

A finding on the paper itself: in its Table S3 (months with zero claimants), 7 of 10 printed state columns equal one of
our columns exactly under another state's label (printed Delaware equals our California, for example), so the table's
state labels appear permuted. Dropping the two printed columns under the states whose zero counts they match gives 42
of 44.

## 7. How to get the data
All inputs are public, with addresses and hashes in `improved/inputs/SOURCES.txt`. The BLS site serves its files to a
browser, not to a script. The repository holds no data.

## 8. How to run it
See the README: Python 3, five scripts in order for tier 1, two more for tier 2.

## 9. Files
`original/README.md`: what the authors published. `improved/code/`: the scripts. `improved/out/`: our results, the
match files and the checks. `improved/inputs/`: the figure's points as read, the column map and the sources.
