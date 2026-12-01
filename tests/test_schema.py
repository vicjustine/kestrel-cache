"""The request schema is a contract, so it is tested like one.

These tests go through jsonschema, which means they exercise the pinned
dependency set in constraints.txt as much as they exercise the schema.
"""

import json
import pathlib

import pytest
from jsonschema import Draft202012Validator

SCHEMA = json.loads(
    (pathlib.Path(__file__).resolve().parents[1] / "schema" / "request.json").read_text()
)


@pytest.fixture(scope="module")
def validator():
    Draft202012Validator.check_schema(SCHEMA)
    return Draft202012Validator(SCHEMA)


def payload(**kw):
    base = dict(
        vessel="Kestrel",
        berth="B1",
        length_cm=24000,
        draft_cm=1200,
        start_hour=8,
        end_hour=14,
    )
    base.update(kw)
    return base


def test_valid_request_passes(validator):
    assert list(validator.iter_errors(payload())) == []


def test_unknown_field_is_refused(validator):
    errors = list(validator.iter_errors(payload(priority="high")))
    assert any("additionalProperties" in e.validator for e in errors)


def test_bad_berth_code_is_refused(validator):
    errors = list(validator.iter_errors(payload(berth="C9")))
    assert any(e.validator == "pattern" for e in errors)


def test_zero_length_is_refused(validator):
    errors = list(validator.iter_errors(payload(length_cm=0)))
    assert any(e.validator == "exclusiveMinimum" for e in errors)


def test_hour_out_of_range_is_refused(validator):
    errors = list(validator.iter_errors(payload(end_hour=25)))
    assert any(e.validator == "maximum" for e in errors)
