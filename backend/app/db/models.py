from sqlalchemy import Column, Integer, String, Float, Text, DateTime
from datetime import datetime
from .database import Base

class AgentRun(Base):
    __tablename__ = "agent_runs"

    id = Column(Integer, primary_key=True, index=True)
    run_id = Column(String, index=True)
    agent_name = Column(String)
    input_data = Column(Text)
    output_data = Column(Text)
    confidence = Column(Float)
    status = Column(String)
    sources = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)