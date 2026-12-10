# How People Use ChatGPT: code for Table 1, written from the paper

Paper: Aaron Chatterji, Tom Cunningham, David Deming, Zoe Hitzig, Christopher Ong, Carl Shan and Kevin Wadman, "How People Use ChatGPT", NBER Working Paper 34255, September 15, 2025. Table 1 (PDF p. 4) gives daily consumer ChatGPT messages, work and non-work, as 7-day averages ending 26 June 2024 and 26 June 2025.

The authors say their code is "available on request" and did not publish it. The code here was written by the census project from the paper's text alone. The messages and the daily totals are internal to OpenAI, so the code has never been run on the authors' data. **No number of the paper was reproduced.**

Line numbers ("PAPER line N") in the code refer to the census project's text copy of the paper; page numbers are those of the NBER PDF.

## Files
| file | what it does |
|---|---|
| prompts/work_nonwork.txt | the work or non-work classifier prompt, Appendix A.1, typed from PDF p. 43, wrapped lines joined |
| code/build_request.py | builds the classifier request for one sampled user message: up to 10 prior messages as context, each message cut to 5,000 characters, an empty slot for the personal-data filter, the A.1 prompt in front |
| code/classify.py | a stub for the model call (raises: the model is not available here) and the parser that reads the answer "1" or "0" as a label, anything else as missing |
| code/sample_filters.py | the five sample restrictions (date window, opted out of training, under 18, deleted or deactivated or banned, logged out) as five named filters |
| code/table1.py | daily non-work shares with weights, times the daily totals, 7-day averages, printed as Table 1 |
| tests/ | unit tests on made-up inputs (run: `python3 -I -m unittest discover -s tests`) |
| codebook.md | the column names the code expects |
| choices.md | each choice made in writing the code, with the paper's lines |

All scripts take their input and output paths as arguments; requirements are Python 3 and pandas.

## Switches and defaults
| script | switch | default | other values | paper |
|---|---|---|---|---|
| build_request.py | --layout | messages (prompt as system message, then the chat) | transcript (one text message) | not stated |
| build_request.py | --max-context | 10 | any | PAPER lines 376 to 377, 1863 to 1865 |
| build_request.py | --max-chars | 5000 | any | PAPER line 388 |
| sample_filters.py | --start, --end | 2024-05-15, 2025-06-26 | end 2025-07-31 | footnote 14 (line 320); "May 2024 to July 2025" (line 340) |
| table1.py | --weights | day_total: each day's weights sum to its exact total (equal within a day; 1 / sampling rate within a day if a rate column is given, our refinement) | equal: equal weights across all days | PAPER lines 347 to 348, 544; no formula printed |
| table1.py | --totals | all_consumer | sample_population (totals with the sample's exclusions) | line 151; lines 153 to 155 |
| table1.py | --share | ratio_of_sums (mean non-work count over mean total, 7 days) | mean_of_daily (mean of 7 daily shares) | lines 155 to 156 |
| table1.py | --end-dates, --window-days | 2024-06-26 2025-06-26, 7 | any | lines 155 to 156 |

## What is missing and cannot be built here
1. The daily message totals from all consumer plans (the Growth dataset, PAPER lines 302 to 303 and 324 to 329). Internal to OpenAI; no public stand-in.
2. The classified sample of about 1.1 million conversations, one user message each. Internal to OpenAI. The only public data of the same kind are a third-party chatbot's conversations (WildChat), not consumer ChatGPT users.
3. The personal-data filter, Privacy Filter, "an internal LLM-based tool" (PAPER lines 372, 393): named, not specified. An empty slot in build_request.py.
4. The classifier model, "gpt-5-mini" (PAPER line 391): snapshot and sampling settings not stated; a paid service. A stub in classify.py.

## The sample as printed three ways
- "approximately one million de-identified messages ... between May 2024 and June 2025" (PAPER lines 305 to 307);
- "approximately 1.1 million conversations" with messages "from May 2024 to July 2025" (PAPER lines 338 to 340);
- "May 15, 2024 and June 26, 2025" (footnote 14, PAPER line 320), also in the Figure 6 note (line 544).
The code uses footnote 14's dates by default; the end date is a parameter.

## What the tests show
The tests use made-up inputs. They show that the code runs and that its arithmetic is right: for example, constant daily inputs built from the printed cells of Table 1 return those cells. That is a check of the arithmetic, not a reproduction: the inputs were made from the paper's own numbers.
