# Improvement of "AI-exposed jobs deteriorated before ChatGPT" (Frank, Javadian Sabet, Simon, Bana and Yu)

arXiv 2601.02554 (version of 16 October 2026).

**What was improved, and how it was checked: see the report, [IMPROVEMENT-REPORT.md](IMPROVEMENT-REPORT.md).**

This repository holds the code of one improvement made by the census of quantitative analyses of AI and the US economy.
It was carried out on 10 December 2026. It holds code, the points read from the paper's figure, and our own results.
It holds no input data: every input is public and listed with its address and hash in `improved/inputs/SOURCES.txt`.

## What is original and what is improved

| Folder | What it holds | Who wrote it |
|---|---|---|
| `original/` | A README: the authors published no code for the paper's headline figure, and where we looked | (nothing of the authors' to copy) |
| `improved/` | Python code that rebuilds Fig. 1A from the public claims and employment files, our outputs (`out/`), the figure's points as read, and the list of choices | the census project |

## How to get the data

All public: the Department of Labor's ETA 203 claims file (one CSV), the twelve BLS OEWS May state files for 2014 to
2025 (zips; bls.gov serves them to a browser, not to a script), and, for tier 2 only, the task labels of Eloundou and
others. Addresses and hashes: `improved/inputs/SOURCES.txt`.

## Running

Python 3 with pandas, numpy, openpyxl and matplotlib (PyMuPDF for reading the figure, ruptures for diagnostic d).

1. Put `ar203.csv` in `improved/raw/materials-fetched/eta203-2026-12-10/` (or set `RAW_DIR` to a folder holding
   `materials-fetched/`), and unzip the OEWS files into `improved/inputs/oews/` (one folder per year, `oesm14st` to `oesm25st`).
2. From `improved/code/`, in order:
   `python3 a1_inventory.py`, `python3 a2_eta203_map.py`, `python3 a3_exposure_tier1.py <supplement as text>`,
   `python3 a4_risk.py`, `python3 a7_a8_main.py tier1`. For tier 2: `python3 a11_exposure_tier2.py <full_labelset.tsv>`,
   then `python3 a7_a8_main.py tier2`.
3. The match is written to `improved/out/match.txt` (and `match_tier2.txt`). The census project ran steps 1 and 2
   again from this repository's copy: both files came out byte for byte the same as the ones here.

`a3_exposure_tier1.py` and `a_table_s3.py` read the paper's supplement as plain text (the PDF converted to text, one line
per PDF line); `a6_read_figure.py` reads the PDF itself. Those three need a copy of the paper, which is not in this
repository.
