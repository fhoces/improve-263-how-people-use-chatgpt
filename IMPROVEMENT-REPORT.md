# Improvement report: How People Use ChatGPT

| | |
|---|---|
| Study | How People Use ChatGPT |
| Authors | Aaron Chatterji, Tom Cunningham, David Deming, Zoe Hitzig, Christopher Ong, Carl Shan and Kevin Wadman, NBER Working Paper 34255 |
| Version used | September 15, 2025 |
| Census score before | 3 of 7: method described in detail; no code or data published |
| Census score after | 4 of 7: code exists, but the data are internal to OpenAI, so it cannot be run to the paper's result; mark "our code" |
| Date | 9 December 2026 |
| Done by | Claude Opus 5.5, as the agent that wrote the code and as a second agent that advised it and checked the work, under the census project's improvement protocol |
| Cost | 3.66 dollars at list prices (writing the code and its tests 1.60; search for materials, advice and checks 2.06). Writing the improvement plan cost 1.52 more |

## 1. Summary
The paper's code is "available on request" and its data are internal to OpenAI. This repository adds Python code,
written from the paper, for the chain to Table 1: the number of work and non-work messages sent per day in late June
2024 and late June 2025. It builds the classifier request for one message as the paper describes, parses the model's
answer, applies the five sample restrictions, weights the sampled messages to each day's total, and computes the table.
It has run only on made-up inputs. The score rises from 3 to 4 of 7.

## 2. What the authors published
The paper, with its classifier prompts in the appendix. No code or data; the replication package the paper names has no
link. Details in `original/README.md`.

## 3. What was improved
- **Classifier request** (`improved/code/build_request.py`): the printed work or non-work prompt, up to 10 earlier
  messages as context, each cut to 5,000 characters, with an empty slot for the privacy filter the paper names but does
  not describe.
- **Model call and answer** (`classify.py`): the call is a stub, since the model's snapshot and settings are not stated;
  the parser accepts only "1" or "0".
- **Sample** (`sample_filters.py`): the five restrictions of the paper (dates, opted out of training, under 18, deleted or
  banned accounts, logged-out users), each reporting what it drops.
- **Table 1** (`table1.py`): the daily non-work share, weighted so that each day's sample stands for that day's total
  messages, times the daily total, averaged over the seven days to 26 June of each year.
- **Every unstated choice as a switch**, with its paper line (`improved/choices.md`).

## 4. How it was checked
31 unit tests on made-up inputs, run by the agent that wrote the code and again by the second agent from a fresh copy of
this repository: all pass. They check the prompt text against the printed one, the paper's worked example of a request
(Table 2), the context and length limits, the answer parser, each sample restriction, every switch on hand-computed data,
and that constant daily inputs built from Table 1's printed cells give back its printed totals and shares (238, 213 and
451 million for 2024; 1,911, 716 and 2,627 million for 2025). That last test checks the arithmetic only, not a
reproduction. No number of the paper was reproduced from data.

## 5. What it does not do
- It does not reproduce the paper's results: the messages and daily totals are internal to OpenAI.
- It calls no model, and it does not fill the privacy filter, which the paper does not specify.
- It does not use the public conversations of the WildChat dataset as a stand-in (that would need paid model calls).

## 6. Choices the paper does not state
All in `improved/choices.md`. The main ones: how the sampled messages are weighted to the daily totals (default: equal
weights within a day, scaled so the day sums to its total, as the paper's two sentences on weights describe; a
within-day refinement by sampling rate is ours), whether the share is a ratio of sums or a mean of daily shares, the end
date of the sample (the paper gives two), and how the prompt and context are laid out in the request.

## 7. How to get the data
Not public; only the authors hold them. See the top README.

## 8. How to run it
Python 3 with pandas. The test command is in the top README.

## 9. Files
- `original/`: a README on what the authors published and where we looked.
- `improved/`: the code, the printed prompt, the tests, the code's README, the codebook of inputs and the choices.
