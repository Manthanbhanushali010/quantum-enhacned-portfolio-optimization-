"""
Compliance and Regulatory Features

This module provides:
- GDPR compliance for data privacy
- SOX compliance for financial reporting
- MiFID II compliance for investment services
- Audit trail and logging
- Data retention policies
- Regulatory reporting automation
"""

import json
import hashlib
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
from enum import Enum
import structlog
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_

from app.db.database import get_db
from app.models.audit import AuditLog, ComplianceLog, DataRetentionPolicy
from app.security.encryption import data_masking

logger = structlog.get_logger()


class ComplianceFramework(str, Enum):
    """Compliance frameworks"""
    GDPR = "gdpr"
    SOX = "sox"
    MIFID_II = "mifid_ii"
    PCI_DSS = "pci_dss"
    HIPAA = "hipaa"
    ISO_27001 = "iso_27001"


class DataCategory(str, Enum):
    """Data categories for compliance"""
    PERSONAL_DATA = "personal_data"
    FINANCIAL_DATA = "financial_data"
    TRADING_DATA = "trading_data"
    PORTFOLIO_DATA = "portfolio_data"
    RISK_DATA = "risk_data"
    AUDIT_DATA = "audit_data"
    SYSTEM_DATA = "system_data"


class RetentionPeriod(str, Enum):
    """Data retention periods"""
    ONE_YEAR = "1_year"
    THREE_YEARS = "3_years"
    FIVE_YEARS = "5_years"
    SEVEN_YEARS = "7_years"
    TEN_YEARS = "10_years"
    PERMANENT = "permanent"


class ComplianceService:
    """Comprehensive compliance service"""
    
    def __init__(self):
        self.gdpr_consent_required = True
        self.sox_audit_required = True
        self.mifid_ii_reporting_required = True
        
        # Data retention policies
        self.retention_policies = {
            DataCategory.PERSONAL_DATA: RetentionPeriod.SEVEN_YEARS,
            DataCategory.FINANCIAL_DATA: RetentionPeriod.SEVEN_YEARS,
            DataCategory.TRADING_DATA: RetentionPeriod.FIVE_YEARS,
            DataCategory.PORTFOLIO_DATA: RetentionPeriod.SEVEN_YEARS,
            DataCategory.RISK_DATA: RetentionPeriod.FIVE_YEARS,
            DataCategory.AUDIT_DATA: RetentionPeriod.PERMANENT,
            DataCategory.SYSTEM_DATA: RetentionPeriod.THREE_YEARS,
        }
    
    def log_audit_event(self, db: Session, event_data: Dict[str, Any]) -> str:
        """Log audit event for compliance"""
        try:
            audit_log = AuditLog(
                user_id=event_data.get("user_id"),
                action=event_data.get("action"),
                resource_type=event_data.get("resource_type"),
                resource_id=event_data.get("resource_id"),
                ip_address=event_data.get("ip_address"),
                user_agent=event_data.get("user_agent"),
                timestamp=datetime.utcnow(),
                details=json.dumps(event_data.get("details", {})),
                compliance_frameworks=event_data.get("compliance_frameworks", []),
                data_categories=event_data.get("data_categories", []),
                risk_level=event_data.get("risk_level", "low")
            )
            
            db.add(audit_log)
            db.commit()
            
            logger.info("Audit event logged", 
                       audit_id=audit_log.id,
                       action=audit_log.action,
                       user_id=audit_log.user_id)
            
            return str(audit_log.id)
            
        except Exception as e:
            logger.error("Failed to log audit event", error=str(e))
            db.rollback()
            raise
    
    def log_compliance_event(self, db: Session, compliance_data: Dict[str, Any]) -> str:
        """Log compliance-specific event"""
        try:
            compliance_log = ComplianceLog(
                framework=compliance_data.get("framework"),
                event_type=compliance_data.get("event_type"),
                user_id=compliance_data.get("user_id"),
                data_category=compliance_data.get("data_category"),
                timestamp=datetime.utcnow(),
                details=json.dumps(compliance_data.get("details", {})),
                severity=compliance_data.get("severity", "info"),
                remediation_required=compliance_data.get("remediation_required", False)
            )
            
            db.add(compliance_log)
            db.commit()
            
            logger.info("Compliance event logged",
                       compliance_id=compliance_log.id,
                       framework=compliance_log.framework,
                       event_type=compliance_log.event_type)
            
            return str(compliance_log.id)
            
        except Exception as e:
            logger.error("Failed to log compliance event", error=str(e))
            db.rollback()
            raise
    
    def check_gdpr_compliance(self, data_processing: Dict[str, Any]) -> Dict[str, Any]:
        """Check GDPR compliance for data processing"""
        compliance_result = {
            "compliant": True,
            "violations": [],
            "recommendations": []
        }
        
        # Check data minimization
        if data_processing.get("data_collected") and len(data_processing["data_collected"]) > 10:
            compliance_result["violations"].append("Data minimization principle violated")
            compliance_result["recommendations"].append("Reduce data collection to minimum necessary")
        
        # Check purpose limitation
        if not data_processing.get("purpose_defined"):
            compliance_result["violations"].append("Purpose limitation principle violated")
            compliance_result["recommendations"].append("Define clear purpose for data processing")
        
        # Check consent
        if self.gdpr_consent_required and not data_processing.get("consent_obtained"):
            compliance_result["violations"].append("Consent not obtained for data processing")
            compliance_result["recommendations"].append("Obtain explicit consent from data subjects")
        
        # Check data subject rights
        if not data_processing.get("rights_implemented"):
            compliance_result["violations"].append("Data subject rights not implemented")
            compliance_result["recommendations"].append("Implement data subject rights (access, rectification, erasure)")
        
        compliance_result["compliant"] = len(compliance_result["violations"]) == 0
        
        return compliance_result
    
    def check_sox_compliance(self, financial_data: Dict[str, Any]) -> Dict[str, Any]:
        """Check SOX compliance for financial reporting"""
        compliance_result = {
            "compliant": True,
            "violations": [],
            "recommendations": []
        }
        
        # Check internal controls
        if not financial_data.get("internal_controls"):
            compliance_result["violations"].append("Internal controls not documented")
            compliance_result["recommendations"].append("Document and implement internal controls")
        
        # Check audit trail
        if not financial_data.get("audit_trail"):
            compliance_result["violations"].append("Audit trail not maintained")
            compliance_result["recommendations"].append("Maintain comprehensive audit trail")
        
        # Check segregation of duties
        if not financial_data.get("segregation_of_duties"):
            compliance_result["violations"].append("Segregation of duties not implemented")
            compliance_result["recommendations"].append("Implement segregation of duties")
        
        # Check financial reporting accuracy
        if not financial_data.get("reporting_accuracy"):
            compliance_result["violations"].append("Financial reporting accuracy not verified")
            compliance_result["recommendations"].append("Verify financial reporting accuracy")
        
        compliance_result["compliant"] = len(compliance_result["violations"]) == 0
        
        return compliance_result
    
    def check_mifid_ii_compliance(self, trading_data: Dict[str, Any]) -> Dict[str, Any]:
        """Check MiFID II compliance for investment services"""
        compliance_result = {
            "compliant": True,
            "violations": [],
            "recommendations": []
        }
        
        # Check best execution
        if not trading_data.get("best_execution"):
            compliance_result["violations"].append("Best execution policy not implemented")
            compliance_result["recommendations"].append("Implement best execution policy")
        
        # Check client categorization
        if not trading_data.get("client_categorization"):
            compliance_result["violations"].append("Client categorization not performed")
            compliance_result["recommendations"].append("Perform client categorization")
        
        # Check suitability assessment
        if not trading_data.get("suitability_assessment"):
            compliance_result["violations"].append("Suitability assessment not conducted")
            compliance_result["recommendations"].append("Conduct suitability assessment")
        
        # Check transaction reporting
        if not trading_data.get("transaction_reporting"):
            compliance_result["violations"].append("Transaction reporting not implemented")
            compliance_result["recommendations"].append("Implement transaction reporting")
        
        compliance_result["compliant"] = len(compliance_result["violations"]) == 0
        
        return compliance_result
    
    def anonymize_personal_data(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Anonymize personal data for GDPR compliance"""
        anonymized_data = data.copy()
        
        # Anonymize personal identifiers
        if "email" in anonymized_data:
            anonymized_data["email"] = data_masking.mask_email(anonymized_data["email"])
        
        if "phone" in anonymized_data:
            anonymized_data["phone"] = data_masking.mask_phone(anonymized_data["phone"])
        
        if "ssn" in anonymized_data:
            anonymized_data["ssn"] = data_masking.mask_ssn(anonymized_data["ssn"])
        
        if "address" in anonymized_data:
            anonymized_data["address"] = "***"
        
        # Add anonymization metadata
        anonymized_data["_anonymized"] = True
        anonymized_data["_anonymized_at"] = datetime.utcnow().isoformat()
        
        return anonymized_data
    
    def implement_data_retention_policy(self, db: Session, data_category: DataCategory) -> Dict[str, Any]:
        """Implement data retention policy"""
        retention_period = self.retention_policies.get(data_category, RetentionPeriod.FIVE_YEARS)
        
        # Calculate retention date
        retention_years = {
            RetentionPeriod.ONE_YEAR: 1,
            RetentionPeriod.THREE_YEARS: 3,
            RetentionPeriod.FIVE_YEARS: 5,
            RetentionPeriod.SEVEN_YEARS: 7,
            RetentionPeriod.TEN_YEARS: 10,
            RetentionPeriod.PERMANENT: None
        }
        
        years = retention_years.get(retention_period)
        if years:
            retention_date = datetime.utcnow() - timedelta(days=years * 365)
        else:
            retention_date = None  # Permanent retention
        
        # Create retention policy
        policy = DataRetentionPolicy(
            data_category=data_category,
            retention_period=retention_period,
            retention_date=retention_date,
            created_at=datetime.utcnow(),
            is_active=True
        )
        
        db.add(policy)
        db.commit()
        
        logger.info("Data retention policy implemented",
                   data_category=data_category,
                   retention_period=retention_period,
                   retention_date=retention_date)
        
        return {
            "policy_id": str(policy.id),
            "data_category": data_category,
            "retention_period": retention_period,
            "retention_date": retention_date.isoformat() if retention_date else None
        }
    
    def cleanup_expired_data(self, db: Session) -> Dict[str, Any]:
        """Clean up data that has exceeded retention period"""
        cleanup_result = {
            "records_deleted": 0,
            "categories_processed": [],
            "errors": []
        }
        
        try:
            # Get active retention policies
            policies = db.query(DataRetentionPolicy).filter(
                DataRetentionPolicy.is_active == True
            ).all()
            
            for policy in policies:
                if policy.retention_date and datetime.utcnow() > policy.retention_date:
                    # Delete expired data based on category
                    deleted_count = self._delete_expired_data_by_category(db, policy.data_category)
                    cleanup_result["records_deleted"] += deleted_count
                    cleanup_result["categories_processed"].append(policy.data_category)
                    
                    logger.info("Expired data cleaned up",
                               data_category=policy.data_category,
                               records_deleted=deleted_count)
            
            db.commit()
            
        except Exception as e:
            logger.error("Data cleanup failed", error=str(e))
            cleanup_result["errors"].append(str(e))
            db.rollback()
        
        return cleanup_result
    
    def _delete_expired_data_by_category(self, db: Session, data_category: DataCategory) -> int:
        """Delete expired data for specific category"""
        # This is a simplified implementation
        # In production, you would have specific deletion logic for each data category
        
        if data_category == DataCategory.AUDIT_DATA:
            # Don't delete audit data - it's permanent
            return 0
        
        # Example: Delete old portfolio data
        if data_category == DataCategory.PORTFOLIO_DATA:
            # This would be implemented based on your specific data models
            pass
        
        return 0
    
    def generate_compliance_report(self, db: Session, framework: ComplianceFramework, 
                                 start_date: datetime, end_date: datetime) -> Dict[str, Any]:
        """Generate compliance report for specified framework and period"""
        report = {
            "framework": framework,
            "period": {
                "start_date": start_date.isoformat(),
                "end_date": end_date.isoformat()
            },
            "summary": {},
            "violations": [],
            "recommendations": [],
            "generated_at": datetime.utcnow().isoformat()
        }
        
        # Get compliance events for the period
        compliance_events = db.query(ComplianceLog).filter(
            and_(
                ComplianceLog.framework == framework,
                ComplianceLog.timestamp >= start_date,
                ComplianceLog.timestamp <= end_date
            )
        ).all()
        
        # Analyze compliance events
        total_events = len(compliance_events)
        violations = [event for event in compliance_events if event.severity in ["high", "critical"]]
        remediations_required = [event for event in compliance_events if event.remediation_required]
        
        report["summary"] = {
            "total_events": total_events,
            "violations": len(violations),
            "remediations_required": len(remediations_required),
            "compliance_score": max(0, 100 - (len(violations) * 10))
        }
        
        # Add violation details
        for violation in violations:
            report["violations"].append({
                "timestamp": violation.timestamp.isoformat(),
                "event_type": violation.event_type,
                "severity": violation.severity,
                "details": json.loads(violation.details)
            })
        
        logger.info("Compliance report generated",
                   framework=framework,
                   total_events=total_events,
                   violations=len(violations))
        
        return report


class RegulatoryReporting:
    """Regulatory reporting automation"""
    
    def __init__(self):
        self.reporting_schedules = {
            "daily": ["transaction_reporting", "risk_metrics"],
            "weekly": ["portfolio_performance", "compliance_summary"],
            "monthly": ["financial_statements", "audit_summary"],
            "quarterly": ["sox_compliance", "mifid_ii_report"],
            "annually": ["annual_audit", "gdpr_compliance"]
        }
    
    def generate_transaction_report(self, transactions: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Generate MiFID II transaction report"""
        report = {
            "report_type": "transaction_report",
            "reporting_date": datetime.utcnow().isoformat(),
            "total_transactions": len(transactions),
            "transactions": []
        }
        
        for transaction in transactions:
            report["transactions"].append({
                "transaction_id": transaction.get("id"),
                "timestamp": transaction.get("timestamp"),
                "instrument": transaction.get("instrument"),
                "quantity": transaction.get("quantity"),
                "price": transaction.get("price"),
                "value": transaction.get("value"),
                "client_id": transaction.get("client_id"),
                "execution_venue": transaction.get("execution_venue"),
                "best_execution": transaction.get("best_execution", True)
            })
        
        return report
    
    def generate_risk_report(self, risk_data: Dict[str, Any]) -> Dict[str, Any]:
        """Generate risk management report"""
        report = {
            "report_type": "risk_report",
            "reporting_date": datetime.utcnow().isoformat(),
            "risk_metrics": {
                "var_95": risk_data.get("var_95"),
                "var_99": risk_data.get("var_99"),
                "expected_shortfall": risk_data.get("expected_shortfall"),
                "max_drawdown": risk_data.get("max_drawdown"),
                "sharpe_ratio": risk_data.get("sharpe_ratio"),
                "volatility": risk_data.get("volatility")
            },
            "position_limits": risk_data.get("position_limits", {}),
            "stress_test_results": risk_data.get("stress_test_results", {}),
            "risk_alerts": risk_data.get("risk_alerts", [])
        }
        
        return report
    
    def generate_sox_report(self, financial_data: Dict[str, Any]) -> Dict[str, Any]:
        """Generate SOX compliance report"""
        report = {
            "report_type": "sox_compliance_report",
            "reporting_date": datetime.utcnow().isoformat(),
            "internal_controls": {
                "control_environment": financial_data.get("control_environment"),
                "risk_assessment": financial_data.get("risk_assessment"),
                "control_activities": financial_data.get("control_activities"),
                "information_communication": financial_data.get("information_communication"),
                "monitoring": financial_data.get("monitoring")
            },
            "financial_statements": {
                "balance_sheet": financial_data.get("balance_sheet"),
                "income_statement": financial_data.get("income_statement"),
                "cash_flow_statement": financial_data.get("cash_flow_statement")
            },
            "audit_findings": financial_data.get("audit_findings", []),
            "material_weaknesses": financial_data.get("material_weaknesses", [])
        }
        
        return report


# Global instances
compliance_service = ComplianceService()
regulatory_reporting = RegulatoryReporting() 