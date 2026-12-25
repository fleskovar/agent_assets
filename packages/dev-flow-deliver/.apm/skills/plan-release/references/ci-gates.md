# CI gates

A gate stops a change. A report that nobody must obey is not a gate.

## Order

Cheap checks first, so that a small mistake fails in seconds:

1. Format, lint and types
2. Build
3. Unit and integration tests
4. Lowered bar: `floor_guard.py`, if `CONSTRAINTS.md` exists
5. Requirement trace: `trace.py --results`, if the project uses requirement IDs
6. Known defects in dependencies
7. End-to-end tests, on the build from step 2

Release the artifact that passed. If you build again, you release something that nobody tested.

## Rules

- **Each gate is required** in the branch protection. Test it: open a change that breaks the rule,
  and see that the merge is blocked. For a new gate, also see it pass on a clean change.
- **A test command that finds no tests must fail.** Some runners exit with 0. For example,
  `dotnet test --filter` with a filter that matches nothing.
- **A flaky test is a bug.** Log it. An automatic retry hides it.
- **Use the lock file** in the install step, so that CI and production have the same dependencies.
- **CI has no production secrets.** Only the deploy job has them, and changes from outside the
  team cannot start it.
- **Do not put text from a pull request into a shell command.** A title or branch name can contain
  a command. Give it through an environment variable, in quotes.
- **A clean checkout has no ignored files.** Create the `.env` and the test data in the job, or the
  gate checks a different system from yours.

If the pipeline takes longer than about 10 minutes, people avoid it. First store the dependency
cache, then run independent jobs in parallel, then divide the test suite. Do not remove a check
to make it faster. Move it to a schedule only if the user agrees.
