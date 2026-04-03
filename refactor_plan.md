# Refactor Plan

Overall Progress: **100%**

## Steps

- 🟩 Define the updated runtime package boundary.
  Scope the portable core to analytics, models, portfolio logic, and reporting/factsheets only.

- 🟩 Remove runtime path/config concepts from the core package.
  Delete runtime config/path modules and remove imports/usages tied to local machine configuration.

- 🟩 Remove runtime local persistence and file-export behavior.
  Replace filesystem and file-export APIs with one-release compatibility stubs that emit `DeprecationWarning` and raise.

- 🟩 Remove SQL/database support from runtime.
  Delete SQL runtime support and remove any runtime imports/usages that depend on it.

- 🟩 Remove direct data-provider fetching from runtime.
  Refactor runtime reporting/default helpers so all data must be supplied by callers and provider-neutral defaults use `rates_data=None`.

- 🟩 Refactor package imports for clean modular usage.
  Remove the flat namespace pattern and update runtime imports to use explicit module-level imports.

- 🟩 Update portfolio persistence entrypoints.
  Make `PortfolioData.save()` and `PortfolioData.load()` deprecated-and-erroring compatibility methods.

- 🟩 Trim core dependencies to analytics/reporting essentials only.
  Remove provider-, filesystem-, and storage-oriented dependencies from core packaging where they are no longer required by runtime.

- 🟩 Move provider-specific/example utilities out of runtime import paths.
  Keep examples/provider-specific code available without allowing accidental coupling into runtime imports.

- 🟩 Update runtime documentation for explicit input requirements.
  Document the caller-supplied data requirements for portable analysis and reporting usage.

- 🟩 Run focused verification on the refactored runtime surface.
  Verify imports, core analytics, portfolio workflows, and reporting entrypoints work without local config, local I/O, SQL, or provider fetching.
  Smoke-test entrypoint added in `QuantInvestStrats/scripts/smoke_test_portable_runtime.py`.
