"""
Write tests here proving:
  1. Happy path: running the check against fixtures/plan.json flags the resources that are
     missing `landlord_account_id` and passes the rest. Work out the right result for every
     entry in the fixture from the rules in scripts/cost_tag_check.py.
  2. Idempotency: running the check twice against the same plan file produces the same
     result both times, with no duplicated output.

Use a test double / your own in-memory plan dict where you don't need a real file on disk —
you don't need to shell out to the real script for every case.
"""
import json
from pathlib import Path

from scripts.cost_tag_check import check_plan


PLAN_PATH = Path(__file__).resolve().parents[1] / "fixtures" / "plan.json"


def test_fixture_flags_only_changed_taggable_resources(capsys):
    result = check_plan(str(PLAN_PATH))

    assert result == 1
    assert capsys.readouterr().out.splitlines() == [
        "Missing non-blank landlord_account_id tag: aws_s3_bucket.listing_media",
        "Missing non-blank landlord_account_id tag: aws_lambda_function.mls_feed_sync",
        "Missing non-blank landlord_account_id tag: aws_s3_bucket.scratch",
    ]


def test_check_plan_is_idempotent_for_the_same_plan(capsys):
    first_result = check_plan(str(PLAN_PATH))
    first_output = capsys.readouterr().out
    second_result = check_plan(str(PLAN_PATH))
    second_output = capsys.readouterr().out

    assert first_result == second_result == 1
    assert first_output == second_output


def test_checks_updates_and_replacements_using_effective_tags(tmp_path, capsys):
    plan = {
        "resource_changes": [
            {
                "address": "aws_lambda_function.updated",
                "change": {
                    "actions": ["update"],
                    "after": {
                        "tags": {"landlord_account_id": "la-001"},
                        "tags_all": {},
                    },
                },
            },
            {
                "address": "aws_lambda_function.replaced",
                "change": {
                    "actions": ["delete", "create"],
                    "after": {"tags": {"landlord_account_id": "  "}},
                },
            },
            {
                "address": "aws_s3_bucket_lifecycle_configuration.archive",
                "change": {"actions": ["create"], "after": {"bucket": "haven"}},
            },
            {
                "address": "aws_lambda_function.deleted",
                "change": {"actions": ["delete"], "after": None},
            },
            {
                "address": "aws_lambda_function.unchanged",
                "change": {"actions": ["no-op"], "after": {"tags": {}}},
            },
        ]
    }
    plan_path = tmp_path / "plan.json"
    plan_path.write_text(json.dumps(plan), encoding="utf-8")

    assert check_plan(str(plan_path)) == 1
    assert capsys.readouterr().out.splitlines() == [
        "Missing non-blank landlord_account_id tag: aws_lambda_function.updated",
        "Missing non-blank landlord_account_id tag: aws_lambda_function.replaced",
    ]


def test_valid_plan_returns_zero_without_output(tmp_path, capsys):
    plan = {
        "resource_changes": [
            {
                "address": "aws_s3_bucket.valid",
                "change": {
                    "actions": ["create"],
                    "after": {
                        "tags": {},
                        "tags_all": {"landlord_account_id": "la-001"},
                    },
                },
            }
        ]
    }
    plan_path = tmp_path / "plan.json"
    plan_path.write_text(json.dumps(plan), encoding="utf-8")

    assert check_plan(str(plan_path)) == 0
    assert capsys.readouterr().out == ""
