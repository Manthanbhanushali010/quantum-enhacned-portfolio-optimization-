"""
Security API Endpoints

This module provides API endpoints for:
- Authentication and authorization
- Security monitoring and alerting
- Compliance management
- Risk management
- Penetration testing
- Incident response
"""

from fastapi import APIRouter, HTTPException, Depends, BackgroundTasks, Request
from fastapi.responses import JSONResponse
from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta
import structlog

from app.security.authentication import (
    auth_service, authz_service, get_current_user, require_permission, Permission
)
from app.security.encryption import encryption_service, qkd_service, data_masking
from app.security.compliance import compliance_service, regulatory_reporting
from app.security.risk_management import risk_management_service
from app.security.monitoring import monitoring_service
from app.security.penetration_testing import (
    penetration_testing_framework, incident_response_plan, security_documentation
)
from app.schemas.security import (
    LoginRequest, LoginResponse, UserCreate, UserResponse, 
    SecurityAlert, ComplianceReport, RiskMetrics, PenetrationTestRequest
)

logger = structlog.get_logger()

router = APIRouter(prefix="/api/v1/security", tags=["Security"])


@router.post("/auth/login", response_model=LoginResponse)
async def login(request: LoginRequest, background_tasks: BackgroundTasks):
    """User login with authentication"""
    try:
        # Validate credentials (simplified for demo)
        if request.username == "admin" and request.password == "secure_password":
            # Create access and refresh tokens
            token_data = {"sub": request.username, "username": request.username}
            access_token = auth_service.create_access_token(token_data)
            refresh_token = auth_service.create_refresh_token(token_data)
            
            # Log successful login
            background_tasks.add_task(
                compliance_service.log_audit_event,
                None,  # db session would be passed here
                {
                    "user_id": request.username,
                    "action": "login",
                    "resource_type": "authentication",
                    "ip_address": "127.0.0.1",  # Would get from request
                    "details": {"login_method": "password"}
                }
            )
            
            return LoginResponse(
                access_token=access_token,
                refresh_token=refresh_token,
                token_type="bearer",
                expires_in=3600
            )
        else:
            raise HTTPException(status_code=401, detail="Invalid credentials")
            
    except Exception as e:
        logger.error("Login failed", username=request.username, error=str(e))
        raise HTTPException(status_code=500, detail="Authentication failed")


@router.post("/auth/refresh")
async def refresh_token(refresh_token: str):
    """Refresh access token"""
    try:
        payload = auth_service.verify_token(refresh_token)
        if payload.get("type") != "refresh":
            raise HTTPException(status_code=401, detail="Invalid refresh token")
        
        # Create new access token
        token_data = {"sub": payload.get("sub"), "username": payload.get("username")}
        new_access_token = auth_service.create_access_token(token_data)
        
        return {"access_token": new_access_token, "token_type": "bearer"}
        
    except Exception as e:
        logger.error("Token refresh failed", error=str(e))
        raise HTTPException(status_code=401, detail="Token refresh failed")


@router.post("/auth/logout")
async def logout(current_user: Any = Depends(get_current_user)):
    """User logout"""
    try:
        # Invalidate session
        # This would typically invalidate the token in Redis
        logger.info("User logged out", user_id=current_user.id)
        
        return {"message": "Successfully logged out"}
        
    except Exception as e:
        logger.error("Logout failed", error=str(e))
        raise HTTPException(status_code=500, detail="Logout failed")


@router.get("/auth/profile", response_model=UserResponse)
async def get_user_profile(current_user: Any = Depends(get_current_user)):
    """Get current user profile"""
    try:
        return UserResponse(
            id=current_user.id,
            username=current_user.username,
            email=current_user.email,
            roles=[role.role for role in current_user.roles],
            is_active=current_user.is_active
        )
        
    except Exception as e:
        logger.error("Failed to get user profile", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to get profile")


@router.post("/encryption/encrypt")
async def encrypt_data(
    data: str,
    current_user: Any = Depends(require_permission(Permission.SYSTEM_ADMIN))
):
    """Encrypt sensitive data"""
    try:
        encrypted_package = encryption_service.encrypt_data(data)
        return {"encrypted_data": encrypted_package}
        
    except Exception as e:
        logger.error("Encryption failed", error=str(e))
        raise HTTPException(status_code=500, detail="Encryption failed")


@router.post("/encryption/decrypt")
async def decrypt_data(
    encrypted_package: Dict[str, Any],
    current_user: Any = Depends(require_permission(Permission.SYSTEM_ADMIN))
):
    """Decrypt sensitive data"""
    try:
        decrypted_data = encryption_service.decrypt_data(encrypted_package)
        return {"decrypted_data": decrypted_data.decode('utf-8')}
        
    except Exception as e:
        logger.error("Decryption failed", error=str(e))
        raise HTTPException(status_code=500, detail="Decryption failed")


@router.post("/quantum/key-distribution")
async def generate_quantum_key(
    key_length: int = 256,
    current_user: Any = Depends(require_permission(Permission.QUANTUM_ADMIN))
):
    """Generate quantum-secured key"""
    try:
        quantum_key = qkd_service.generate_quantum_key(key_length)
        return {"quantum_key": quantum_key}
        
    except Exception as e:
        logger.error("Quantum key generation failed", error=str(e))
        raise HTTPException(status_code=500, detail="Quantum key generation failed")


@router.post("/data/mask")
async def mask_sensitive_data(data: Dict[str, Any]):
    """Mask sensitive data for compliance"""
    try:
        masked_data = {}
        
        for key, value in data.items():
            if key == "email" and isinstance(value, str):
                masked_data[key] = data_masking.mask_email(value)
            elif key == "phone" and isinstance(value, str):
                masked_data[key] = data_masking.mask_phone(value)
            elif key == "ssn" and isinstance(value, str):
                masked_data[key] = data_masking.mask_ssn(value)
            else:
                masked_data[key] = value
        
        return {"masked_data": masked_data}
        
    except Exception as e:
        logger.error("Data masking failed", error=str(e))
        raise HTTPException(status_code=500, detail="Data masking failed")


@router.get("/compliance/gdpr/check")
async def check_gdpr_compliance(
    data_processing: Dict[str, Any],
    current_user: Any = Depends(require_permission(Permission.COMPLIANCE_ADMIN))
):
    """Check GDPR compliance"""
    try:
        compliance_result = compliance_service.check_gdpr_compliance(data_processing)
        return {"gdpr_compliance": compliance_result}
        
    except Exception as e:
        logger.error("GDPR compliance check failed", error=str(e))
        raise HTTPException(status_code=500, detail="GDPR compliance check failed")


@router.get("/compliance/sox/check")
async def check_sox_compliance(
    financial_data: Dict[str, Any],
    current_user: Any = Depends(require_permission(Permission.COMPLIANCE_ADMIN))
):
    """Check SOX compliance"""
    try:
        compliance_result = compliance_service.check_sox_compliance(financial_data)
        return {"sox_compliance": compliance_result}
        
    except Exception as e:
        logger.error("SOX compliance check failed", error=str(e))
        raise HTTPException(status_code=500, detail="SOX compliance check failed")


@router.get("/compliance/mifid-ii/check")
async def check_mifid_ii_compliance(
    trading_data: Dict[str, Any],
    current_user: Any = Depends(require_permission(Permission.COMPLIANCE_ADMIN))
):
    """Check MiFID II compliance"""
    try:
        compliance_result = compliance_service.check_mifid_ii_compliance(trading_data)
        return {"mifid_ii_compliance": compliance_result}
        
    except Exception as e:
        logger.error("MiFID II compliance check failed", error=str(e))
        raise HTTPException(status_code=500, detail="MiFID II compliance check failed")


@router.post("/compliance/report/generate")
async def generate_compliance_report(
    framework: str,
    start_date: datetime,
    end_date: datetime,
    current_user: Any = Depends(require_permission(Permission.COMPLIANCE_ADMIN))
):
    """Generate compliance report"""
    try:
        # This would use a database session in production
        report = compliance_service.generate_compliance_report(
            None, framework, start_date, end_date
        )
        return {"compliance_report": report}
        
    except Exception as e:
        logger.error("Compliance report generation failed", error=str(e))
        raise HTTPException(status_code=500, detail="Compliance report generation failed")


@router.post("/risk/calculate")
async def calculate_risk_metrics(
    portfolio_data: Dict[str, Any],
    current_user: Any = Depends(require_permission(Permission.RISK_READ))
):
    """Calculate portfolio risk metrics"""
    try:
        risk_metrics = risk_management_service.calculate_portfolio_risk_metrics(portfolio_data)
        return {"risk_metrics": risk_metrics}
        
    except Exception as e:
        logger.error("Risk calculation failed", error=str(e))
        raise HTTPException(status_code=500, detail="Risk calculation failed")


@router.post("/risk/limits/check")
async def check_position_limits(
    portfolio_positions: List[Dict[str, Any]],
    current_user: Any = Depends(require_permission(Permission.RISK_READ))
):
    """Check portfolio position limits"""
    try:
        limit_check = risk_management_service.check_position_limits(portfolio_positions)
        return {"position_limits": limit_check}
        
    except Exception as e:
        logger.error("Position limit check failed", error=str(e))
        raise HTTPException(status_code=500, detail="Position limit check failed")


@router.post("/risk/stress-test")
async def run_stress_test(
    portfolio_data: Dict[str, Any],
    scenarios: List[Dict[str, Any]],
    current_user: Any = Depends(require_permission(Permission.RISK_ADMIN))
):
    """Run stress testing scenarios"""
    try:
        stress_test_results = risk_management_service.run_stress_test(portfolio_data, scenarios)
        return {"stress_test_results": stress_test_results}
        
    except Exception as e:
        logger.error("Stress test failed", error=str(e))
        raise HTTPException(status_code=500, detail="Stress test failed")


@router.get("/monitoring/alerts")
async def get_security_alerts(
    severity: Optional[str] = None,
    alert_type: Optional[str] = None,
    limit: int = 100,
    current_user: Any = Depends(require_permission(Permission.AUDIT_READ))
):
    """Get security alerts"""
    try:
        alerts = monitoring_service.alert_manager.get_alerts(
            severity=severity, alert_type=alert_type, limit=limit
        )
        return {"alerts": [alert.__dict__ for alert in alerts]}
        
    except Exception as e:
        logger.error("Failed to get alerts", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to get alerts")


@router.post("/monitoring/alert/acknowledge")
async def acknowledge_alert(
    alert_id: str,
    current_user: Any = Depends(require_permission(Permission.AUDIT_READ))
):
    """Acknowledge a security alert"""
    try:
        await monitoring_service.alert_manager.acknowledge_alert(alert_id, current_user.id)
        return {"message": "Alert acknowledged"}
        
    except Exception as e:
        logger.error("Failed to acknowledge alert", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to acknowledge alert")


@router.post("/monitoring/alert/resolve")
async def resolve_alert(
    alert_id: str,
    resolution_notes: str,
    current_user: Any = Depends(require_permission(Permission.AUDIT_READ))
):
    """Resolve a security alert"""
    try:
        await monitoring_service.alert_manager.resolve_alert(
            alert_id, current_user.id, resolution_notes
        )
        return {"message": "Alert resolved"}
        
    except Exception as e:
        logger.error("Failed to resolve alert", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to resolve alert")


@router.post("/monitoring/security-event")
async def report_security_event(
    event: Dict[str, Any],
    current_user: Any = Depends(get_current_user)
):
    """Report a security event"""
    try:
        await monitoring_service.process_security_event(event)
        return {"message": "Security event reported"}
        
    except Exception as e:
        logger.error("Failed to report security event", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to report security event")


@router.post("/penetration-test/run")
async def run_penetration_test(
    request: PenetrationTestRequest,
    current_user: Any = Depends(require_permission(Permission.SYSTEM_ADMIN))
):
    """Run penetration test"""
    try:
        test_results = await penetration_testing_framework.run_penetration_test(
            request.target, request.test_type, request.scope
        )
        return {"penetration_test_results": test_results}
        
    except Exception as e:
        logger.error("Penetration test failed", error=str(e))
        raise HTTPException(status_code=500, detail="Penetration test failed")


@router.get("/incident-response/procedure")
async def get_incident_response_procedure(
    incident_type: str,
    current_user: Any = Depends(require_permission(Permission.SYSTEM_ADMIN))
):
    """Get incident response procedure"""
    try:
        procedure = incident_response_plan.get_incident_response_procedure(incident_type)
        team = incident_response_plan.create_incident_response_team(incident_type)
        procedures = incident_response_plan.get_response_procedures(incident_type)
        
        return {
            "incident_type": incident_type,
            "procedure": procedure,
            "response_team": team,
            "response_procedures": procedures
        }
        
    except Exception as e:
        logger.error("Failed to get incident response procedure", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to get incident response procedure")


@router.get("/documentation/security-policy")
async def get_security_policy(
    current_user: Any = Depends(require_permission(Permission.AUDIT_READ))
):
    """Get security policy documentation"""
    try:
        policy = security_documentation.generate_security_documentation("security_policy")
        return {"security_policy": policy}
        
    except Exception as e:
        logger.error("Failed to get security policy", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to get security policy")


@router.get("/documentation/security-architecture")
async def get_security_architecture(
    current_user: Any = Depends(require_permission(Permission.AUDIT_READ))
):
    """Get security architecture documentation"""
    try:
        architecture = security_documentation.generate_security_documentation("security_architecture")
        return {"security_architecture": architecture}
        
    except Exception as e:
        logger.error("Failed to get security architecture", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to get security architecture")


@router.get("/documentation/security-checklist")
async def get_security_checklist(
    current_user: Any = Depends(require_permission(Permission.AUDIT_READ))
):
    """Get security checklist"""
    try:
        checklist = security_documentation.generate_security_documentation("security_checklist")
        return {"security_checklist": checklist}
        
    except Exception as e:
        logger.error("Failed to get security checklist", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to get security checklist")


@router.post("/audit/log")
async def log_audit_event(
    event_data: Dict[str, Any],
    request: Request,
    current_user: Any = Depends(get_current_user)
):
    """Log audit event"""
    try:
        # Add request metadata
        event_data.update({
            "ip_address": request.client.host,
            "user_agent": request.headers.get("user-agent"),
            "timestamp": datetime.utcnow().isoformat()
        })
        
        # Log audit event (simplified - would use database in production)
        logger.info("Audit event logged", event_data=event_data)
        
        return {"message": "Audit event logged successfully"}
        
    except Exception as e:
        logger.error("Failed to log audit event", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to log audit event")


@router.get("/health/security")
async def security_health_check():
    """Security system health check"""
    try:
        health_status = {
            "authentication_service": "healthy",
            "encryption_service": "healthy",
            "compliance_service": "healthy",
            "risk_management": "healthy",
            "monitoring": "healthy",
            "timestamp": datetime.utcnow().isoformat()
        }
        
        return {"security_health": health_status}
        
    except Exception as e:
        logger.error("Security health check failed", error=str(e))
        raise HTTPException(status_code=500, detail="Security health check failed") 