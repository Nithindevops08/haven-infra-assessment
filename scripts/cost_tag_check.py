"""
B2, part 2 — implement the cost-tagging check.

Read fixtures/plan.json for the shape of a `terraform show -json` plan: a `resource_changes`
list, where each entry has a `type`, an `address`, and `change.after`.

Implement check_plan() so it:
  - Looks at every resource whose `change.actions` includes "create" or "update". A replace
    shows up as ["delete", "create"], so it counts. Skip everything else: "no-op", "read" and
    a pure "delete".
  - Only checks resources that can carry tags. An entry is taggable when `change.after` has a
    `tags` key (its value may be null or {}). An entry with no `tags` key, such as a lifecycle
    configuration, is not taggable and must not be flagged.
  - Reads a resource's effective tags from `tags_all` when that key is present, and from `tags`
    otherwise (provider default_tags only show up in `tags_all`).
  - Fails (returns a non-zero exit code) if the effective tags are missing `landlord_account_id`
    or it is blank. That tag identifies the real billing unit, per README.md's domain model —
    not whatever tag the resource happens to already carry.
  - Is idempotent: running this twice against the same plan file produces the same result,
    with no duplicate output and no flipped pass/fail.
  - Prints which specific resource address(es) are missing the tag.

Run manually: python scripts/cost_tag_check.py fixtures/plan.json
"""
import json
import sys


def check_plan(plan_path: str) -> int:
    """
    Returns an exit code: 0 if every taggable resource being created/changed has a non-blank
    `landlord_account_id`, non-zero otherwise.
    """
    with open(plan_path, encoding="utf-8") as plan_file:
        plan = json.load(plan_file)

    if not isinstance(plan, dict):
        raise ValueError(f"{plan_path}: plan must be a JSON object")

    resource_changes = plan.get("resource_changes")
    if not isinstance(resource_changes, list):
        raise ValueError(f"{plan_path}: resource_changes must be a list")

    missing_addresses = []
    reported_addresses = set()

    for index, resource in enumerate(resource_changes):
        if not isinstance(resource, dict):
            raise ValueError(f"{plan_path}: resource_changes[{index}] must be an object")

        change = resource.get("change")
        if not isinstance(change, dict):
            raise ValueError(f"{plan_path}: resource_changes[{index}].change must be an object")

        actions = change.get("actions")
        if not isinstance(actions, list) or not all(
            isinstance(action, str) for action in actions
        ):
            raise ValueError(f"{plan_path}: resource_changes[{index}].change.actions must be a list of strings")

        if not any(action in ("create", "update") for action in actions):
            continue

        after = change.get("after")
        if not isinstance(after, dict) or "tags" not in after:
            continue

        effective_tags = after["tags_all"] if "tags_all" in after else after["tags"]
        billing_account_id = (
            effective_tags.get("landlord_account_id")
            if isinstance(effective_tags, dict)
            else None
        )
        if isinstance(billing_account_id, str) and billing_account_id.strip():
            continue

        address = resource.get("address")
        if not isinstance(address, str) or not address:
            raise ValueError(f"{plan_path}: resource_changes[{index}].address must be a string")
        if address not in reported_addresses:
            missing_addresses.append(address)
            reported_addresses.add(address)

    for address in missing_addresses:
        print(f"Missing non-blank landlord_account_id tag: {address}")

    return 1 if missing_addresses else 0


if __name__ == "__main__":
    sys.exit(check_plan(sys.argv[1]))
