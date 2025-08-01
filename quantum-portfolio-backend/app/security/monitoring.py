"""
Security Monitoring and Alerting System

This module provides:
- Security incident detection
- Anomaly detection for trading patterns
- Performance monitoring and alerting
- Compliance violation notifications
- Real-time threat detection
- Automated response actions
"""

import asyncio
import json
import numpy as np
import pandas as pd
from typing import Dict, List, Any, Optional, Callable
from datetime import datetime, timedelta
from enum import Enum
import structlog
from dataclasses import dataclass
from collections import deque
import redis.asyncio as redis

logger = structlog.get_logger()

# Redis connection for monitoring data
redis_client = redis.from_url("redis://localhost:6379")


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


@dataclass
class Alert:
    """Alert data structure"""
    id: str
    type: AlertType
    severity: AlertSeverity
    title: str
    message: str
    timestamp: datetime
    source: str
    details: Dict[str, Any]
    acknowledged: bool = False
    resolved: bool = False


class AnomalyDetector:
    """Anomaly detection for various data types"""
    
    def __init__(self):
        self.trading_patterns = deque(maxlen=1000)
        self.user_behavior_patterns = deque(maxlen=1000)
        self.system_performance_patterns = deque(maxlen=1000)
        
        # Anomaly detection thresholds
        self.thresholds = {
            "trading_volume": 3.0,  # Standard deviations
            "price_movement": 2.5,
            "user_activity": 2.0,
            "system_latency": 2.0,
            "error_rate": 2.5
        }
    
    def detect_trading_anomalies(self, trading_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Detect anomalies in trading patterns"""
        anomalies = []
        
        # Volume anomaly detection
        if "volume" in trading_data:
            volume_anomaly = self._detect_volume_anomaly(trading_data["volume"])
            if volume_anomaly:
                anomalies.append(volume_anomaly)
        
        # Price movement anomaly detection
        if "price_change" in trading_data:
            price_anomaly = self._detect_price_anomaly(trading_data["price_change"])
            if price_anomaly:
                anomalies.append(price_anomaly)
        
        # Pattern anomaly detection
        if "trading_pattern" in trading_data:
            pattern_anomaly = self._detect_pattern_anomaly(trading_data["trading_pattern"])
            if pattern_anomaly:
                anomalies.append(pattern_anomaly)
        
        return anomalies
    
    def _detect_volume_anomaly(self, volume: float) -> Optional[Dict[str, Any]]:
        """Detect volume anomalies using statistical methods"""
        if len(self.trading_patterns) < 10:
            self.trading_patterns.append({"volume": volume, "timestamp": datetime.utcnow()})
            return None
        
        volumes = [p["volume"] for p in self.trading_patterns]
        mean_volume = np.mean(volumes)
        std_volume = np.std(volumes)
        
        if std_volume == 0:
            return None
        
        z_score = abs(volume - mean_volume) / std_volume
        
        if z_score > self.thresholds["trading_volume"]:
            return {
                "type": "volume_anomaly",
                "severity": AlertSeverity.WARNING if z_score < 5 else AlertSeverity.CRITICAL,
                "z_score": z_score,
                "current_volume": volume,
                "expected_range": [mean_volume - 2*std_volume, mean_volume + 2*std_volume],
                "timestamp": datetime.utcnow()
            }
        
        return None
    
    def _detect_price_anomaly(self, price_change: float) -> Optional[Dict[str, Any]]:
        """Detect price movement anomalies"""
        if len(self.trading_patterns) < 10:
            return None
        
        price_changes = [p.get("price_change", 0) for p in self.trading_patterns]
        mean_change = np.mean(price_changes)
        std_change = np.std(price_changes)
        
        if std_change == 0:
            return None
        
        z_score = abs(price_change - mean_change) / std_change
        
        if z_score > self.thresholds["price_movement"]:
            return {
                "type": "price_anomaly",
                "severity": AlertSeverity.WARNING if z_score < 4 else AlertSeverity.CRITICAL,
                "z_score": z_score,
                "current_change": price_change,
                "expected_range": [mean_change - 2*std_change, mean_change + 2*std_change],
                "timestamp": datetime.utcnow()
            }
        
        return None
    
    def _detect_pattern_anomaly(self, pattern: str) -> Optional[Dict[str, Any]]:
        """Detect unusual trading patterns"""
        # Simplified pattern detection
        suspicious_patterns = [
            "high_frequency_trading",
            "pump_and_dump",
            "front_running",
            "wash_trading"
        ]
        
        if pattern in suspicious_patterns:
            return {
                "type": "pattern_anomaly",
                "severity": AlertSeverity.CRITICAL,
                "pattern": pattern,
                "timestamp": datetime.utcnow()
            }
        
        return None
    
    def detect_user_behavior_anomalies(self, user_activity: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Detect anomalies in user behavior"""
        anomalies = []
        
        # Login time anomalies
        if "login_time" in user_activity:
            login_anomaly = self._detect_login_anomaly(user_activity)
            if login_anomaly:
                anomalies.append(login_anomaly)
        
        # Activity frequency anomalies
        if "activity_count" in user_activity:
            activity_anomaly = self._detect_activity_anomaly(user_activity)
            if activity_anomaly:
                anomalies.append(activity_anomaly)
        
        # Geographic anomalies
        if "location" in user_activity:
            location_anomaly = self._detect_location_anomaly(user_activity)
            if location_anomaly:
                anomalies.append(location_anomaly)
        
        return anomalies
    
    def _detect_login_anomaly(self, user_activity: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Detect unusual login patterns"""
        login_time = user_activity.get("login_time")
        user_id = user_activity.get("user_id")
        
        # Check for unusual login times (e.g., 2 AM logins)
        hour = login_time.hour if hasattr(login_time, 'hour') else 0
        
        if 0 <= hour <= 4:  # Late night/early morning
            return {
                "type": "login_time_anomaly",
                "severity": AlertSeverity.WARNING,
                "user_id": user_id,
                "login_time": login_time,
                "reason": "Unusual login time",
                "timestamp": datetime.utcnow()
            }
        
        return None
    
    def _detect_activity_anomaly(self, user_activity: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Detect unusual activity frequency"""
        activity_count = user_activity.get("activity_count", 0)
        user_id = user_activity.get("user_id")
        
        # Check for unusually high activity
        if activity_count > 100:  # Threshold for high activity
            return {
                "type": "activity_frequency_anomaly",
                "severity": AlertSeverity.WARNING,
                "user_id": user_id,
                "activity_count": activity_count,
                "reason": "Unusually high activity",
                "timestamp": datetime.utcnow()
            }
        
        return None
    
    def _detect_location_anomaly(self, user_activity: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Detect geographic anomalies"""
        current_location = user_activity.get("location")
        user_id = user_activity.get("user_id")
        
        # This would typically compare with user's usual locations
        # For now, just check for known suspicious locations
        suspicious_locations = ["unknown", "vpn", "tor"]
        
        if current_location in suspicious_locations:
            return {
                "type": "location_anomaly",
                "severity": AlertSeverity.WARNING,
                "user_id": user_id,
                "location": current_location,
                "reason": "Suspicious location",
                "timestamp": datetime.utcnow()
            }
        
        return None


class SecurityMonitor:
    """Security incident detection and monitoring"""
    
    def __init__(self):
        self.security_events = deque(maxlen=10000)
        self.threat_indicators = []
        self.incident_response_actions = []
        
        # Security thresholds
        self.security_thresholds = {
            "failed_login_attempts": 5,
            "suspicious_ip_requests": 100,
            "data_access_anomalies": 10,
            "api_rate_limit_violations": 50
        }
    
    def detect_security_incidents(self, security_event: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Detect security incidents from events"""
        incidents = []
        
        # Add event to history
        self.security_events.append(security_event)
        
        # Check for brute force attacks
        brute_force_incident = self._detect_brute_force_attack(security_event)
        if brute_force_incident:
            incidents.append(brute_force_incident)
        
        # Check for suspicious IP activity
        ip_incident = self._detect_suspicious_ip_activity(security_event)
        if ip_incident:
            incidents.append(ip_incident)
        
        # Check for data access anomalies
        data_access_incident = self._detect_data_access_anomaly(security_event)
        if data_access_incident:
            incidents.append(data_access_incident)
        
        # Check for API abuse
        api_abuse_incident = self._detect_api_abuse(security_event)
        if api_abuse_incident:
            incidents.append(api_abuse_incident)
        
        return incidents
    
    def _detect_brute_force_attack(self, event: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Detect brute force login attempts"""
        if event.get("event_type") != "login_attempt":
            return None
        
        user_id = event.get("user_id")
        ip_address = event.get("ip_address")
        success = event.get("success", False)
        
        if success:
            return None
        
        # Count recent failed attempts for this user/IP
        recent_failures = sum(
            1 for e in self.security_events
            if (e.get("event_type") == "login_attempt" and
                e.get("user_id") == user_id and
                e.get("ip_address") == ip_address and
                not e.get("success", False) and
                e.get("timestamp", datetime.utcnow()) > datetime.utcnow() - timedelta(minutes=15))
        )
        
        if recent_failures >= self.security_thresholds["failed_login_attempts"]:
            return {
                "type": "brute_force_attack",
                "severity": AlertSeverity.CRITICAL,
                "user_id": user_id,
                "ip_address": ip_address,
                "failed_attempts": recent_failures,
                "timestamp": datetime.utcnow()
            }
        
        return None
    
    def _detect_suspicious_ip_activity(self, event: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Detect suspicious IP activity"""
        ip_address = event.get("ip_address")
        
        if not ip_address:
            return None
        
        # Count requests from this IP
        recent_requests = sum(
            1 for e in self.security_events
            if (e.get("ip_address") == ip_address and
                e.get("timestamp", datetime.utcnow()) > datetime.utcnow() - timedelta(minutes=5))
        )
        
        if recent_requests >= self.security_thresholds["suspicious_ip_requests"]:
            return {
                "type": "suspicious_ip_activity",
                "severity": AlertSeverity.WARNING,
                "ip_address": ip_address,
                "request_count": recent_requests,
                "timestamp": datetime.utcnow()
            }
        
        return None
    
    def _detect_data_access_anomaly(self, event: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Detect unusual data access patterns"""
        if event.get("event_type") != "data_access":
            return None
        
        user_id = event.get("user_id")
        data_type = event.get("data_type")
        
        # Count recent data access by this user
        recent_access = sum(
            1 for e in self.security_events
            if (e.get("event_type") == "data_access" and
                e.get("user_id") == user_id and
                e.get("timestamp", datetime.utcnow()) > datetime.utcnow() - timedelta(hours=1))
        )
        
        if recent_access >= self.security_thresholds["data_access_anomalies"]:
            return {
                "type": "data_access_anomaly",
                "severity": AlertSeverity.WARNING,
                "user_id": user_id,
                "data_type": data_type,
                "access_count": recent_access,
                "timestamp": datetime.utcnow()
            }
        
        return None
    
    def _detect_api_abuse(self, event: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Detect API abuse patterns"""
        if event.get("event_type") != "api_request":
            return None
        
        user_id = event.get("user_id")
        endpoint = event.get("endpoint")
        
        # Count recent API requests by this user
        recent_requests = sum(
            1 for e in self.security_events
            if (e.get("event_type") == "api_request" and
                e.get("user_id") == user_id and
                e.get("timestamp", datetime.utcnow()) > datetime.utcnow() - timedelta(minutes=1))
        )
        
        if recent_requests >= self.security_thresholds["api_rate_limit_violations"]:
            return {
                "type": "api_abuse",
                "severity": AlertSeverity.WARNING,
                "user_id": user_id,
                "endpoint": endpoint,
                "request_count": recent_requests,
                "timestamp": datetime.utcnow()
            }
        
        return None


class PerformanceMonitor:
    """Performance monitoring and alerting"""
    
    def __init__(self):
        self.performance_metrics = deque(maxlen=1000)
        self.performance_thresholds = {
            "api_response_time": 1000,  # milliseconds
            "database_query_time": 500,
            "memory_usage": 80,  # percentage
            "cpu_usage": 80,
            "error_rate": 5  # percentage
        }
    
    def monitor_performance(self, metrics: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Monitor system performance and detect issues"""
        issues = []
        
        # Add metrics to history
        self.performance_metrics.append({
            **metrics,
            "timestamp": datetime.utcnow()
        })
        
        # Check API response time
        if "api_response_time" in metrics:
            response_time_issue = self._check_response_time(metrics["api_response_time"])
            if response_time_issue:
                issues.append(response_time_issue)
        
        # Check database performance
        if "database_query_time" in metrics:
            db_issue = self._check_database_performance(metrics["database_query_time"])
            if db_issue:
                issues.append(db_issue)
        
        # Check system resources
        if "memory_usage" in metrics:
            memory_issue = self._check_memory_usage(metrics["memory_usage"])
            if memory_issue:
                issues.append(memory_issue)
        
        if "cpu_usage" in metrics:
            cpu_issue = self._check_cpu_usage(metrics["cpu_usage"])
            if cpu_issue:
                issues.append(cpu_issue)
        
        # Check error rates
        if "error_rate" in metrics:
            error_issue = self._check_error_rate(metrics["error_rate"])
            if error_issue:
                issues.append(error_issue)
        
        return issues
    
    def _check_response_time(self, response_time: float) -> Optional[Dict[str, Any]]:
        """Check API response time"""
        if response_time > self.performance_thresholds["api_response_time"]:
            return {
                "type": "high_response_time",
                "severity": AlertSeverity.WARNING,
                "current_value": response_time,
                "threshold": self.performance_thresholds["api_response_time"],
                "timestamp": datetime.utcnow()
            }
        return None
    
    def _check_database_performance(self, query_time: float) -> Optional[Dict[str, Any]]:
        """Check database query performance"""
        if query_time > self.performance_thresholds["database_query_time"]:
            return {
                "type": "slow_database_queries",
                "severity": AlertSeverity.WARNING,
                "current_value": query_time,
                "threshold": self.performance_thresholds["database_query_time"],
                "timestamp": datetime.utcnow()
            }
        return None
    
    def _check_memory_usage(self, memory_usage: float) -> Optional[Dict[str, Any]]:
        """Check memory usage"""
        if memory_usage > self.performance_thresholds["memory_usage"]:
            return {
                "type": "high_memory_usage",
                "severity": AlertSeverity.WARNING,
                "current_value": memory_usage,
                "threshold": self.performance_thresholds["memory_usage"],
                "timestamp": datetime.utcnow()
            }
        return None
    
    def _check_cpu_usage(self, cpu_usage: float) -> Optional[Dict[str, Any]]:
        """Check CPU usage"""
        if cpu_usage > self.performance_thresholds["cpu_usage"]:
            return {
                "type": "high_cpu_usage",
                "severity": AlertSeverity.WARNING,
                "current_value": cpu_usage,
                "threshold": self.performance_thresholds["cpu_usage"],
                "timestamp": datetime.utcnow()
            }
        return None
    
    def _check_error_rate(self, error_rate: float) -> Optional[Dict[str, Any]]:
        """Check error rate"""
        if error_rate > self.performance_thresholds["error_rate"]:
            return {
                "type": "high_error_rate",
                "severity": AlertSeverity.ERROR,
                "current_value": error_rate,
                "threshold": self.performance_thresholds["error_rate"],
                "timestamp": datetime.utcnow()
            }
        return None


class AlertManager:
    """Alert management and notification system"""
    
    def __init__(self):
        self.alerts: List[Alert] = []
        self.alert_handlers: Dict[AlertType, List[Callable]] = {}
        self.notification_channels = {
            "email": self._send_email_alert,
            "slack": self._send_slack_alert,
            "sms": self._send_sms_alert,
            "webhook": self._send_webhook_alert
        }
    
    async def create_alert(self, alert_data: Dict[str, Any]) -> Alert:
        """Create and store a new alert"""
        alert = Alert(
            id=f"alert_{datetime.utcnow().timestamp()}",
            type=alert_data["type"],
            severity=alert_data["severity"],
            title=alert_data["title"],
            message=alert_data["message"],
            timestamp=datetime.utcnow(),
            source=alert_data.get("source", "system"),
            details=alert_data.get("details", {})
        )
        
        self.alerts.append(alert)
        
        # Trigger alert handlers
        await self._trigger_alert_handlers(alert)
        
        # Send notifications
        await self._send_notifications(alert)
        
        logger.info("Alert created", alert_id=alert.id, type=alert.type, severity=alert.severity)
        
        return alert
    
    async def _trigger_alert_handlers(self, alert: Alert):
        """Trigger registered alert handlers"""
        handlers = self.alert_handlers.get(alert.type, [])
        
        for handler in handlers:
            try:
                await handler(alert)
            except Exception as e:
                logger.error("Alert handler failed", handler=str(handler), error=str(e))
    
    async def _send_notifications(self, alert: Alert):
        """Send notifications through configured channels"""
        # Determine notification channels based on severity
        channels = self._get_notification_channels(alert.severity)
        
        for channel in channels:
            if channel in self.notification_channels:
                try:
                    await self.notification_channels[channel](alert)
                except Exception as e:
                    logger.error("Notification failed", channel=channel, error=str(e))
    
    def _get_notification_channels(self, severity: AlertSeverity) -> List[str]:
        """Get notification channels based on severity"""
        if severity == AlertSeverity.CRITICAL:
            return ["email", "slack", "sms", "webhook"]
        elif severity == AlertSeverity.ERROR:
            return ["email", "slack", "webhook"]
        elif severity == AlertSeverity.WARNING:
            return ["email", "slack"]
        else:
            return ["email"]
    
    async def _send_email_alert(self, alert: Alert):
        """Send email alert"""
        # Implementation would integrate with email service
        logger.info("Email alert sent", alert_id=alert.id, recipient="admin@company.com")
    
    async def _send_slack_alert(self, alert: Alert):
        """Send Slack alert"""
        # Implementation would integrate with Slack API
        logger.info("Slack alert sent", alert_id=alert.id, channel="#alerts")
    
    async def _send_sms_alert(self, alert: Alert):
        """Send SMS alert"""
        # Implementation would integrate with SMS service
        logger.info("SMS alert sent", alert_id=alert.id, recipient="+1234567890")
    
    async def _send_webhook_alert(self, alert: Alert):
        """Send webhook alert"""
        # Implementation would send HTTP POST to webhook URL
        logger.info("Webhook alert sent", alert_id=alert.id, webhook_url="https://webhook.url")
    
    def register_alert_handler(self, alert_type: AlertType, handler: Callable):
        """Register an alert handler"""
        if alert_type not in self.alert_handlers:
            self.alert_handlers[alert_type] = []
        
        self.alert_handlers[alert_type].append(handler)
        logger.info("Alert handler registered", alert_type=alert_type, handler=str(handler))
    
    def get_alerts(self, severity: Optional[AlertSeverity] = None, 
                   alert_type: Optional[AlertType] = None,
                   limit: int = 100) -> List[Alert]:
        """Get alerts with optional filtering"""
        filtered_alerts = self.alerts
        
        if severity:
            filtered_alerts = [a for a in filtered_alerts if a.severity == severity]
        
        if alert_type:
            filtered_alerts = [a for a in filtered_alerts if a.type == alert_type]
        
        # Sort by timestamp (newest first)
        filtered_alerts.sort(key=lambda x: x.timestamp, reverse=True)
        
        return filtered_alerts[:limit]
    
    async def acknowledge_alert(self, alert_id: str, user_id: str):
        """Acknowledge an alert"""
        for alert in self.alerts:
            if alert.id == alert_id:
                alert.acknowledged = True
                logger.info("Alert acknowledged", alert_id=alert_id, user_id=user_id)
                break
    
    async def resolve_alert(self, alert_id: str, user_id: str, resolution_notes: str = ""):
        """Resolve an alert"""
        for alert in self.alerts:
            if alert.id == alert_id:
                alert.resolved = True
                alert.details["resolution_notes"] = resolution_notes
                alert.details["resolved_by"] = user_id
                alert.details["resolved_at"] = datetime.utcnow().isoformat()
                logger.info("Alert resolved", alert_id=alert_id, user_id=user_id)
                break


class MonitoringService:
    """Main monitoring service that coordinates all monitoring components"""
    
    def __init__(self):
        self.anomaly_detector = AnomalyDetector()
        self.security_monitor = SecurityMonitor()
        self.performance_monitor = PerformanceMonitor()
        self.alert_manager = AlertManager()
        
        # Start monitoring tasks
        self.monitoring_active = True
    
    async def start_monitoring(self):
        """Start the monitoring service"""
        self.monitoring_active = True
        
        # Start background monitoring tasks
        asyncio.create_task(self._monitor_trading_patterns())
        asyncio.create_task(self._monitor_security_events())
        asyncio.create_task(self._monitor_performance_metrics())
        
        logger.info("Monitoring service started")
    
    async def stop_monitoring(self):
        """Stop the monitoring service"""
        self.monitoring_active = False
        logger.info("Monitoring service stopped")
    
    async def _monitor_trading_patterns(self):
        """Monitor trading patterns for anomalies"""
        while self.monitoring_active:
            try:
                # Get latest trading data from Redis
                trading_data = await redis_client.get("latest_trading_data")
                
                if trading_data:
                    data = json.loads(trading_data)
                    anomalies = self.anomaly_detector.detect_trading_anomalies(data)
                    
                    for anomaly in anomalies:
                        await self.alert_manager.create_alert({
                            "type": AlertType.TRADING_ANOMALY,
                            "severity": anomaly["severity"],
                            "title": f"Trading Anomaly Detected: {anomaly['type']}",
                            "message": f"Anomaly detected in trading patterns: {anomaly}",
                            "source": "trading_monitor",
                            "details": anomaly
                        })
                
                await asyncio.sleep(30)  # Check every 30 seconds
                
            except Exception as e:
                logger.error("Trading pattern monitoring error", error=str(e))
                await asyncio.sleep(60)
    
    async def _monitor_security_events(self):
        """Monitor security events for incidents"""
        while self.monitoring_active:
            try:
                # Get latest security events from Redis
                security_events = await redis_client.lrange("security_events", 0, 10)
                
                for event_data in security_events:
                    event = json.loads(event_data)
                    incidents = self.security_monitor.detect_security_incidents(event)
                    
                    for incident in incidents:
                        await self.alert_manager.create_alert({
                            "type": AlertType.SECURITY_INCIDENT,
                            "severity": incident["severity"],
                            "title": f"Security Incident: {incident['type']}",
                            "message": f"Security incident detected: {incident}",
                            "source": "security_monitor",
                            "details": incident
                        })
                
                await asyncio.sleep(10)  # Check every 10 seconds
                
            except Exception as e:
                logger.error("Security monitoring error", error=str(e))
                await asyncio.sleep(30)
    
    async def _monitor_performance_metrics(self):
        """Monitor system performance metrics"""
        while self.monitoring_active:
            try:
                # Get latest performance metrics from Redis
                performance_data = await redis_client.get("latest_performance_metrics")
                
                if performance_data:
                    metrics = json.loads(performance_data)
                    issues = self.performance_monitor.monitor_performance(metrics)
                    
                    for issue in issues:
                        await self.alert_manager.create_alert({
                            "type": AlertType.PERFORMANCE_ISSUE,
                            "severity": issue["severity"],
                            "title": f"Performance Issue: {issue['type']}",
                            "message": f"Performance issue detected: {issue}",
                            "source": "performance_monitor",
                            "details": issue
                        })
                
                await asyncio.sleep(60)  # Check every minute
                
            except Exception as e:
                logger.error("Performance monitoring error", error=str(e))
                await asyncio.sleep(120)
    
    async def process_security_event(self, event: Dict[str, Any]):
        """Process a security event"""
        incidents = self.security_monitor.detect_security_incidents(event)
        
        for incident in incidents:
            await self.alert_manager.create_alert({
                "type": AlertType.SECURITY_INCIDENT,
                "severity": incident["severity"],
                "title": f"Security Incident: {incident['type']}",
                "message": f"Security incident detected: {incident}",
                "source": "security_monitor",
                "details": incident
            })
    
    async def process_trading_data(self, trading_data: Dict[str, Any]):
        """Process trading data for anomalies"""
        anomalies = self.anomaly_detector.detect_trading_anomalies(trading_data)
        
        for anomaly in anomalies:
            await self.alert_manager.create_alert({
                "type": AlertType.TRADING_ANOMALY,
                "severity": anomaly["severity"],
                "title": f"Trading Anomaly: {anomaly['type']}",
                "message": f"Trading anomaly detected: {anomaly}",
                "source": "trading_monitor",
                "details": anomaly
            })
    
    async def process_performance_metrics(self, metrics: Dict[str, Any]):
        """Process performance metrics"""
        issues = self.performance_monitor.monitor_performance(metrics)
        
        for issue in issues:
            await self.alert_manager.create_alert({
                "type": AlertType.PERFORMANCE_ISSUE,
                "severity": issue["severity"],
                "title": f"Performance Issue: {issue['type']}",
                "message": f"Performance issue detected: {issue}",
                "source": "performance_monitor",
                "details": issue
            })


# Global instance
monitoring_service = MonitoringService() 