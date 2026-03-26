from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.services.agent_service import AgentService
from app.agents.research_agent import ResearchAgent

router = APIRouter()
service = AgentService()

# Phase 1 endpoint (keep it)
@router.post("/run-test-agent")
def run_test_agent(input_data: dict, db: Session = Depends(get_db)):
    return service.run_test_agent(db, input_data)


# Phase 2 endpoint (NEW)
@router.post("/research")
def run_research(input_data: dict):
    agent = ResearchAgent()
    return agent.run(input_data)