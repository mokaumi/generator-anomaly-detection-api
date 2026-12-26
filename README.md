# Generator Anomaly Detection API

An IoT and Machine Learning application for detecting unusual operating patterns in generator telemetry data, exposing predictions through a REST API, and storing monitoring records in PostgreSQL.

## 1. Project Overview

Generator monitoring systems collect telemetry from electrical and mechanical components, including voltage, current, power, oil pressure and coolant temperature.

Unusual readings can indicate abnormal operating conditions that require further investigation.

This project demonstrates how machine learning can be integrated into an IoT backend system to identify unusual generator operating patterns.

The application uses an Isolation Forest model to classify incoming generator telemetry as either:

- **Normal (1):** The observation is considered consistent with learned operating patterns.
- **Anomaly (-1):** The observation differs from learned operating patterns and may require investigation.

Predictions and associated telemetry are stored in PostgreSQL for historical retrieval and analysis.

## 2. Live Deployment

The Generator Anomaly Detection API is publicly deployed on Render and uses Neon PostgreSQL for cloud database persistence.

- **Live API:** <https://generator-anomaly-detection-api.onrender.com/>
- **Interactive API Documentation:** <https://generator-anomaly-detection-api.onrender.com/docs>
- **API Health Check:** <https://generator-anomaly-detection-api.onrender.com/health>

The deployed application supports generator telemetry prediction, historical record retrieval, device-level summaries and anomaly statistics.

**Deployment stack:** Render, Neon PostgreSQL, FastAPI and Docker.

## 3. System Architecture

The following diagram illustrates the application's telemetry processing, anomaly detection and database persistence workflow.

![System Architecture](screenshots/architecture.png)

## 4. Technologies Used

| Category | Technology |
| --- | --- |
| Programming language | Python 3.10 |
| Machine Learning | Scikit-learn |
| Algorithm | Isolation Forest |
| Data processing | Pandas, NumPy |
| API framework | FastAPI |
| Data validation | Pydantic |
| Database | PostgreSQL 17 |
| ORM | SQLAlchemy |
| Model serialization | Joblib |
| Containerization | Docker, Docker Compose |
| Testing | Pytest, HTTPX |

## 5. API Demonstration

### API Documentation

![API Documentation](screenshots/api-documentation.png)

### Anomaly Detection Prediction

![Prediction Response](screenshots/prediction-response.png)

### PostgreSQL Database Persistence

![Database Records](screenshots/database-records.png)

## 6. Machine Learning Model

### Algorithm

The project uses the Isolation Forest algorithm, an unsupervised machine learning technique for identifying unusual observations.

The baseline model was configured with:

- Number of estimators: 100
- Contamination: 0.05
- Random state: 42

### Model Features

The model uses 11 generator operating features:

1. Oil Pressure
2. Coolant Temperature
3. V L1 N
4. V L2 N
5. V L3 N
6. I L1
7. I L2
8. I L3
9. P1
10. P2
11. P3

### Model Development

The model was developed using generator telemetry records classified as running.

A chronological holdout approach was used:

- Training period: October 23–30, 2026.
- Testing period: November 1–2, 2026.

The trained model and feature list were serialized using Joblib and integrated into the FastAPI application.

### Important Model Limitation

The project currently uses unsupervised anomaly detection without confirmed generator fault labels.

Therefore, an anomaly prediction represents an unusual operating pattern, not a confirmed mechanical or electrical fault.

Further validation using verified fault events and expert assessment is required before operational fault-detection claims can be made.

## 7. API Endpoints

The application exposes the following REST endpoints:

| Method | Endpoint | Description |
| --- | --- | --- |
| GET | `/` | API welcome message |
| GET | `/health` | API health status |
| POST | `/predict` | Predict generator operating anomaly |
| GET | `/history` | Retrieve historical telemetry |
| GET | `/statistics` | Retrieve overall or device-level statistics |
| GET | `/devices` | Retrieve device-level summaries |

Interactive API documentation is available at:

`http://localhost:8000/docs`

### Prediction Example

**POST `/predict`**

Request:

```json
{
  "device_id": "GEN-DOCKER-002",
  "timestamp": "2026-12-26T08:00:00+01:00",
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
```

Example response:

```json
{
  "id": 10,
  "device_id": "GEN-DOCKER-002",
  "prediction": 1,
  "result": "Normal",
  "alert": "No unusual operating pattern detected.",
  "anomaly_score": 0.127938,
  "database_status": "Saved successfully"
}
```

The actual response also includes the timestamp.

### Historical Records

**GET `/history`**

Supports filtering by:

- Device ID
- Classification result
- Start date
- End date
- Pagination using `limit` and `skip`

Example:

`/history?device_id=GEN-IHS-001&result=Anomaly&limit=10&skip=0`

### Device Statistics

**GET `/devices`**

Returns device-level summaries, including:

- Total records
- Normal records
- Anomaly records

## 8. Database Design

PostgreSQL stores generator telemetry and corresponding machine learning predictions.

The main table is:

`generator_telemetry`

It stores:

- Device ID
- Timestamp
- Generator operating measurements
- Model prediction
- Classification result
- Anomaly score
- Alert message

SQLAlchemy is used to interact with the database.

## 9. Project Structure

```text
├── screenshots/
│   ├── api-documentation.png
│   ├── architecture.png
│   ├── database-records.png
│   └── prediction-response.png
│
├── app.py
├── database.py
├── models.py
│
├── generator_model.pkl
├── generator_features.pkl
│
├── Dockerfile
├── docker-compose.yml
├── .dockerignore
├── .gitignore
│
├── requirements.txt
├── requirements-dev.txt
│
├── test_app.py
├── test_db.py
├── create_tables.py
├── create_test_tables.py
│
└── README.md
```

Note: The virtual environment and `.env` file should not be committed to GitHub.

## 10. Installation and Setup

### Prerequisites

- Python 3.10
- Docker Desktop
- Git

### Clone the repository

```bash
git clone https://github.com/mokaumi/generator-anomaly-detection-api.git
cd generator-anomaly-detection-api
```

### Create a virtual environment

```bash
python -m venv venv
```

Activate it on Windows:

```powershell
venv\Scripts\Activate.ps1
```

### Install dependencies

```bash
pip install -r requirements-dev.txt
```

### Configure environment variables

Create a `.env` file:

```env
POSTGRES_PASSWORD=YOUR_DATABASE_PASSWORD

DATABASE_URL=postgresql+psycopg://generator_user:YOUR_DATABASE_PASSWORD@localhost:5432/generator_monitoring

TEST_DATABASE_URL=postgresql+psycopg://generator_user:YOUR_DATABASE_PASSWORD@localhost:5432/generator_test
```

Use your own database credentials. URL-encode special characters in database URLs where necessary.

### Start the application using Docker

```bash
docker compose build
docker compose up -d
```

Check the containers:

```bash
docker compose ps
```

Open the API documentation:

`http://localhost:8000/docs`

## 11. Testing

Automated tests were implemented using Pytest.

Run:

```bash
pytest -v
```

Latest test result:

**8 passed, 0 failed.**

The tests cover:

- API health check
- Prediction endpoint
- Invalid input validation
- Database connection
- Historical records
- Device summaries
- Overall statistics
- Device-specific statistics

The application was also manually tested through Swagger UI, including successful prediction storage and retrieval from PostgreSQL.

## 12. Future Improvements

Potential improvements include:

- Integration with live generator telemetry streams.
- Model monitoring and retraining.
- Validation using confirmed generator fault events.
- More advanced anomaly analysis and alert management.
- Authentication and authorization.
- Production deployment and monitoring.
- Automated API and database health checks.
- Dashboard visualization of generator operating patterns.

## 13. Project Objective

This project demonstrates practical integration of machine learning into an IoT backend application.

It combines telemetry processing, anomaly detection, API development, database persistence, containerization and automated testing in one deployable application.

**Author:** [Modu Kaumi]

**Project:** Generator Anomaly Detection API

**Technologies:** Python | FastAPI | Scikit-learn | PostgreSQL | Docker | SQLAlchemy
