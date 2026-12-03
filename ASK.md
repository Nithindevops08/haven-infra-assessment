# ASK.md

Fill this in before you write any B2 code.

List up to five questions you would ask the product owner about B2 (the access check and the
cost-tagging check). Next to each one, write the assumption you'll build on until you get an
answer.

| # | Question | Assumption I'll make |
|---|---|---|
| 1 | Is screening-report access scoped to the manager's entire landlord account or to an individual property? | Access is scoped to the landlord account, so the manager can view reports for any property under that account. |
| 2 | What should happen if the report's tenant or property record is missing? | Deny access; incomplete ownership data must fail closed. |
| 3 | Which tenant/billing tag must every changed, taggable resource carry? | Require a non-blank `landlord_account_id`, even if other identifiers such as `tenant_id` are present. |
| 4 | Should resources being deleted or read/no-op changes be checked for cost tags? | Check only resources whose actions include `create` or `update`; skip pure deletes, reads, and no-ops. |
| 5 | Should provider-default tags count when checking a resource? | Use `tags_all` when present because it includes effective provider defaults; otherwise use `tags`. |
