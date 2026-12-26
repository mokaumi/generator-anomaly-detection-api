
import joblib
import pandas as pd

from fastapi import FastAPI, Depends, HTTPException, Query
from pydantic import BaseModel, Field
from datetime import datetime
from database import SessionLocal
from models import GeneratorTelemetry as GeneratorTelemetryDB
from sqlalchemy.orm import Session
from typing import Literal
from datetime import datetime, timedelta
from sqlalchemy import func, case


# 1. Create FastAPI application
app = FastAPI(
    title="Generator Anomaly Detection API",
    description="API for detecting unusual generator telemetry.",
    version="1.0.0"
)


# 2. Load trained model and feature configuration
model = joblib.load("generator_model.pkl")
features = joblib.load("generator_features.pkl")


# 3. Define incoming telemetry structure
class GeneratorTelemetryInput(BaseModel):
    device_id: str = Field(min_length=1)
    timestamp: datetime

    oil_pressure: float = Field(ge=0)
    coolant_temperature: float = Field(ge=0)

    v_l1_n: float = Field(gt=0)
    v_l2_n: float = Field(gt=0)
    v_l3_n: float = Field(gt=0)

    i_l1: float = Field(ge=0)
    i_l2: float = Field(ge=0)
    i_l3: float = Field(ge=0)

    p1: float = Field(ge=0)
    p2: float = Field(ge=0)
    p3: float = Field(ge=0)


# 4. Database session dependency
def get_db():
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()


# 5. API home endpoint
@app.get("/")
def home():
    return {
        "message": "Generator Anomaly Detection API is running"
    }


# 6. Prediction endpoint
@app.post("/predict")
def predict(
    data: GeneratorTelemetryInput,
    db: Session = Depends(get_db)
):

    input_data = {
        "Oil Pressure": data.oil_pressure,
        "Coolant Temperature": data.coolant_temperature,
        "V L1 N": data.v_l1_n,
        "V L2 N": data.v_l2_n,
        "V L3 N": data.v_l3_n,
        "I L1": data.i_l1,
        "I L2": data.i_l2,
        "I L3": data.i_l3,
        "P1": data.p1,
        "P2": data.p2,
        "P3": data.p3
    }

    input_df = pd.DataFrame(
        [[input_data[feature] for feature in features]],
        columns=features
    )

    # Generate ML prediction
    prediction = int(model.predict(input_df)[0])
    anomaly_score = float(model.decision_function(input_df)[0])

    if prediction == -1:
        result = "Anomaly"
        alert = "Unusual generator operating pattern detected. Inspect the readings."
    else:
        result = "Normal"
        alert = "No unusual operating pattern detected."

    # Create database record
    new_record = GeneratorTelemetryDB(
        device_id=data.device_id,
        timestamp=data.timestamp,
        oil_pressure=data.oil_pressure,
        coolant_temperature=data.coolant_temperature,
        v_l1_n=data.v_l1_n,
        v_l2_n=data.v_l2_n,
        v_l3_n=data.v_l3_n,
        i_l1=data.i_l1,
        i_l2=data.i_l2,
        i_l3=data.i_l3,
        p1=data.p1,
        p2=data.p2,
        p3=data.p3,
        prediction=prediction,
        result=result,
        anomaly_score=anomaly_score,
        alert=alert
    )

    # Save record to PostgreSQL
    try:
        db.add(new_record)
        db.commit()
        db.refresh(new_record)

    except Exception as e:
        db.rollback()
        print(f"Database save error: {repr(e)}")
        raise HTTPException(
            status_code=500,
            detail="Failed to save telemetry to database."
        )


    return {
            "id": new_record.id,
            "device_id": data.device_id,
            "timestamp": data.timestamp.isoformat(),
            "prediction": prediction,
            "result": result,
            "alert": alert,
            "anomaly_score": round(anomaly_score, 6),
            "database_status": "Saved successfully"
        }




@app.get("/history")
def get_history(
    device_id: str = None,
    limit: int = Query(default=10, ge=1, le=100),
    skip: int = Query(default=0, ge=0),
    result: Literal["Normal", "Anomaly"] = None,
    start_date: datetime = None,
    end_date: datetime = None,
    db: Session = Depends(get_db)
):
    query = db.query(GeneratorTelemetryDB)
    
    
    if start_date and end_date and start_date > end_date:
        raise HTTPException(
            status_code=400,
            detail="start_date cannot be later than end_date"
        )
    

    # Filter by generator device ID
    if device_id:
        query = query.filter(
            GeneratorTelemetryDB.device_id == device_id
        )
    if result:
        query = query.filter(
            GeneratorTelemetryDB.result == result
        )
        
        
        
    if start_date:
        query = query.filter(
            GeneratorTelemetryDB.timestamp >= start_date
        )

    if end_date:
        query = query.filter(
            GeneratorTelemetryDB.timestamp < end_date + timedelta(days=1)
        )

    
    

    # Sort newest records first
    query = query.order_by(
        GeneratorTelemetryDB.id.desc()
    )

    # Apply pagination
    records = query.offset(skip).limit(limit).all()

    return [
        {
            "id": record.id,
            "device_id": record.device_id,
            "timestamp": record.timestamp.isoformat(),
            "oil_pressure": record.oil_pressure,
            "coolant_temperature": record.coolant_temperature,
            "prediction": record.prediction,
            "result": record.result,
            "anomaly_score": record.anomaly_score,
            "alert": record.alert
        }
        for record in records
    ]


    

@app.get("/statistics")
def get_statistics(
    device_id: str = None,
    db: Session = Depends(get_db)
):
    
    
    query = db.query(GeneratorTelemetryDB)

    if device_id:
        query = query.filter(
            GeneratorTelemetryDB.device_id == device_id
        )
    
    
    
    total_records = query.count()

    normal_records = query.filter(
        GeneratorTelemetryDB.result == "Normal"
    ).count()

    anomaly_records = query.filter(
        GeneratorTelemetryDB.result == "Anomaly"
    ).count()
    
    anomaly_percentage = (
        anomaly_records / total_records * 100
        if total_records > 0 else 0
    )

    return {
        "device_id": device_id if device_id else "All Devices",
        "total_records": total_records,
        "normal_records": normal_records,
        "anomaly_records": anomaly_records,
        "anomaly_percentage": round(anomaly_percentage, 2),
        
    }
    

@app.get("/devices")
def get_devices(db: Session = Depends(get_db)):

    devices = db.query(
    GeneratorTelemetryDB.device_id,

    func.count(GeneratorTelemetryDB.id).label("total_records"),

    func.sum(
        case(
            (GeneratorTelemetryDB.result == "Normal", 1),
            else_=0
        )
    ).label("normal_records"),

    func.sum(
        case(
            (GeneratorTelemetryDB.result == "Anomaly", 1),
            else_=0
        )
    ).label("anomaly_records")

).group_by(
    GeneratorTelemetryDB.device_id
).all()


    return [
            {
                "device_id": device.device_id,
                "total_records": device.total_records,
                "normal_records": device.normal_records,
                "anomaly_records": device.anomaly_records
            }
            for device in devices
        ]
@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "Generator Anomaly Detection API"
    }