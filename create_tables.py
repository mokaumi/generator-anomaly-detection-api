from database import engine, Base
from models import GeneratorTelemetry

# Create all tables defined using Base
Base.metadata.create_all(bind=engine)

print("Database tables created successfully!")

