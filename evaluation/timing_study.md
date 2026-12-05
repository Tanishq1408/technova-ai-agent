# Timing study: does the assistant save time? (own evidence for Blocks 5 and 6)

The business case depends on one number: the share of lookup time the
assistant saves (`time_saving` in `evaluation/cost_model.py`). The break-even
is about 19 % for 10 clerks. This study measures it in about one hour per
person.

## Setup

- Two ways to answer the same question:
  - **Baseline:** the FastAPI Swagger UI at http://127.0.0.1:8000/docs. It
    stands in for ERP screens: structured forms, one endpoint per screen, you
    have to know which one to open.
  - **Assistant:** the Streamlit app.
- Ten tasks from `evaluation/test_cases.json`: L01, L04, L05, S01, S04, S06,
  S07, S08, W01, E02.
- Run `python -m data.seed_data` before each person starts.

## Procedure

1. Each participant does tasks 1-5 with one method and tasks 6-10 with the
   other. Half the participants start with the baseline, half with the
   assistant (counterbalancing, so the learning effect does not favour one
   method).
2. Timer starts when the participant reads the task, stops when they say the
   correct answer (or the write is confirmed for W01).
3. Record seconds, whether the answer was correct, and anything that went
   wrong, in `timing_study_template.csv`.
4. Better: also ask at least one person outside the team (a classmate). The
   team built the system and knows its tools, which biases both methods.

## Analysis

- time saving = 1 − median(assistant seconds) / median(baseline seconds)
- error rate per method
- then: `python -m evaluation.cost_model --time-saving <result>`

## Limits to state on the slide

Swagger is not a real ERP, the data set is tiny, participants are students, n
is small. The result is an indication for a pilot decision, not proof of
production savings. A real pilot would measure handling time per inquiry in
the distributor's ticket system before and after.
