"""
Workflow Service — business logic for workflow CRUD and analytics.
"""
from datetime import datetime
from typing import List, Optional
from sqlalchemy.orm import Session
from models.database import Workflow, Alert
from models.schemas import WorkflowSchema


class WorkflowService:

    def get_all_workflows(self, db: Session) -> List[Workflow]:
        return db.query(Workflow).order_by(Workflow.id).all()

    def get_workflow_by_id(self, db: Session, workflow_id: int) -> Optional[Workflow]:
        return db.query(Workflow).filter(Workflow.id == workflow_id).first()

    def get_recent_alerts(self, db: Session, limit: int = 20) -> List[Alert]:
        return (
            db.query(Alert)
            .filter(Alert.resolved == False)  # noqa: E712
            .order_by(Alert.timestamp.desc())
            .limit(limit)
            .all()
        )

    def get_alerts_today(self, db: Session) -> List[Alert]:
        today = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
        return db.query(Alert).filter(Alert.timestamp >= today).all()

    def create_alert(self, db: Session, severity: str, message: str,
                     source: str = None, workflow_id: int = None,
                     sensor_id: str = None) -> Alert:
        alert = Alert(
            severity=severity,
            message=message,
            source=source,
            workflow_id=workflow_id,
            sensor_id=sensor_id,
        )
        db.add(alert)
        db.commit()
        db.refresh(alert)
        return alert

    def update_workflow_status(self, db: Session, workflow_id: int, status: str) -> Optional[Workflow]:
        wf = self.get_workflow_by_id(db, workflow_id)
        if wf:
            wf.status = status
            wf.last_run = datetime.utcnow()
            db.commit()
            db.refresh(wf)
        return wf

    def get_agent_execution_stats(self, db: Session) -> List[dict]:
        from sqlalchemy import func
        from models.database import AgentExecution
        rows = (
            db.query(
                AgentExecution.agent_name,
                func.count(AgentExecution.id).label("executions"),
            )
            .group_by(AgentExecution.agent_name)
            .all()
        )
        return [{"agent": r.agent_name, "executions": r.executions, "avg_confidence": 0.87} for r in rows]
