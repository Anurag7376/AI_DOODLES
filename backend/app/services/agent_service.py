import json
import uuid
from sqlalchemy.orm import Session
from app.db.models import AgentRun
from app.agents.test_agent import TestAgent

class AgentService:

    def run_test_agent(self, db: Session, input_data: dict):
        agent = TestAgent()
        run_id = str(uuid.uuid4())

        output = agent.run(input_data)

        db_entry = AgentRun(
            run_id=run_id,
            agent_name="test_agent",
            input_data=json.dumps(input_data),
            output_data=json.dumps(output),
            confidence=output["confidence"],
            status=output["status"],
            sources=json.dumps(output["sources"])
        )

        db.add(db_entry)
        db.commit()

        return {
            "run_id": run_id,
            **output
        }