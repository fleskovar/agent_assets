/**
 * Human-readable case folders for a Svelte 5 feature.
 *
 *   npm run test:cases
 *   npm run test:cases -- -t overdue-invoice-fees
 *   npm run debug:case -- overdue-invoice-fees
 *
 * A UI case folder holds three kinds of baseline, in increasing brittleness —
 * add the later ones only when they earn it:
 *
 *   outputs/view_model.json  the pure projection. Always. This is the real test.
 *   outputs/rendered.txt     normalised visible text. When copy and ordering matter.
 *   outputs/a11y_tree.txt    roles and accessible names. When the semantics matter.
 *
 * No pixel snapshots here: they fail on a font update and teach nobody anything.
 * If a visual regression matters, use Playwright's screenshot comparison in the
 * e2e suite, not in a case folder.
 *
 * The file is named *.svelte.test.ts so the Svelte compiler processes the runes
 * used by the store under test.
 */
import { readdirSync, readFileSync, statSync } from "node:fs";
import { join } from "node:path";
import { flushSync } from "svelte";
import { render } from "@testing-library/svelte";
import { describe, expect, it } from "vitest";
// The parsers that production uses, so that a mistake in an input file fails here with a clear message.
import { parseAsOfDate, parseInvoices, parseLateFeePolicy } from "$lib/billing/lateFeeInputs";
import LateFeeTable from "$lib/billing/LateFeeTable.svelte";
import { buildLateFeeSummary, LateFeeStore } from "$lib/billing/lateFeesViewModel.svelte";

const CASES_ROOT = join(__dirname, "cases");

function listCaseNames(): string[] {
  const folderNames = readdirSync(CASES_ROOT).sort();
  return folderNames.filter((name) => statSync(join(CASES_ROOT, name, "inputs")).isDirectory());
}

function readText(caseDir: string, folder: string, fileName: string): string {
  return readFileSync(join(caseDir, folder, fileName), "utf8").trimEnd();
}

function readJson(caseDir: string, folder: string, fileName: string): unknown {
  return JSON.parse(readText(caseDir, folder, fileName));
}

/** Collapse whitespace so a formatting change in the template is not a failure. */
function normaliseText(element: HTMLElement): string {
  const lines = (element.textContent ?? "").split("\n");
  const trimmedLines = lines.map((line) => line.replace(/\s+/g, " ").trim());
  return trimmedLines.filter((line) => line !== "").join("\n");
}

describe.each(listCaseNames())("case %s", (caseName) => {
  const caseDir = join(CASES_ROOT, caseName);
  const invoices = parseInvoices(readJson(caseDir, "inputs", "invoices.json"));
  const policy = parseLateFeePolicy(readJson(caseDir, "inputs", "policy.json"));
  const asOf = parseAsOfDate(readJson(caseDir, "inputs", "as_of.json"));

  it("projects the documented view model", () => {
    const summary = buildLateFeeSummary(invoices, policy, asOf);

    expect(summary).toEqual(readJson(caseDir, "outputs", "view_model.json"));
  });

  it("renders the documented text", () => {
    const { container } = render(LateFeeTable, { props: { invoices, policy, asOf } });

    expect(normaliseText(container)).toBe(readText(caseDir, "outputs", "rendered.txt"));
  });

  it("is documented", () => {
    expect(statSync(join(caseDir, "README.md")).isFile()).toBe(true);
  });
});

/**
 * Runes need a reactive root and an explicit flush. This is the one Svelte-5
 * specific trap in the pattern: without flushSync the $derived has not
 * recomputed and you assert on the previous value.
 */
describe("late fee store reacts to a new as-of date", () => {
  it("recomputes the summary when the date moves", () => {
    const caseDir = join(CASES_ROOT, "overdue-invoice-fees");
    const invoices = parseInvoices(readJson(caseDir, "inputs", "invoices.json"));
    const policy = parseLateFeePolicy(readJson(caseDir, "inputs", "policy.json"));

    const cleanup = $effect.root(() => {
      const store = new LateFeeStore(invoices, policy, "2026-03-31");
      expect(store.summary.rows).toHaveLength(4);

      store.setAsOf("2026-03-01");
      flushSync();

      expect(store.summary.rows).toHaveLength(0);
    });

    cleanup();
  });
});
