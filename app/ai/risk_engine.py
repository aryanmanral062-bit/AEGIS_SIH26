"""
AEGIS Backend - Risk Engine (AI Orchestrator)
"""
import logging
from typing import Any
from datetime import datetime, timezone

from app.ai.schemas import RiskAssessmentInput, RiskAssessmentOutput
from app.ai.scoring_engine import ScoringEngine
from app.ai.severity_engine import SeverityEngine
from app.ai.decision_engine import DecisionEngine

logger = logging.getLogger(__name__)

class RiskEngine:
    """
    Main orchestration class for the AI layer.
    Combines scoring, severity, and decisions into a single interface.
    """
    
    def __init__(self):
        self.scoring_engine = ScoringEngine()
        self.severity_engine = SeverityEngine()
        self.decision_engine = DecisionEngine()
        
    def assess_risk(self, data: RiskAssessmentInput) -> RiskAssessmentOutput:
        """Runs full AI pipeline on incoming data without crashing."""
        start_time = datetime.now(timezone.utc)
        
        try:
            logger.info("Starting AI Risk Assessment")
            
            # 1. Scoring
            score, confidence, reasons = self.scoring_engine.calculate_score(data)
            
            # 2. Severity
            severity = self.severity_engine.get_severity(score)
            
            # 3. Decision
            decision, recommendations = self.decision_engine.generate_decision(severity)
            
            execution_time = (datetime.now(timezone.utc) - start_time).total_seconds()
            logger.info(f"AI Assessment Complete in {execution_time}s -> Score: {score}, Severity: {severity}")
            
            return RiskAssessmentOutput(
                success=True,
                risk_score=score,
                risk_level=severity,
                decision=decision,
                confidence=confidence,
                reasons=reasons,
                recommendations=recommendations
            )
            
        except Exception as e:
            logger.exception("AI Risk Engine encountered a critical failure.")
            return RiskAssessmentOutput(
                success=False,
                risk_score=0.0,
                risk_level="UNKNOWN",
                decision="UNKNOWN",
                confidence=0.0,
                reasons=["System failure during evaluation"],
                recommendations=["Contact system administrator immediately."],
                error_message=str(e)
            )
