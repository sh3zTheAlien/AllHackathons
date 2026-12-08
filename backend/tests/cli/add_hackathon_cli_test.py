# TESTING ADD HACKATHON CLI | COMMAND: add-hackathon
# Refferece for CLI Runner: https://click.palletsprojects.com/en/stable/testing/

from datetime import datetime
import time

import pytest
from click.testing import CliRunner

from cli import add_hackathon
from database import (db, Hackathon, MAX_NAME_CHARACTERS, MAX_URL_CHARACTERS,
                      MAX_DESCRIPTION_CHARACTERS, MAX_LOCATION_CHARACTERS,
                      MAX_ORGANIZER_CHARACTERS, MAX_PRIZE_DETAILS_CHARACTERS,
                      MAX_TAGS_CHARACTERS)

TIME_SLEEP_DURATION = 1

base_payload = {
    "name": "Hackathon1",
    "url": "hack1.com",
    "description": "A beginner-friendly hackathon",
    "location": "Athens",
    "organizer": "Tech Club",
    "tags": "AI,Python",
    "status": "published",
    "mode": "hybrid",
}


@pytest.fixture()
def runner():
    return CliRunner()


def build_cli_arguments(payload):
    """Turn a payload dict into the equivalent `add-hackathon` CLI arguments."""
    arguments = []
    for key, value in payload.items():
        if value is None:
            continue
        if isinstance(value, bool):
            value = str(value).lower()
        arguments.extend([f"--{key}", str(value)])
    return arguments


def invoke_add_hackathon(runner, payload):
    return runner.invoke(add_hackathon, build_cli_arguments(payload))


def get_hackathon_from_db(hackathon_id=1):
    return db.session.get(Hackathon, hackathon_id)


def assert_hackathon_created(runner, payload, test_contains_time=False):
    if test_contains_time:
        before_post = datetime.now().replace(microsecond=0)
        time.sleep(TIME_SLEEP_DURATION)  # Sleep for 1 second to ensure a time difference
        result = invoke_add_hackathon(runner, payload)
        time.sleep(TIME_SLEEP_DURATION)
        after_post = datetime.now().replace(microsecond=0)
    else:
        result = invoke_add_hackathon(runner, payload)

    assert result.exit_code == 0
    assert f"Hackathon '{payload.get('name')}' created successfully." in result.output

    hackathon = get_hackathon_from_db(1)

    assert hackathon is not None
    hackathon_data = hackathon.to_dict()

    assert hackathon_data["name"] == payload.get("name")
    assert hackathon_data["url"] == payload.get("url")

    if test_contains_time:
        submittedAt_value = datetime.fromisoformat(hackathon_data["submittedAt"])
        updatedAt_value = datetime.fromisoformat(hackathon_data["updatedAt"])
        assert before_post <= submittedAt_value <= after_post
        assert before_post <= updatedAt_value <= after_post

    if "interestCount" in payload:
        assert hackathon_data["interestCount"] == 0

    for field in ["description", "location", "organizer", "tags", "status", "mode", "hasPrize", "prizeDetails", "startDate", "endDate"]:
        expected_value = payload.get(field)

        if (field == "status") and (payload.get("status") is None): #in case payloads' status is None, then we have to make sure that the defult value is 'pending'
            expected_value = "pending"

        if field in ["startDate", "endDate"] and expected_value is not None:
            expected_value = expected_value.replace(" ", "T")

        if (field == "hasPrize") and (type(expected_value) == str):
            assert type(hackathon_data[field]) == bool #we are making sure that the hasPrize value is converted to boolean type when it is a string
            assert str(hackathon_data[field]).lower() == expected_value #payload.get(field) is only going to be "false" or "true" in our test cases
        else:
            assert hackathon_data[field] == expected_value


def assert_hackathon_not_created(runner, payload, error_message):
    result = invoke_add_hackathon(runner, payload)

    assert result.exit_code == 0
    assert f"Error: {error_message}" in result.output

    hackathon = get_hackathon_from_db(1)

    assert hackathon is None


def test_add_hackathon_name_and_without_url_empty_strings(app, runner):
    with app.app_context():
        from main import db
        db.create_all()

    payload = {
        "name": "",
        "url": "",
    }

    assert_hackathon_not_created(runner, payload, "name and url are required")


def test_add_hackathon_with_name_and_url_none(app, runner):
    with app.app_context():
        from main import db
        db.create_all()

    payload = {
        "name": None,
        "url": None,
    }

    assert_hackathon_not_created(runner, payload, "name and url are required")


def test_add_hackathon_without_name_and_with_url(app, runner):
    with app.app_context():
        from main import db
        db.create_all()

    payload = {
        "name": None,
        "url": "hack1.com",
    }

    assert_hackathon_not_created(runner, payload, "name and url are required")


def test_add_hackathon_with_name_and_without_url(app, runner):
    with app.app_context():
        from main import db
        db.create_all()

    payload = {
        "name": "Hackathon1",
        "url": None,
    }

    assert_hackathon_not_created(runner, payload, "name and url are required")


def test_add_hackathon_with_name_and_url(app, runner):
    with app.app_context():
        from main import db
        db.create_all()

    payload = {
        "name": "Hackathon1",
        "url": "hack1.com",
    }

    assert_hackathon_created(runner, payload)


def test_add_hackathon_with_name_oversized(app, runner):
    with app.app_context():
        from main import db
        db.create_all()

    payload = {**base_payload, "name": "a" * (MAX_NAME_CHARACTERS + 4)}
    assert_hackathon_not_created(runner, payload, f"name must contain {MAX_NAME_CHARACTERS} characters or less.")


def test_add_hackathon_with_url_oversized(app, runner):
    with app.app_context():
        from main import db
        db.create_all()

    payload = {**base_payload, "url": "a" * (MAX_URL_CHARACTERS + 4)}
    assert_hackathon_not_created(runner, payload, f"url must contain {MAX_URL_CHARACTERS} characters or less.")


def test_add_hackathon_with_description(app, runner):
    with app.app_context():
        from main import db
        db.create_all()

    payload = {**base_payload, "description": "A beginner-friendly hackathon"}
    assert_hackathon_created(runner, payload)


def test_add_hackathon_with_description_oversized(app, runner):
    with app.app_context():
        from main import db
        db.create_all()

    payload = {**base_payload, "description": "a" * (MAX_DESCRIPTION_CHARACTERS + 4)}
    assert_hackathon_not_created(runner, payload, f"description must contain {MAX_DESCRIPTION_CHARACTERS} characters or less.")


def test_add_hackathon_with_location(app, runner):
    with app.app_context():
        from main import db
        db.create_all()

    payload = {**base_payload, "location": "Athens"}
    assert_hackathon_created(runner, payload)


def test_add_hackathon_with_location_oversized(app, runner):
    with app.app_context():
        from main import db
        db.create_all()

    payload = {**base_payload, "location": "a" * (MAX_LOCATION_CHARACTERS + 4)}

    assert_hackathon_not_created(runner, payload, f"location must contain {MAX_LOCATION_CHARACTERS} characters or less.")


def test_add_hackathon_with_organizer(app, runner):
    with app.app_context():
        from main import db
        db.create_all()

    payload = {**base_payload, "organizer": "Tech Club"}

    assert_hackathon_created(runner, payload)


def test_add_hackathon_with_organizer_oversized(app, runner):
    with app.app_context():
        from main import db
        db.create_all()

    payload = {**base_payload, "organizer": "a" * (MAX_ORGANIZER_CHARACTERS + 4)}

    assert_hackathon_not_created(runner, payload, f"organizer must contain {MAX_ORGANIZER_CHARACTERS} characters or less.")


def test_add_hackathon_with_tags(app, runner):
    with app.app_context():
        from main import db
        db.create_all()

    payload = {**base_payload, "tags": "AI,Python"}

    assert_hackathon_created(runner, payload)


def test_add_hackathon_with_tags_oversized(app, runner):
    with app.app_context():
        from main import db
        db.create_all()

    payload = {**base_payload, "tags": "a" * (MAX_TAGS_CHARACTERS + 4)}

    assert_hackathon_not_created(runner, payload, f"tags must contain {MAX_TAGS_CHARACTERS} characters or less.")


def test_add_hackathon_with_description_and_location(app, runner):
    with app.app_context():
        from main import db
        db.create_all()

    payload = {**base_payload, "description": "A beginner-friendly hackathon", "location": "Athens"}

    assert_hackathon_created(runner, payload)


def test_add_hackathon_with_description_and_organizer(app, runner):
    with app.app_context():
        from main import db
        db.create_all()

    payload = {**base_payload, "description": "A beginner-friendly hackathon", "organizer": "Tech Club"}

    assert_hackathon_created(runner, payload)


def test_add_hackathon_with_location_and_tags(app, runner):
    with app.app_context():
        from main import db
        db.create_all()

    payload = {**base_payload, "location": "Athens", "tags": "AI,Python"}

    assert_hackathon_created(runner, payload)


def test_add_hackathon_with_description_location_organizer_and_tags(app, runner):
    with app.app_context():
        from main import db
        db.create_all()

    payload = {
        **base_payload,
        "description": "A beginner-friendly hackathon",
        "location": "Athens",
        "organizer": "Tech Club",
        "tags": "AI,Python",
    }

    assert_hackathon_created(runner, payload)


def test_add_hackathon_startDate_and_endDate_correct(app, runner):
    with app.app_context():
        from main import db
        db.create_all()

    payload = {
        **base_payload,
        "startDate": "2025-08-15 00:01:00",
        "endDate": "2025-08-17 01:00:00",
    }

    assert_hackathon_created(runner, payload)


def test_add_hackathon_startDate_wrong_and_endDate_correct(app, runner):
    with app.app_context():
        from main import db
        db.create_all()

    payload = {
        **base_payload,
        "startDate": "2025/08/15 00:01:00",
        "endDate": "2025-08-17 01:00:00",
    }

    assert_hackathon_not_created(runner, payload, "Wrong date format")


def test_add_hackathon_startDate_correct_and_endDate_wrong(app, runner):
    with app.app_context():
        from main import db
        db.create_all()

    payload = {
        **base_payload,
        "startDate": "2025-08-15 00:01:00",
        "endDate": "2025/08/17 01:00:00",
    }

    assert_hackathon_not_created(runner, payload, "Wrong date format")


def test_add_hackathon_startDate_and_endDate_wrong(app, runner):
    with app.app_context():
        from main import db
        db.create_all()

    payload = {
        **base_payload,
        "startDate": "abc",
        "endDate": "2025/08/17 01:00:00",
    }

    assert_hackathon_not_created(runner, payload, "Wrong date format")


def test_add_hackathon_startDate_none_and_endDate_correct(app, runner):
    with app.app_context():
        from main import db
        db.create_all()

    payload = {
        **base_payload,
        "startDate": None,
        "endDate": "2025-08-17 01:00:00",
    }

    assert_hackathon_created(runner, payload)


def test_add_hackathon_startDate_correct_and_endDate_none(app, runner):
    with app.app_context():
        from main import db
        db.create_all()

    payload = {
        **base_payload,
        "startDate": "2025-08-15 00:01:00",
        "endDate": None,
    }

    assert_hackathon_created(runner, payload)


def test_add_hackathon_endDate_before_startDate(app, runner):
    with app.app_context():
        from main import db
        db.create_all()

    payload = {
        **base_payload,
        "startDate": "2025-08-17 01:00:00",
        "endDate": "2025-08-15 00:01:00",
    }

    assert_hackathon_not_created(runner, payload, "startDate cannot be greater than endDate")


def test_add_hackathon_interestCount_ignored_when_provided_positive(app, runner):
    with app.app_context():
        from main import db
        db.create_all()

    payload = {**base_payload, "interestCount": 10}

    assert_hackathon_created(runner, payload)


def test_add_hackathon_interestCount_ignored_when_provided_negative_int(app, runner):
    with app.app_context():
        from main import db
        db.create_all()

    payload = {**base_payload, "interestCount": -20}

    assert_hackathon_created(runner, payload)


def test_add_hackathon_interestCount_ignored_when_provided_large_int(app, runner):
    with app.app_context():
        from main import db
        db.create_all()

    payload = {**base_payload, "interestCount": 100000000}

    assert_hackathon_created(runner, payload)


def test_add_hackathon_interestCount_ignored_when_provided_string_numeric(app, runner):
    with app.app_context():
        from main import db
        db.create_all()

    payload = {**base_payload, "interestCount": "123"}

    assert_hackathon_created(runner, payload)


def test_add_hackathon_interestCount_ignored_when_provided_string_numeric_negative(app, runner):
    with app.app_context():
        from main import db
        db.create_all()

    payload = {**base_payload, "interestCount": "-20"}

    assert_hackathon_created(runner, payload)


def test_add_hackathon_interestCount_ignored_when_provided_string_numeric_large(app, runner):
    with app.app_context():
        from main import db
        db.create_all()

    payload = {**base_payload, "interestCount": "100000000"}

    assert_hackathon_created(runner, payload)


def test_add_hackathon_interestCount_ignored_when_provided_string_non_numeric(app, runner):
    with app.app_context():
        from main import db
        db.create_all()

    payload = {**base_payload, "interestCount": "abc"}

    assert_hackathon_created(runner, payload)


def test_add_hackathon_interestCount_omitted(app, runner):
    with app.app_context():
        from main import db
        db.create_all()

    payload = {**base_payload,"interestCount": None}

    assert_hackathon_created(runner, payload)


def test_add_hackathon_with_wrong_status(app, runner):
    with app.app_context():
        from main import db
        db.create_all()

    payload = {**base_payload, "status": "wrong status"}

    assert_hackathon_not_created(runner, payload, "Wrong status")


def test_add_hackathon_with_status_draft(app, runner):
    with app.app_context():
        from main import db
        db.create_all()

    payload = {**base_payload, "status": "draft"}

    assert_hackathon_created(runner, payload)


def test_add_hackathon_with_status_pending(app, runner):
    with app.app_context():
        from main import db
        db.create_all()

    payload = {**base_payload, "status": "pending"}

    assert_hackathon_created(runner, payload)


def test_add_hackathon_with_status_published(app, runner):
    with app.app_context():
        from main import db
        db.create_all()

    payload = {**base_payload, "status": "published"}

    assert_hackathon_created(runner, payload)


def test_add_hackathon_with_status_needs_changes(app, runner):
    with app.app_context():
        from main import db
        db.create_all()

    payload = {**base_payload, "status": "needs_changes"}

    assert_hackathon_created(runner, payload)


def test_add_hackathon_hasPrize_true_and_prizeDetails_value(app, runner):
    with app.app_context():
        from main import db
        db.create_all()

    payload = {**base_payload, "hasPrize": True, "prizeDetails": "$500 cash"}

    assert_hackathon_created(runner, payload)


def test_add_hackathon_hasPrize_true_and_prizeDetails_none(app, runner):
    with app.app_context():
        from main import db
        db.create_all()

    payload = {**base_payload, "hasPrize": True, "prizeDetails": None}

    assert_hackathon_created(runner, payload)


def test_add_hackathon_hasPrize_false_and_prizeDetails_none(app, runner):
    with app.app_context():
        from main import db
        db.create_all()

    payload = {**base_payload, "hasPrize": False, "prizeDetails": None}

    assert_hackathon_created(runner, payload)


def test_add_hackathon_hasPrize_false_and_prizeDetails_value(app, runner):
    with app.app_context():
        from main import db
        db.create_all()

    payload = {**base_payload, "hasPrize": False, "prizeDetails": "$500 cash"}

    assert_hackathon_not_created(runner, payload, "prizeDetails cannot contain any value when hasPrize is False")


def test_add_hackathon_hasPrize_none_and_prizeDetails_value(app, runner):
    with app.app_context():
        from main import db
        db.create_all()

    payload = {**base_payload, "hasPrize": None, "prizeDetails": "$500 cash"}

    assert_hackathon_not_created(runner, payload, "prizeDetails cannot contain any value when hasPrize is None")


def test_add_hackathon_hasPrize_none_and_prizeDetails_none(app, runner):
    with app.app_context():
        from main import db
        db.create_all()

    payload = {**base_payload, "hasPrize": None, "prizeDetails": None}

    assert_hackathon_created(runner, payload)


def test_add_hackathon_hasPrize_wrong_string(app, runner):
    with app.app_context():
        from main import db
        db.create_all()

    payload = {**base_payload, "hasPrize": "maybe"}

    assert_hackathon_not_created(runner, payload, "Wrong hasPrize")


def test_add_hackathon_hasPrize_string_false(app, runner):
    with app.app_context():
        from main import db
        db.create_all()

    payload = {**base_payload, "hasPrize": "false"}
    assert_hackathon_created(runner, payload)


def test_add_hackathon_hasPrize_string_true(app, runner):
    with app.app_context():
        from main import db
        db.create_all()

    payload = {**base_payload, "hasPrize": "true"}
    assert_hackathon_created(runner, payload)


def test_add_hackathon_with_prizeDetails_oversized(app, runner):
    with app.app_context():
        from main import db
        db.create_all()

    payload = {**base_payload, "hasPrize": True, "prizeDetails": "a" * (MAX_PRIZE_DETAILS_CHARACTERS + 4)}

    assert_hackathon_not_created(runner, payload, f"prizeDetails must contain {MAX_PRIZE_DETAILS_CHARACTERS} characters or less.")


def test_add_hackathon_with_wrong_mode(app, runner):
    with app.app_context():
        from main import db
        db.create_all()

    payload = {**base_payload, "mode": "wrong mode"}

    assert_hackathon_not_created(runner, payload, "Wrong mode")


def test_add_hackathon_with_mode_in_person(app, runner):
    with app.app_context():
        from main import db
        db.create_all()

    payload = {**base_payload, "mode": "in_person"}

    assert_hackathon_created(runner, payload)


def test_add_hackathon_with_mode_online(app, runner):
    with app.app_context():
        from main import db
        db.create_all()

    payload = {**base_payload, "mode": "online"}

    assert_hackathon_created(runner, payload)


def test_add_hackathon_with_mode_hybrid(app, runner):
    with app.app_context():
        from main import db
        db.create_all()

    payload = {**base_payload, "mode": "hybrid"}

    assert_hackathon_created(runner, payload)


def test_add_hackathon_with_submittedAt_value(app, runner):
    with app.app_context():
        from main import db
        db.create_all()

    payload = {**base_payload, "submittedAt": "2023-10-10 10:00:00"}

    assert_hackathon_created(runner, payload,test_contains_time=True)


def test_add_hackathon_with_submittedAt_none(app, runner):
    with app.app_context():
        from main import db
        db.create_all()

    payload = {**base_payload, "submittedAt": None}

    assert_hackathon_created(runner, payload,test_contains_time=True)


def test_add_hackathon_with_updatedAt_value(app, runner):
    with app.app_context():
        from main import db
        db.create_all()

    payload = {**base_payload, "updatedAt": "2023-10-10 10:00:00"}

    assert_hackathon_created(runner, payload,test_contains_time=True)


def test_add_hackathon_with_updatedAt_none(app, runner):
    with app.app_context():
        from main import db
        db.create_all()

    payload = {**base_payload, "updatedAt": None}

    assert_hackathon_created(runner, payload,test_contains_time=True)


def test_add_hackathon_with_submittedAt_and_updatedAt_value(app, runner):
    with app.app_context():
        from main import db
        db.create_all()

    payload = {**base_payload, "submittedAt": "2023-10-10 10:00:00", "updatedAt": "2023-10-10 12:00:00"}

    assert_hackathon_created(runner, payload,test_contains_time=True)


def test_add_hackathon_with_submittedAt_and_updatedAt_none(app, runner):
    with app.app_context():
        from main import db
        db.create_all()

    payload = {**base_payload, "submittedAt": None, "updatedAt": None}

    assert_hackathon_created(runner, payload,test_contains_time=True)
