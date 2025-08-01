"""
Security Schemas

This module defines Pydantic models for security-related API requests and responses.
"""

from pydantic import BaseModel, Field, EmailStr
from typing import Dict, List, Optional, Any
from datetime import datetime
from enum import Enum


class AlertSeverity(str, Enum):
    """Alert severity levels"""
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    CRITICAL = "critical"


class AlertType(str, Enum):
    """Alert types"""
    SECURITY_INCIDENT = "security_incident"
    ANOMALY_DETECTED = "anomaly_detected"
    PERFORMANCE_ISSUE = "performance_issue"
    COMPLIANCE_VIOLATION = "compliance_violation"
    SYSTEM_ERROR = "system_error"
    TRADING_ANOMALY = "trading_anomaly"
    RISK_THRESHOLD_EXCEEDED = "risk_threshold_exceeded"


class SecurityTestType(str, Enum):
    """Security test types"""
    PENETRATION_TEST = "penetration_test"
    VULNERABILITY_SCAN = "vulnerability_scan"
    SECURITY_AUDIT = "security_audit"
    CODE_REVIEW = "code_review"
    INFRASTRUCTURE_ASSESSMENT = "infrastructure_assessment"
    API_SECURITY_TEST = "api_security_test"


class VulnerabilitySeverity(str, Enum):
    """Vulnerability severity levels"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class ComplianceFramework(str, Enum):
    """Compliance frameworks"""
    GDPR = "gdpr"
    SOX = "sox"
    MIFID_II = "mifid_ii"
    PCI_DSS = "pci_dss"
    HIPAA = "hipaa"
    ISO_27001 = "iso_27001"


class RiskLevel(str, Enum):
    """Risk levels"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


# Authentication Schemas
class LoginRequest(BaseModel):
    """Login request model"""
    username: str = Field(..., description="Username")
    password: str = Field(..., description="Password")
    mfa_token: Optional[str] = Field(None, description="Multi-factor authentication token")


class LoginResponse(BaseModel):
    """Login response model"""
    access_token: str = Field(..., description="JWT access token")
    refresh_token: str = Field(..., description="JWT refresh token")
    token_type: str = Field("bearer", description="Token type")
    expires_in: int = Field(..., description="Token expiration time in seconds")


class UserCreate(BaseModel):
    """User creation model"""
    username: str = Field(..., description="Username")
    email: EmailStr = Field(..., description="Email address")
    password: str = Field(..., description="Password")
    roles: List[str] = Field([], description="User roles")


class UserResponse(BaseModel):
    """User response model"""
    id: str = Field(..., description="User ID")
    username: str = Field(..., description="Username")
    email: str = Field(..., description="Email address")
    roles: List[str] = Field(..., description="User roles")
    is_active: bool = Field(..., description="User active status")


class TokenData(BaseModel):
    """Token data model"""
    username: Optional[str] = None
    user_id: Optional[str] = None


class UserPermissions(BaseModel):
    """User permissions model"""
    user_id: str = Field(..., description="User ID")
    permissions: List[str] = Field(..., description="User permissions")


# Encryption Schemas
class EncryptionRequest(BaseModel):
    """Encryption request model"""
    data: str = Field(..., description="Data to encrypt")
    key_id: Optional[str] = Field(None, description="Encryption key ID")


class EncryptionResponse(BaseModel):
    """Encryption response model"""
    encrypted_data: Dict[str, Any] = Field(..., description="Encrypted data package")
    key_id: str = Field(..., description="Key ID used for encryption")


class DecryptionRequest(BaseModel):
    """Decryption request model"""
    encrypted_package: Dict[str, Any] = Field(..., description="Encrypted data package")


class DecryptionResponse(BaseModel):
    """Decryption response model"""
    decrypted_data: str = Field(..., description="Decrypted data")


class QuantumKeyRequest(BaseModel):
    """Quantum key generation request"""
    key_length: int = Field(256, description="Key length in bits")
    protocol: str = Field("BB84", description="Quantum key distribution protocol")


class QuantumKeyResponse(BaseModel):
    """Quantum key generation response"""
    quantum_key: Dict[str, Any] = Field(..., description="Quantum key data")
    security_verified: bool = Field(..., description="Quantum security verification status")


# Data Masking Schemas
class DataMaskingRequest(BaseModel):
    """Data masking request model"""
    data: Dict[str, Any] = Field(..., description="Data to mask")
    masking_rules: Optional[Dict[str, str]] = Field({}, description="Custom masking rules")


class DataMaskingResponse(BaseModel):
    """Data masking response model"""
    masked_data: Dict[str, Any] = Field(..., description="Masked data")
    masking_applied: List[str] = Field(..., description="Fields that were masked")


# Compliance Schemas
class GDPRComplianceRequest(BaseModel):
    """GDPR compliance check request"""
    data_processing: Dict[str, Any] = Field(..., description="Data processing information")
    consent_obtained: bool = Field(..., description="Whether consent was obtained")
    purpose_defined: bool = Field(..., description="Whether purpose is defined")
    rights_implemented: bool = Field(..., description="Whether data subject rights are implemented")


class GDPRComplianceResponse(BaseModel):
    """GDPR compliance check response"""
    compliant: bool = Field(..., description="GDPR compliance status")
    violations: List[str] = Field(..., description="Compliance violations")
    recommendations: List[str] = Field(..., description="Compliance recommendations")


class SOXComplianceRequest(BaseModel):
    """SOX compliance check request"""
    financial_data: Dict[str, Any] = Field(..., description="Financial data")
    internal_controls: bool = Field(..., description="Internal controls status")
    audit_trail: bool = Field(..., description="Audit trail status")
    segregation_of_duties: bool = Field(..., description="Segregation of duties status")


class SOXComplianceResponse(BaseModel):
    """SOX compliance check response"""
    compliant: bool = Field(..., description="SOX compliance status")
    violations: List[str] = Field(..., description="Compliance violations")
    recommendations: List[str] = Field(..., description="Compliance recommendations")


class MiFIDIIComplianceRequest(BaseModel):
    """MiFID II compliance check request"""
    trading_data: Dict[str, Any] = Field(..., description="Trading data")
    best_execution: bool = Field(..., description="Best execution policy status")
    client_categorization: bool = Field(..., description="Client categorization status")
    suitability_assessment: bool = Field(..., description="Suitability assessment status")


class MiFIDIIComplianceResponse(BaseModel):
    """MiFID II compliance check response"""
    compliant: bool = Field(..., description="MiFID II compliance status")
    violations: List[str] = Field(..., description="Compliance violations")
    recommendations: List[str] = Field(..., description="Compliance recommendations")


class ComplianceReportRequest(BaseModel):
    """Compliance report generation request"""
    framework: ComplianceFramework = Field(..., description="Compliance framework")
    start_date: datetime = Field(..., description="Report start date")
    end_date: datetime = Field(..., description="Report end date")
    include_details: bool = Field(True, description="Include detailed findings")


class ComplianceReportResponse(BaseModel):
    """Compliance report response"""
    framework: ComplianceFramework = Field(..., description="Compliance framework")
    period: Dict[str, str] = Field(..., description="Report period")
    summary: Dict[str, Any] = Field(..., description="Report summary")
    violations: List[Dict[str, Any]] = Field(..., description="Compliance violations")
    recommendations: List[str] = Field(..., description="Recommendations")
    generated_at: str = Field(..., description="Report generation timestamp")


# Risk Management Schemas
class RiskMetricsRequest(BaseModel):
    """Risk metrics calculation request"""
    portfolio_data: Dict[str, Any] = Field(..., description="Portfolio data")
    risk_metrics: List[str] = Field(..., description="Risk metrics to calculate")
    confidence_level: float = Field(0.95, description="Confidence level for VaR calculations")


class RiskMetricsResponse(BaseModel):
    """Risk metrics response"""
    risk_metrics: Dict[str, Any] = Field(..., description="Calculated risk metrics")
    risk_level: RiskLevel = Field(..., description="Overall risk level")
    risk_score: float = Field(..., description="Numerical risk score")
    calculated_at: str = Field(..., description="Calculation timestamp")


class PositionLimitRequest(BaseModel):
    """Position limit check request"""
    portfolio_positions: List[Dict[str, Any]] = Field(..., description="Portfolio positions")
    position_limits: Dict[str, Dict[str, float]] = Field(..., description="Position limits")


class PositionLimitResponse(BaseModel):
    """Position limit check response"""
    violations: List[Dict[str, Any]] = Field(..., description="Limit violations")
    warnings: List[Dict[str, Any]] = Field(..., description="Limit warnings")
    total_violations: int = Field(..., description="Total number of violations")
    checked_at: str = Field(..., description="Check timestamp")


class StressTestRequest(BaseModel):
    """Stress test request"""
    portfolio_data: Dict[str, Any] = Field(..., description="Portfolio data")
    scenarios: List[Dict[str, Any]] = Field(..., description="Stress test scenarios")
    include_sensitivity_analysis: bool = Field(True, description="Include sensitivity analysis")


class StressTestResponse(BaseModel):
    """Stress test response"""
    scenarios: List[Dict[str, Any]] = Field(..., description="Stress test results")
    summary: Dict[str, Any] = Field(..., description="Test summary")
    run_at: str = Field(..., description="Test execution timestamp")


# Monitoring Schemas
class SecurityAlert(BaseModel):
    """Security alert model"""
    id: str = Field(..., description="Alert ID")
    type: AlertType = Field(..., description="Alert type")
    severity: AlertSeverity = Field(..., description="Alert severity")
    title: str = Field(..., description="Alert title")
    message: str = Field(..., description="Alert message")
    timestamp: datetime = Field(..., description="Alert timestamp")
    source: str = Field(..., description="Alert source")
    details: Dict[str, Any] = Field(..., description="Alert details")
    acknowledged: bool = Field(False, description="Alert acknowledged status")
    resolved: bool = Field(False, description="Alert resolved status")


class AlertFilter(BaseModel):
    """Alert filter model"""
    severity: Optional[AlertSeverity] = Field(None, description="Filter by severity")
    alert_type: Optional[AlertType] = Field(None, description="Filter by alert type")
    start_date: Optional[datetime] = Field(None, description="Filter start date")
    end_date: Optional[datetime] = Field(None, description="Filter end date")
    source: Optional[str] = Field(None, description="Filter by source")


class SecurityEvent(BaseModel):
    """Security event model"""
    event_type: str = Field(..., description="Event type")
    user_id: Optional[str] = Field(None, description="User ID")
    ip_address: Optional[str] = Field(None, description="IP address")
    resource_type: Optional[str] = Field(None, description="Resource type")
    resource_id: Optional[str] = Field(None, description="Resource ID")
    details: Dict[str, Any] = Field(..., description="Event details")
    timestamp: datetime = Field(..., description="Event timestamp")


class PerformanceMetrics(BaseModel):
    """Performance metrics model"""
    api_response_time: Optional[float] = Field(None, description="API response time in ms")
    database_query_time: Optional[float] = Field(None, description="Database query time in ms")
    memory_usage: Optional[float] = Field(None, description="Memory usage percentage")
    cpu_usage: Optional[float] = Field(None, description="CPU usage percentage")
    error_rate: Optional[float] = Field(None, description="Error rate percentage")
    timestamp: datetime = Field(..., description="Metrics timestamp")


# Penetration Testing Schemas
class PenetrationTestRequest(BaseModel):
    """Penetration test request"""
    target: str = Field(..., description="Target system or application")
    test_type: SecurityTestType = Field(..., description="Type of security test")
    scope: List[str] = Field(..., description="Test scope")
    tools: Optional[List[str]] = Field([], description="Security tools to use")
    duration_hours: Optional[int] = Field(24, description="Test duration in hours")


class SecurityFinding(BaseModel):
    """Security finding model"""
    id: str = Field(..., description="Finding ID")
    type: SecurityTestType = Field(..., description="Test type")
    severity: VulnerabilitySeverity = Field(..., description="Finding severity")
    title: str = Field(..., description="Finding title")
    description: str = Field(..., description="Finding description")
    affected_component: str = Field(..., description="Affected component")
    cve_id: Optional[str] = Field(None, description="CVE ID if applicable")
    cvss_score: Optional[float] = Field(None, description="CVSS score")
    remediation: str = Field(..., description="Remediation steps")
    discovered_at: datetime = Field(..., description="Discovery timestamp")
    status: str = Field("open", description="Finding status")


class PenetrationTestResponse(BaseModel):
    """Penetration test response"""
    target: str = Field(..., description="Target system")
    test_type: SecurityTestType = Field(..., description="Test type")
    scope: List[str] = Field(..., description="Test scope")
    start_time: str = Field(..., description="Test start time")
    end_time: str = Field(..., description="Test end time")
    duration: str = Field(..., description="Test duration")
    findings: List[SecurityFinding] = Field(..., description="Security findings")
    tools_used: List[str] = Field(..., description="Tools used")
    recommendations: List[str] = Field(..., description="Security recommendations")


# Incident Response Schemas
class IncidentResponseRequest(BaseModel):
    """Incident response request"""
    incident_type: str = Field(..., description="Type of incident")
    severity: AlertSeverity = Field(..., description="Incident severity")
    description: str = Field(..., description="Incident description")
    affected_systems: List[str] = Field(..., description="Affected systems")
    initial_impact: str = Field(..., description="Initial impact assessment")


class IncidentResponseResponse(BaseModel):
    """Incident response response"""
    incident_id: str = Field(..., description="Incident ID")
    incident_type: str = Field(..., description="Incident type")
    severity: AlertSeverity = Field(..., description="Incident severity")
    response_team: List[str] = Field(..., description="Response team members")
    procedures: List[str] = Field(..., description="Response procedures")
    status: str = Field("active", description="Incident status")
    created_at: str = Field(..., description="Incident creation timestamp")


# Documentation Schemas
class SecurityDocumentationRequest(BaseModel):
    """Security documentation request"""
    document_type: str = Field(..., description="Type of document")
    customizations: Optional[Dict[str, Any]] = Field({}, description="Document customizations")
    format: str = Field("markdown", description="Document format")


class SecurityDocumentationResponse(BaseModel):
    """Security documentation response"""
    document_type: str = Field(..., description="Document type")
    content: str = Field(..., description="Document content")
    format: str = Field(..., description="Document format")
    generated_at: str = Field(..., description="Generation timestamp")


# Health Check Schemas
class SecurityHealthCheck(BaseModel):
    """Security health check model"""
    authentication_service: str = Field(..., description="Authentication service status")
    encryption_service: str = Field(..., description="Encryption service status")
    compliance_service: str = Field(..., description="Compliance service status")
    risk_management: str = Field(..., description="Risk management status")
    monitoring: str = Field(..., description="Monitoring status")
    timestamp: str = Field(..., description="Health check timestamp")


# Audit Schemas
class AuditEvent(BaseModel):
    """Audit event model"""
    user_id: str = Field(..., description="User ID")
    action: str = Field(..., description="Action performed")
    resource_type: str = Field(..., description="Resource type")
    resource_id: Optional[str] = Field(None, description="Resource ID")
    ip_address: str = Field(..., description="IP address")
    user_agent: Optional[str] = Field(None, description="User agent")
    details: Dict[str, Any] = Field(..., description="Event details")
    timestamp: datetime = Field(..., description="Event timestamp")


class AuditLogRequest(BaseModel):
    """Audit log request"""
    event_data: AuditEvent = Field(..., description="Audit event data")


class AuditLogResponse(BaseModel):
    """Audit log response"""
    event_id: str = Field(..., description="Event ID")
    status: str = Field(..., description="Logging status")
    timestamp: str = Field(..., description="Logging timestamp") 