# Project Case Study: Generator Anomaly Detection API

## 1. Project Summary

**Generator Anomaly Detection API** is an end-to-end IoT and Machine Learning application designed to identify unusual operating patterns in generator telemetry data.

The project combines machine learning, REST API development, relational database management and cloud deployment to demonstrate how an ML model can be integrated into an IoT backend system.

The application accepts generator telemetry, evaluates operating measurements using an Isolation Forest model, generates anomaly predictions and stores the results in PostgreSQL.

**Live Application:** <https://generator-anomaly-detection-api.onrender.com/>

**API Documentation:** <https://generator-anomaly-detection-api.onrender.com/docs>

**Source Code:** <https://github.com/mokaumi/generator-anomaly-detection-api>

## 2. Problem Statement

Generator monitoring systems collect operational measurements such as:

- Oil pressure
- Coolant temperature
- Three-phase voltage
- Three-phase current
- Phase active power

Unusual combinations of these measurements may indicate abnormal operating conditions that deserve further investigation.

The objective was to develop a backend application capable of analysing incoming generator telemetry and identifying observations that differ from learned operating patterns.

## 3. Dataset and Preparation

The project used generator telemetry records containing electrical and mechanical operating measurements.

The dataset initially contained approximately 1,000 records.

Data preparation involved:

- Inspecting missing values.
- Identifying duplicate records.
- Investigating inconsistent generator readings.
- Selecting relevant operating measurements.
- Separating running generator observations for model development.
- Preparing the final feature matrix.

The model uses 11 operating features:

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

## 4. Machine Learning Approach

The project uses the Isolation Forest algorithm from Scikit-learn.

Isolation Forest is an unsupervised learning algorithm that identifies observations that are relatively unusual compared with the learned data distribution.

### Model configuration

| Parameter | Value |
| --- | --- |
| Algorithm | Isolation Forest |
| Number of estimators | 100 |
| Contamination | 0.05 |
| Random state | 42 |

A chronological holdout approach was used during model development:

- Training period: October 23–30, 2026.
- Testing period: November 1–2, 2026.

The trained model and feature list were serialized using Joblib and integrated into the API.

**Important limitation:** The dataset does not contain confirmed generator fault labels. Therefore, an anomaly prediction indicates an unusual operating pattern, not a confirmed mechanical or electrical fault. Further validation against verified fault events is required.

## 5. Backend Architecture and Implementation

The application was developed using FastAPI and SQLAlchemy.

The processing workflow is:

1. A client submits generator telemetry through the REST API.
2. Pydantic validates the incoming measurements.
3. The application prepares the input features in the model's expected order.
4. The Isolation Forest model generates a prediction and anomaly score.
5. The application classifies the observation as Normal or Anomaly.
6. SQLAlchemy persists the telemetry and prediction results in PostgreSQL.
7. The API returns the prediction and database status to the client.

### API endpoints

| Method | Endpoint | Purpose |
| --- | --- | --- |
| GET | `/` | API welcome message |
| GET | `/health` | API health status |
| POST | `/predict` | Generate anomaly predictions |
| GET | `/history` | Retrieve historical telemetry |
| GET | `/statistics` | Retrieve anomaly statistics |
| GET | `/devices` | Retrieve device-level summaries |

## 6. Database Engineering

PostgreSQL was used to store incoming telemetry and associated machine learning predictions.

SQLAlchemy provides the Object Relational Mapping layer between the FastAPI application and PostgreSQL.

The main database table is:

`generator_telemetry`

Stored information includes:

- Device identification
- Timestamp
- Generator operating measurements
- Prediction result
- Anomaly classification
- Anomaly score
- Alert message

Neon PostgreSQL provides the cloud database infrastructure used by the deployed application.

## 7. Containerization and Cloud Deployment

Docker was used to package the application and its dependencies.

Docker Compose supports local development with PostgreSQL.

The application was deployed using:

| Component | Platform |
| --- | --- |
| Source code | GitHub |
| API hosting | Render |
| Database hosting | Neon PostgreSQL |
| Containerization | Docker |

### Live deployment

- API: <https://generator-anomaly-detection-api.onrender.com/>
- Swagger documentation: <https://generator-anomaly-detection-api.onrender.com/docs>
- Health endpoint: <https://generator-anomaly-detection-api.onrender.com/health>

The deployed application was tested through its public Swagger interface, including successful prediction submission and retrieval of stored telemetry from Neon PostgreSQL.

## 8. Testing and Verification

Automated tests were implemented using Pytest and HTTPX.

The local test suite achieved:

**8 passed, 0 failed.**

Testing covered:

- API health checks
- Prediction generation
- Invalid input validation
- Database connectivity
- Historical telemetry retrieval
- Device summaries
- Overall statistics
- Device-specific statistics

The live deployment was also manually verified through Swagger UI.

Successful cloud prediction requests were confirmed in the Neon PostgreSQL database.

## 9. Engineering Skills Demonstrated

This project demonstrates practical experience in:

- Python backend development
- REST API design and implementation
- Machine learning integration
- Unsupervised anomaly detection
- Data preprocessing and feature engineering
- PostgreSQL database management
- SQLAlchemy ORM
- Docker and Docker Compose
- Cloud deployment
- API testing and debugging
- Git and GitHub version control

## 10. Future Development

Potential improvements include:

- Integration with live IoT telemetry streams.
- Real-time monitoring and alert delivery.
- Model monitoring and retraining.
- Validation using confirmed generator fault events.
- Authentication and access control.
- Improved database and API health monitoring.
- Dashboard visualisation of generator operating conditions.

## 11. Conclusion

The Generator Anomaly Detection API demonstrates the integration of machine learning into a deployable IoT backend application.

The project brings together telemetry processing, anomaly detection, API engineering, database persistence, automated testing, containerization and cloud deployment.

It provides a foundation for developing more advanced generator monitoring and predictive maintenance solutions.
