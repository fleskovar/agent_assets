# Feedback loops

## Ways to build a red command

Try them in this order:

1. **Failing test** at the seam that the bug passes through.
2. **HTTP script** against a development server.
3. **CLI call** with a fixture. Compare the output with a known good output.
4. **Headless browser script** that asserts on the page, the console or the network.
5. **Replay** of a captured request, payload or event log.
6. **Throwaway harness**: the smallest part of the system that runs the broken path.
7. **Property or fuzz loop**, if the output is only sometimes wrong. Print the seed.
8. **Bisection**: a script for `git bisect run`, if an older version was good.
9. **Differential run**: the same input through two versions or two configurations.
10. **Human in the loop**, as the last option. Copy
    [../scripts/hitl-loop.template.sh](../scripts/hitl-loop.template.sh). It guides a person
    through the steps and returns their answers.

## Make the loop tight

- **Faster:** cache the setup, skip unrelated start-up, run less of the suite.
- **Sharper:** assert the exact symptom, not "no crash".
- **More deterministic:** set the clock, seed the random values, isolate files, block the
  network.

## Flaky bugs

An intermittent failure is a reproduction with a missing variable. Increase the failure rate
until you can work with it: run the trigger 100 times, run in parallel, add load, make timing
windows smaller. A rate of 50% is sufficient. A rate of 1% is not. Never "fix" a flaky test
with a retry, a sleep or a skip.

## Slow bugs

Measure first. Record a baseline with a timing harness, a profiler or a query plan. The red
command asserts a limit: "10 000 rows in less than 2 s". Then bisect. Logs are usually the
wrong tool here.

A wrong number is worse than no number. Before you report or use a measurement, answer these:

1. **What limits it?** Name the resource or the code path, from a profile. If you cannot, you do
   not know what you measured.
2. **Is each side configured as in production?** Same build type, data, versions and cache state.
3. **Is it possible?** If the changed part takes 10% of the time, the total cannot become 50%
   faster.
4. **Did the work happen?** Count errors and results. A fast run can be a run that failed.
5. **Does it repeat?** Alternate the two versions. Give the median, the range and the number of
   runs. If the range is larger than the effect, the result is "no measurable difference".
6. **Does a user wait for it?** If not, the correction has no value.

To correct it, try in this order: do not do the work, do it one time, do it less, do it later, do
it at the same time as other work, make it cheaper. Stop when the limit is reached.

## Bugs that you cannot reproduce

1. Ask for the missing fact: "Which currency was the invoice in?", not "Can you give more
   details?"
2. Ask for an artifact, with secrets removed: a HAR file, a log, a core dump, a recording.
3. If the report is credible, propose the logging that was missing, as its own issue. Get
   permission before you add it to production.
4. Flag the bug with what you tried, what you ruled out, and the one fact that you need.
   Do not close it, and do not guess a fix.
