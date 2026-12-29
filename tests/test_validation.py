import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent

sys.path.insert(0, str(PROJECT_ROOT / "src"))

from validate import (
    is_valid_timestamp,
    validate_record,
    validate_dataset,
)

def test_valid_timestamp():
    assert is_valid_timestamp("2026-01-15T10:30:00Z"
    )

def test_invalid_timestamp():
    assert not is_valid_timestamp("invalid-date")

def test_valid_record():

    record = {
        "eventTime": "2026-01-15T10:30:00Z",
        "eventName": " ListBuckets",
        "eventSource": "s3.amazonaws.com"
    }

    is_valid, errors = validate_record(record)

    assert is_valid
    assert errors == []

def test_missing_event_name():

    record = {
        "eventTime": "2026-01-15T10:30:00Z",
        "eventSource": "s3.amazonaws.com"
    }

    is_valid, errors = validate_record(record)

    assert not is_valid
    assert "Missing or invalid eventName" in errors

def test_duplicate_event_id():

    record = {
            "eventTime": "2026-01-15T10:30:00Z",
            "eventName": "ListBuckets",
            "eventSource": "s3.amazonaws.com",
            "eventID": "example-123"
        }

    print(f"Record type: {type(record)}")

    duplicate_record = record.copy()

    valid, rejected = validate_dataset([
        record,
        duplicate_record
    ])

    assert len(valid) == 1
    assert len(rejected) == 1