from fastapi.testclient import TestClient
from app import app, get_db
from database import TestSessionLocal

import pytest
from models import GeneratorTelemetry


def override_get_db():
    db = TestSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db

client = TestClient(app)


@pytest.fixture(autouse=True)
def clean_test_database():
    db = TestSessionLocal()

    db.query(GeneratorTelemetry).delete()
    db.commit()

    yield

    db.query(GeneratorTelemetry).delete()
    db.commit()
    db.close()


def test_health_check():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {
        "status": "healthy",
        "service": "Generator Anomaly Detection API"
    }

def test_statistics():
    response = client.get("/statistics")

    assert response.status_code == 200

    data = response.json()

    assert "total_records" in data
    assert "normal_records" in data
    assert "anomaly_records" in data
    assert "anomaly_percentage" in data



def test_predict():
    payload = {
        "device_id": "GEN-TEST-001",
        "timestamp": "2026-12-22T10:00:00+01:00",
        "oil_pressure": 43,
        "coolant_temperature": 77,
        "v_l1_n": 235,
        "v_l2_n": 235,
        "v_l3_n": 234,
        "i_l1": 147,
        "i_l2": 139,
        "i_l3": 147,
        "p1": 27,
        "p2": 25,
        "p3": 26
    }

    response = client.post("/predict", json=payload)

    assert response.status_code == 200

    data = response.json()

    assert data["device_id"] == "GEN-TEST-001"
    assert data["prediction"] in [1, -1]
    assert data["result"] in ["Normal", "Anomaly"]
    assert "anomaly_score" in data
    assert "alert" in data



def test_predict_invalid_voltage():
    payload = {
        "device_id": "GEN-TEST-002",
        "timestamp": "2026-12-22T10:00:00+01:00",
        "oil_pressure": 43,
        "coolant_temperature": 77,
        "v_l1_n": -235,
        "v_l2_n": 235,
        "v_l3_n": 234,
        "i_l1": 147,
        "i_l2": 139,
        "i_l3": 147,
        "p1": 27,
        "p2": 25,
        "p3": 26
    }

    response = client.post("/predict", json=payload)

    assert response.status_code == 422


def test_history():
    response = client.get("/history")

    assert response.status_code == 200

    data = response.json()

    assert isinstance(data, list)



def test_devices():
    response = client.get("/devices")

    assert response.status_code == 200

    data = response.json()

    assert isinstance(data, list)

    if data:
        assert "device_id" in data[0]
        assert "total_records" in data[0]
        assert "normal_records" in data[0]
        assert "anomaly_records" in data[0]

def test_statistics_by_device():

    # First, insert a telemetry record for this device
    payload = {
        "device_id": "GEN-TEST-001",
        "timestamp": "2026-12-22T10:00:00+01:00",
        "oil_pressure": 43,
        "coolant_temperature": 77,
        "v_l1_n": 235,
        "v_l2_n": 235,
        "v_l3_n": 234,
        "i_l1": 147,
        "i_l2": 139,
        "i_l3": 147,
        "p1": 27,
        "p2": 25,
        "p3": 26
    }

    prediction_response = client.post("/predict", json=payload)

    assert prediction_response.status_code == 200

    # Now request statistics for that device
    response = client.get(
        "/statistics",
        params={"device_id": "GEN-TEST-001"}
    )

    assert response.status_code == 200

    data = response.json()

    assert data["device_id"] == "GEN-TEST-001"
    assert data["total_records"] == 1
    assert data["normal_records"] + data["anomaly_records"] == 1