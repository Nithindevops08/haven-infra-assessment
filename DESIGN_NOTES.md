# Design Notes

## B2 — idempotency key

State exactly what key your `cost_tag_check.py` uses to decide a plan has already been
checked/reported on. Use the word "idempotency" in your explanation.

The idempotency key for a missing-tag finding is the Terraform resource `address`. The check
deduplicates findings by address within one invocation. It stores no cross-run state: each run
re-reads the plan and recomputes the same exit code and one output line per failing address.

## B3 — MCP wrapper

Which MCP transport did you use, and why? What can your tool access, and how did you limit
that? What input does it read that you don't control, and how do you handle it?

<!-- Your answer here -->

## Any other decision with a non-obvious alternative

Access is evaluated through the report-to-tenant-to-property relationship and compared at the
LandlordAccount boundary. Missing or ambiguous tenant/property matches deny access.
