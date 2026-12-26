from database import test_engine, Base
from models import GeneratorTelemetry

Base.metadata.create_all(bind=test_engine)

print("Test database tables created successfully!")