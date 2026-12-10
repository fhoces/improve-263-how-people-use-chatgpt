# Improvement of "How People Use ChatGPT" (Chatterji, Cunningham, Deming, Hitzig, Ong, Shan and Wadman)

NBER Working Paper 34255, September 15, 2025.

**What was improved, and how it was checked: see the report, [IMPROVEMENT-REPORT.md](IMPROVEMENT-REPORT.md).**

This repository holds the code of one improvement made by the census of quantitative analyses of AI and the US economy.
It was carried out on 9 December 2026. It holds code, the printed work classifier prompt, notes and unit tests, and no data.

## What is original and what is improved

| Folder | What it holds | Who wrote it |
|---|---|---|
| `original/` | A README: what the authors published and where we looked | (nothing of the authors' to copy) |
| `improved/` | Python code for the chain to Table 1 (work and non-work messages per day, June 2024 and June 2025), every unstated choice a switch, and unit tests | the census project; the prompt text is the paper's (Appendix A.1) |

## How to get the data

The inputs are internal to OpenAI and not public: a sample of consumer ChatGPT conversations with their messages, and
exact daily message totals. Only the authors hold them. The paper's classifier model (gpt-5-mini) is a paid OpenAI model;
the snapshot and settings are not stated, so the code's model call is a stub that a holder replaces.

## Running

Python 3 with pandas. From `improved/`:

    python3 -I -m unittest discover -s tests

The scripts take their files as arguments; see `improved/README.md` and `improved/codebook.md`.
