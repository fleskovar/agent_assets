# BDD in C#

**Recommendation: Reqnroll**, with the test framework that the project already uses.

| | Select it when |
| --- | --- |
| **Reqnroll** | People outside the team read the `.feature` files. The default |
| **LightBDD** | Only developers read them. Scenarios are C# methods, with a report and no Gherkin |
| Plain xUnit or NUnit tests with a trait | You need the link to requirements and nothing more |

**Do not start with SpecFlow.** Support ended on 31 December 2024, and NuGet marks it as
legacy. Reqnroll is a fork by the original author of SpecFlow. To migrate, use the
`Reqnroll.SpecFlowCompatibility` package first, or replace the package and namespace names.
Checked in December 2026 with Reqnroll 3.3.4 on .NET 10.

## Set up Reqnroll

```bash
dotnet add package Reqnroll.xUnit      # or .xunit.v3, .NUnit, .MSTest, .TUnit
```

```csharp
[Binding]
public sealed class LateFeeSteps
{
    private Invoice _invoice = null!;
    private int _fee;

    [Given("an invoice that is {int} days overdue")]
    public void GivenOverdueInvoice(int days) => _invoice = AnInvoice.Overdue(days);

    [When("fees are assessed")]
    public async Task WhenFeesAreAssessed() => _fee = await _assessor.AssessAsync(_invoice);

    [Then("the fee is {int}")]
    public void ThenTheFeeIs(int expected) => Assert.Equal(expected, _fee);
}
```

Reqnroll makes one instance of a binding class for each scenario, so fields are safe. To share
state between binding classes, put it in a small class and add it to their constructors. Do not
use `ScenarioContext` as a dictionary of strings. `async Task` steps work. Never write
`async void`.

`reqnroll.json`:

```json
{
  "$schema": "https://schemas.reqnroll.net/reqnroll-config-latest.json",
  "runtime": { "missingOrPendingStepsOutcome": "Error" },
  "formatters": { "html": { "outputFilePath": "reports/living_doc.html" } }
}
```

The HTML report is documentation that you can give to stakeholders.

## Traps that make a red scenario look green

1. **A filter that finds nothing exits with 0.** `dotnet test --filter` prints "No test
   matches" and succeeds. In CI, run all tests and then `trace.py`. Do not use the exit code of
   a filter as proof.
2. **The filter name depends on the framework.** xUnit: `Category=FR-001.1`. MSTest and NUnit:
   `TestCategory=FR-001.1`. The wrong name finds nothing, and see trap 1.
3. **An undefined step can be "inconclusive"**, which some pipelines accept. Set
   `missingOrPendingStepsOutcome` to `Error`, as above.
4. **`@ignore` skips a scenario and the run is still successful.** `trace.py` reports it as
   `SKIPPED`.

## Requirement IDs

Tags become test categories, and `@FR-001.1` works without changes. For a test that is not
Gherkin:

```csharp
[Fact]
[Trait("Category", "NFR-001")]          // NUnit: [Category("NFR-001")]
public void Assesses_ten_thousand_invoices_in_two_seconds() { }
```

## Commands

```bash
dotnet test --logger "trx;LogFileName=report.trx"       # all tests, and the report for trace.py
dotnet test --filter "Category=FR-001.1"                # the tests of one requirement (xUnit)
dotnet test -e "REQNROLL_DRY_RUN=true"                  # check the steps, do not run them
```

For Unity, keep the domain in a normal .NET project and run Reqnroll there. The Unity Test
Framework is not in the list of test frameworks that Reqnroll supports.
