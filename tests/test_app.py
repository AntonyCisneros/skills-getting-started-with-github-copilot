import pytest
from fastapi.testclient import TestClient

import src.app as app_module


@pytest.fixture
def activity_api(monkeypatch):
    test_activities = {
        "Chess Club": {
            "description": "Learn chess",
            "schedule": "Fridays",
            "max_participants": 2,
            "participants": ["existing@mergington.edu"],
        }
    }
    monkeypatch.setattr(app_module, "activities", test_activities)

    with TestClient(app_module.app) as client:
        yield client, test_activities


def test_get_activities_returns_available_activities(activity_api):
    # Arrange
    client, test_activities = activity_api

    # Act
    response = client.get("/activities")

    # Assert
    assert response.status_code == 200
    assert response.json() == test_activities


def test_signup_adds_participant_and_is_reflected_by_get(activity_api):
    # Arrange
    client, test_activities = activity_api
    email = "new@mergington.edu"

    # Act
    signup_response = client.post(
        "/activities/Chess Club/signup",
        params={"email": email},
    )
    activities_response = client.get("/activities")

    # Assert
    assert signup_response.status_code == 200
    assert email in test_activities["Chess Club"]["participants"]
    assert email in activities_response.json()["Chess Club"]["participants"]


def test_signup_rejects_duplicate_participant(activity_api):
    # Arrange
    client, _ = activity_api
    email = "existing@mergington.edu"

    # Act
    response = client.post(
        "/activities/Chess Club/signup",
        params={"email": email},
    )

    # Assert
    assert response.status_code == 400
    assert response.json()["detail"] == "Student already signed up for this activity"


def test_signup_returns_404_for_unknown_activity(activity_api):
    # Arrange
    client, _ = activity_api

    # Act
    response = client.post(
        "/activities/Unknown/signup",
        params={"email": "student@mergington.edu"},
    )

    # Assert
    assert response.status_code == 404
    assert response.json()["detail"] == "Activity not found"


def test_unregister_removes_participant_and_is_reflected_by_get(activity_api):
    # Arrange
    client, test_activities = activity_api
    email = "existing@mergington.edu"

    # Act
    unregister_response = client.delete(
        "/activities/Chess Club/signup",
        params={"email": email},
    )
    activities_response = client.get("/activities")

    # Assert
    assert unregister_response.status_code == 200
    assert email not in test_activities["Chess Club"]["participants"]
    assert email not in activities_response.json()["Chess Club"]["participants"]


def test_unregister_returns_404_for_missing_participant(activity_api):
    # Arrange
    client, _ = activity_api

    # Act
    response = client.delete(
        "/activities/Chess Club/signup",
        params={"email": "missing@mergington.edu"},
    )

    # Assert
    assert response.status_code == 404
    assert response.json()["detail"] == "Student is not signed up for this activity"


def test_unregister_returns_404_for_unknown_activity(activity_api):
    # Arrange
    client, _ = activity_api

    # Act
    response = client.delete(
        "/activities/Unknown/signup",
        params={"email": "student@mergington.edu"},
    )

    # Assert
    assert response.status_code == 404
    assert response.json()["detail"] == "Activity not found"
