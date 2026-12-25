/**
 * inputs/ on disk -> the output documents a case expects, keyed by filename.
 *
 * Deliberately free of Vitest: the same function backs the test, the debug
 * entry point at the bottom, and the baseline regenerator. Run one case with a
 * clean call stack and no test-framework frames:
 *
 *   npx tsx tests/run-case.ts overdue-invoice-fees
 */
import { readFileSync } from "node:fs";
import { join, dirname } from "node:path";
import { fileURLToPath } from "node:url";
// The parsers that production uses, so that a mistake in an input file fails here with a clear message.
import { parseAsOfDate, parseInvoices, parseLateFeePolicy } from "../src/billing/adapters/lateFeeInputs";
import { assessLateFees } from "../src/billing/domain/lateFees";

export const CASES_ROOT = join(dirname(fileURLToPath(import.meta.url)), "cases");
export const JSON_INDENT = 2;

export function readJson(path: string): unknown {
  return JSON.parse(readFileSync(path, "utf8"));
}

export function runCase(caseDir: string): Record<string, unknown> {
  const inputsFolder = join(caseDir, "inputs");
  const invoices = parseInvoices(readJson(join(inputsFolder, "invoices.json")));
  const policy = parseLateFeePolicy(readJson(join(inputsFolder, "policy.json")));
  const asOf = parseAsOfDate(readJson(join(inputsFolder, "as_of.json")));

  const assessment = assessLateFees(invoices, policy, asOf);

  return {
    "assessed_fees.json": assessment.assessed,
    "skipped.json": assessment.skipped,
  };
}

// Debug entry point: `npx tsx tests/run-case.ts <case-name>`, or the
// "Debug: one human-readable case" launch configuration.
if (process.argv[1] === fileURLToPath(import.meta.url)) {
  const caseName = process.argv[2] ?? "overdue-invoice-fees";
  console.log(JSON.stringify(runCase(join(CASES_ROOT, caseName)), null, JSON_INDENT));
}
