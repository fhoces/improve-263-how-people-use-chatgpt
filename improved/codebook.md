# Codebook (column names are ours; the authors' data and column names are not public)

## Conversations table (input of code/sample_filters.py)
| column | meaning | paper |
|---|---|---|
| conversation_id | any identifier of the conversation | |
| date | day the sampled message was sent (YYYY-MM-DD) | restriction 1, PAPER line 340; footnote 14, line 320 |
| opted_out_training | 1 if the user opted out of sharing messages for model training | restriction 2, line 341 |
| self_reported_under_18 | 1 if the user's self-reported age is under 18 | restriction 3, line 342 |
| conversation_deleted | 1 if the user deleted the conversation | restriction 4, line 343 |
| account_deactivated | 1 if the account was deactivated | restriction 4, line 344 |
| account_banned | 1 if the account was banned | restriction 4, line 344 |
| logged_out | 1 if the message came from a logged-out user | restriction 5, lines 345 to 346, footnote 16 |

Missing values in the yes or no columns count as no.

## Conversation file (input of code/build_request.py)
A JSON list of messages in order, each {"role": "user" or "assistant", "content": text}, and the position of the sampled user message.

## Labels table (input of code/table1.py)
| column | meaning | paper |
|---|---|---|
| date | day of the sampled message (YYYY-MM-DD) | |
| label | 1 likely part of work, 0 likely not part of work, empty if the answer was not acceptable | Appendix A.1, PDF p. 43 |
| sampling_rate | optional: rate at which the message's source table was sampled | PAPER line 347 (rate "varied over time", not printed) |

## Totals table (input of code/table1.py)
| column | meaning | paper |
|---|---|---|
| date | day (YYYY-MM-DD) | |
| total | exact messages that day from all consumer plans (Free, Plus, Pro) | Table 1 note, PAPER line 151; lines 324 to 329 |
| total_sample_population | optional: the same count with the sample's exclusions | not stated in the paper (switch --totals) |

## Output (code/table1.py, OUTDIR/table1.csv)
end_date, nonwork, nonwork_share, work, work_share, total (messages per day, 7-day average), sampled_messages (labelled messages in the window).
