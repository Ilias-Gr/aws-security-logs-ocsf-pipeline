from datetime import datetime
from collections import Counter
from email import errors

def is_valid_timestamp(timestamp):
    """
    Check whether a timestamp is in a valid ISO 8601 format.
    """

    if not isinstance(timestamp, str):
        return False

    if not timestamp.strip():
        return False

    try:
        parsed_timestamp = datetime.fromisoformat(timestamp.replace("Z", "+00:00"))

        return parsed_timestamp.tzinfo is not None

    except ValueError:
        return False

def validate_record(record):
    """
    Validate one CloudTrail event.

    Returns:
    --- tuple: (is_valid, errors)
    """

    errors=[]

    if not isinstance(record, dict):
        return False, ["Record is not a dictionary"]

    required_fields = [
        "eventTime",
        "eventName",
        "eventSource"
    ]

    for field in required_fields:

        value = record.get(field)

        if not isinstance(value,str) or not value.strip():
            errors.append(f"Missing or invalid {field}")

    if (
        isinstance(record.get("eventTime"), str)
        and record["eventTime"].strip()
        and not is_valid_timestamp(record["eventTime"])
    ):
        errors.append("Invalid eventTime format")

    return len(errors) == 0, errors

def validate_dataset(records):
    """
    Validate CloudTrail records and seperate
    accepted and rejected records.
    """
    valid_records = []
    rejected_records = []

    seen_event_ids = set()

    for index, record in enumerate(records):

        is_valid, errors = validate_record(record)

        if not is_valid:
            rejected_records.append({
                "record_index": index,
                "errors": errors,
                "record": record
            })

            continue

        event_id = record.get("eventID")

        if event_id is not None:

            if not isinstance(event_id, str) or not event_id.strip():
                rejected_records.append({
                    "record_index": index,
                    "errors": ["Invalid eventID"],
                    "record": record
                })

                continue

            if event_id in seen_event_ids:
                rejected_records.append({
                "record_index": index,
                "errors": ["Duplicate eventID"],
                "record": record
                })
                continue

            seen_event_ids.add(event_id)

        valid_records.append(record)

    return valid_records, rejected_records

    assert len(records) == len(valid_records) + len(rejected_records)

def summarize_rejections(rejected_records):
    """
    Count validation errors by rejection records.
    """

    error_counts = Counter()

    for rejected in rejected_records:

         for error in rejected["errors"]:
            error_counts[error] += 1

    return error_counts