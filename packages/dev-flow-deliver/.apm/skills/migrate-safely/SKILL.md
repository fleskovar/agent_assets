---
name: migrate-safely
argument-hint: "[the schema change, or the API or feature to remove]"
description: Change something that others already depend on, without downtime and without lost data. Covers live database changes with expand, backfill and contract, and the removal of an API, feature or library. Use when you rename, retype, split or drop a column or table, write a migration for a database with real data, change a stored or public format, or deprecate and remove code that has users. Also use when the migration looks like one simple line.
---

# Migrate safely

During a deployment, old and new code run at the same time. After a rollback, old code runs again.
So there is one rule: **at each step, the old version and the new version both work.**

A rollback restores code. It does not restore data.

If there is no real data and no other user, do not use this process. Change it in place, and say
why that is safe.

## Database: expand, migrate, contract

Never rename, retype or drop in place. Each line is a **separate release**:

| # | Release | Reads | Writes | Way back |
| --- | --- | --- | --- | --- |
| 1 | **Expand:** add the new column, nullable or with a default | old | old | Drop the new column |
| 2 | **Write both**, in the same transaction | old | old and new | Previous code |
| 3 | **Backfill** the existing rows, then **compare** | old | old and new | Nothing to undo |
| 4 | **Switch the reads** | new | old and new | Previous code. The old column is still correct |
| 5 | **Stop the old writes.** First make the old column nullable, if it is not | new | new | Code of step 4. **Not** older code: new rows have no old value |
| 6 | **Contract:** drop the old column | new | new | **None.** Only the backup |

- **The backfill is after the double writes.** In the opposite order, the rows that change between
  the two steps are lost. Start it only when no instance of the old version runs. If you go back to
  code that writes only the old column, do the backfill again.
- **Backfill in small batches,** with a pause. One large update locks the table. Update only the
  rows that still need it, so that you can stop and start again.
- **Compare before step 4.** Count the rows where old and new do not agree. The number must be 0.
  Run it again before step 5.
- **All writers must write both.** Search for other services, jobs, scripts, imports and
  administration tools that write to this table. If you cannot change one of them, use a database
  trigger.
- **Wait between 4 and 6** for longer than the time in which you would still roll back.
- **Do a backup before step 6,** and restore it one time in a different place. A backup that you
  did not restore is a hope.

**Locks.** Read the documentation of your database version for the exact statement. A statement
that is instant in one version can rewrite the full table in another. Create a large index with
the option that does not block writes. Set a short lock timeout, so that the migration fails and
not the application.

**New constraint:** first correct the data and all the writers. Then add the constraint. If the
database permits it, add it without a check of the old rows, and check them in a second step.

**Test it** on a copy with a realistic size, without personal data. Run each migration up, down
and up again. Run the tests of the **old** code against the **new** schema. That is the test that
people forget.

The same steps apply to a message format, a cache entry, a file format and a save file: read both
formats first, then write the new one.

## Remove an API, feature or library

1. **Decide.** Who uses it, what does it cost to keep, and what replaces it? If nothing replaces
   it, the user must agree that the ability goes away.
2. **Measure the use.** Add a counter or a log at the entry. A text search does not find external
   callers, reflection, saved links or scheduled jobs.
3. **Give the replacement,** and prove that it does all that the users need. This includes the
   behaviour that nobody documented: order of results, error texts, timing. Somebody depends on it.
4. **Announce it** with a date, a migration step and a warning at run time.
5. **Move the users** one at a time. If you own the old one, you do the work, or you give a tool.
   An adapter with the old interface on the new code lets them move later.
6. **Prove that the use is zero** for a full business period. A monthly job is not visible in one
   week.
7. **Remove** the code, tests, documentation, configuration and flags in one change.

Do not add features to the old one during the migration.

## Tickets

Create one ticket for each release, and block it by the one before. The contract ticket has the
condition in it, for example "not before 2 weeks after step 4, and 0 differences". If not, step 6
stays open for years or occurs too early.

**Done when:**

- [ ] Each step is its own release, and the plan says how to go back from it.
- [ ] The old code passed its tests on the new schema.
- [ ] The comparison gave 0 differences, with the query and its output.
- [ ] The destructive step is last, alone, and after a backup that you restored.
- [ ] Nothing refers to the old name.
