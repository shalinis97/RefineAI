"""
Agents API — execute specialist agents and orchestrate multi-agent pipelines.
"""
import time
import logging
from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from models.database import get_db, AgentExecution
from models.schemas import (
    AgentQueryRequest, AgentQueryResponse, OrchestrateRequest, OrchestrateResponse
)
from agents.supervisor_agent import run_agent_query, SupervisorAgent
from services.llm_service import get_llm_service

router = APIRouter(prefix="/api/agents", tags=["agents"])
logger = logging.getLogger(__name__)


def _log_execution(db: Session, agent_name: str, query: str,
                   response: dict, elapsed_ms: int, is_demo: bool):
    """Persist agent execution log to database."""
    try:
        log = AgentExecution(
            agent_name=agent_name,
            query=query,
            response_json=response,
            execution_time_ms=elapsed_ms,
            is_demo_mode=is_demo,
        )
        db.add(log)
        db.commit()
    except Exception as e:
        logger.warning(f"Failed to log agent execution: {e}")


@router.post("/query", response_model=AgentQueryResponse)
def query_agent(
    request: AgentQueryRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
):
    """
    Execute a specific agent with a natural language query.
    Supports: safety, maintenance, energy, compliance, supervisor.
    """
    start = time.time()
    try:
        result = run_agent_query(request.agent_type, request.query, request.context)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Agent query failed: {e}")
        raise HTTPException(status_code=500, detail=f"Agent execution failed: {str(e)}")

    elapsed_ms = int((time.time() - start) * 1000)

    # Handle both direct agent results and supervisor-wrapped results
    if isinstance(result, dict) and "response" in result:
        # Supervisor result
        agent_response = result["response"]
        agent_name = agent_response.get("agent_name", request.agent_type)
        is_demo = agent_response.get("is_demo_mode", True)
        response_obj = AgentQueryResponse(**agent_response)
    else:
        # Direct agent result
        agent_name = result.get("agent_name", request.agent_type)
        is_demo = result.get("is_demo_mode", True)
        response_obj = AgentQueryResponse(**result)

    background_tasks.add_task(
        _log_execution, db, agent_name, request.query,
        response_obj.model_dump(), elapsed_ms, is_demo
    )

    return response_obj


@router.post("/orchestrate", response_model=OrchestrateResponse)
def orchestrate(
    request: OrchestrateRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
):
    """
    Supervisor-driven multi-agent orchestration.
    Automatically routes to the most appropriate specialist agent.
    """
    start = time.time()
    try:
        supervisor = SupervisorAgent()
        result = supervisor.orchestrate(request.query, request.context)
    except Exception as e:
        import traceback
        logger.error(f"Orchestration failed: {e}\n{traceback.format_exc()}")
        raise HTTPException(status_code=500, detail=f"Orchestration failed: {str(e)}")

    elapsed_ms = int((time.time() - start) * 1000)

    agent_response = result.get("response", {})
    if isinstance(agent_response, dict):
        response_obj = AgentQueryResponse(**agent_response)
    else:
        response_obj = agent_response

    background_tasks.add_task(
        _log_execution, db, "supervisor", request.query,
        response_obj.model_dump(), elapsed_ms, response_obj.is_demo_mode
    )

    return OrchestrateResponse(
        routed_to=result.get("routed_to", "unknown"),
        routing_reason=result.get("routing_reason", ""),
        response=response_obj,
    )


@router.get("/status")
def agent_status():
    """Returns current LLM status and whether demo mode is active."""
    llm = get_llm_service()
    return {
        "demo_mode": llm.is_demo_mode,
        "active_provider": llm.active_provider,
        "agents": ["safety", "maintenance", "energy", "compliance"],
        "langgraph_enabled": True,
    }
