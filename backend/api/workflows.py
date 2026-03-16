"""
Workflows API — CRUD for the 10 refinery AI workflows.
"""
from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from models.database import get_db, Workflow, Alert
from models.schemas import WorkflowSchema, AlertSchema
from services.workflow_service import WorkflowService

router = APIRouter(prefix="/api/workflows", tags=["workflows"])
svc = WorkflowService()


@router.get("", response_model=List[WorkflowSchema])
def list_workflows(db: Session = Depends(get_db)):
    """All 10 workflows with current status."""
    return svc.get_all_workflows(db)


@router.get("/{workflow_id}", response_model=WorkflowSchema)
def get_workflow(workflow_id: int, db: Session = Depends(get_db)):
    """Single workflow with full detail."""
    wf = svc.get_workflow_by_id(db, workflow_id)
    if not wf:
        raise HTTPException(status_code=404, detail=f"Workflow {workflow_id} not found")
    return wf


@router.get("/{workflow_id}/alerts", response_model=List[AlertSchema])
def get_workflow_alerts(workflow_id: int, db: Session = Depends(get_db)):
    """Alerts associated with a specific workflow."""
    wf = svc.get_workflow_by_id(db, workflow_id)
    if not wf:
        raise HTTPException(status_code=404, detail=f"Workflow {workflow_id} not found")
    alerts = (
        db.query(Alert)
        .filter(Alert.workflow_id == workflow_id)
        .order_by(Alert.timestamp.desc())
        .limit(50)
        .all()
    )
    return alerts


@router.get("/alerts/recent", response_model=List[AlertSchema])
def get_recent_alerts(limit: int = 20, db: Session = Depends(get_db)):
    """Most recent unresolved alerts across all workflows."""
    return svc.get_recent_alerts(db, limit=limit)
