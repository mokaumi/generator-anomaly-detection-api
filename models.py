from sqlalchemy import Column, Integer, String, Float, DateTime
from database import Base


class GeneratorTelemetry(Base):

    __tablename__ = "generator_telemetry"

    id = Column(Integer, primary_key=True, index=True)

    device_id = Column(String, nullable=False, index=True)
    timestamp = Column(DateTime(timezone=True), nullable=False)

    oil_pressure = Column(Float, nullable=False)
    coolant_temperature = Column(Float, nullable=False)

    v_l1_n = Column(Float, nullable=False)
    v_l2_n = Column(Float, nullable=False)
    v_l3_n = Column(Float, nullable=False)

    i_l1 = Column(Float, nullable=False)
    i_l2 = Column(Float, nullable=False)
    i_l3 = Column(Float, nullable=False)

    p1 = Column(Float, nullable=False)
    p2 = Column(Float, nullable=False)
    p3 = Column(Float, nullable=False)

    prediction = Column(Integer, nullable=False)
    result = Column(String, nullable=False)
    anomaly_score = Column(Float, nullable=False)
    alert = Column(String, nullable=False)