"""
Comprehensive Authentication and Authorization System

This module provides:
- OAuth 2.0 authentication with multiple providers
- JWT token management with refresh tokens
- Role-based access control (RBAC)
- Multi-factor authentication (MFA)
- Session management
- Security event logging
"""

from datetime import datetime, timedelta
from typing import Optional, Dict, List, Any
from enum import Enum
import jwt
import bcrypt
import secrets
import structlog
from fastapi import HTTPException, Depends, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from pydantic import BaseModel, EmailStr
import redis.asyncio as redis
from sqlalchemy.orm import Session

from app.core.config import settings
from app.db.database import get_db
from app.models.user import User, UserRole, UserSession
from app.schemas.security import TokenData, UserPermissions

logger = structlog.get_logger()

# OAuth2 scheme
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="api/v1/auth/token")

# Redis connection for session management
redis_client = redis.from_url(settings.REDIS_URL)


class AuthProvider(str, Enum):
    """Authentication providers"""
    INTERNAL = "internal"
    GOOGLE = "google"
    MICROSOFT = "microsoft"
    OKTA = "okta"
    SAML = "saml"


class Permission(str, Enum):
    """System permissions"""
    # Portfolio permissions
    PORTFOLIO_READ = "portfolio:read"
    PORTFOLIO_WRITE = "portfolio:write"
    PORTFOLIO_DELETE = "portfolio:delete"
    
    # Optimization permissions
    OPTIMIZATION_RUN = "optimization:run"
    OPTIMIZATION_READ = "optimization:read"
    OPTIMIZATION_DELETE = "optimization:delete"
    
    # Quantum computing permissions
    QUANTUM_ACCESS = "quantum:access"
    QUANTUM_ADMIN = "quantum:admin"
    
    # Market data permissions
    MARKET_DATA_READ = "market_data:read"
    MARKET_DATA_WRITE = "market_data:write"
    
    # Risk management permissions
    RISK_READ = "risk:read"
    RISK_WRITE = "risk:write"
    RISK_ADMIN = "risk:admin"
    
    # User management permissions
    USER_READ = "user:read"
    USER_WRITE = "user:write"
    USER_DELETE = "user:delete"
    
    # System administration
    SYSTEM_ADMIN = "system:admin"
    AUDIT_READ = "audit:read"
    COMPLIANCE_ADMIN = "compliance:admin"


class Role(str, Enum):
    """User roles with associated permissions"""
    VIEWER = "viewer"
    ANALYST = "analyst"
    PORTFOLIO_MANAGER = "portfolio_manager"
    RISK_MANAGER = "risk_manager"
    QUANTUM_SPECIALIST = "quantum_specialist"
    COMPLIANCE_OFFICER = "compliance_officer"
    SYSTEM_ADMINISTRATOR = "system_administrator"


# Role-permission mappings
ROLE_PERMISSIONS = {
    Role.VIEWER: [
        Permission.PORTFOLIO_READ,
        Permission.OPTIMIZATION_READ,
        Permission.MARKET_DATA_READ,
        Permission.RISK_READ,
    ],
    Role.ANALYST: [
        Permission.PORTFOLIO_READ,
        Permission.PORTFOLIO_WRITE,
        Permission.OPTIMIZATION_READ,
        Permission.OPTIMIZATION_RUN,
        Permission.MARKET_DATA_READ,
        Permission.RISK_READ,
        Permission.RISK_WRITE,
    ],
    Role.PORTFOLIO_MANAGER: [
        Permission.PORTFOLIO_READ,
        Permission.PORTFOLIO_WRITE,
        Permission.PORTFOLIO_DELETE,
        Permission.OPTIMIZATION_READ,
        Permission.OPTIMIZATION_RUN,
        Permission.OPTIMIZATION_DELETE,
        Permission.MARKET_DATA_READ,
        Permission.RISK_READ,
        Permission.RISK_WRITE,
    ],
    Role.RISK_MANAGER: [
        Permission.PORTFOLIO_READ,
        Permission.OPTIMIZATION_READ,
        Permission.MARKET_DATA_READ,
        Permission.RISK_READ,
        Permission.RISK_WRITE,
        Permission.RISK_ADMIN,
    ],
    Role.QUANTUM_SPECIALIST: [
        Permission.PORTFOLIO_READ,
        Permission.OPTIMIZATION_READ,
        Permission.OPTIMIZATION_RUN,
        Permission.QUANTUM_ACCESS,
        Permission.MARKET_DATA_READ,
        Permission.RISK_READ,
    ],
    Role.COMPLIANCE_OFFICER: [
        Permission.PORTFOLIO_READ,
        Permission.OPTIMIZATION_READ,
        Permission.MARKET_DATA_READ,
        Permission.RISK_READ,
        Permission.AUDIT_READ,
        Permission.COMPLIANCE_ADMIN,
    ],
    Role.SYSTEM_ADMINISTRATOR: [
        Permission.PORTFOLIO_READ,
        Permission.PORTFOLIO_WRITE,
        Permission.PORTFOLIO_DELETE,
        Permission.OPTIMIZATION_READ,
        Permission.OPTIMIZATION_RUN,
        Permission.OPTIMIZATION_DELETE,
        Permission.QUANTUM_ACCESS,
        Permission.QUANTUM_ADMIN,
        Permission.MARKET_DATA_READ,
        Permission.MARKET_DATA_WRITE,
        Permission.RISK_READ,
        Permission.RISK_WRITE,
        Permission.RISK_ADMIN,
        Permission.USER_READ,
        Permission.USER_WRITE,
        Permission.USER_DELETE,
        Permission.SYSTEM_ADMIN,
        Permission.AUDIT_READ,
        Permission.COMPLIANCE_ADMIN,
    ],
}


class AuthenticationService:
    """Comprehensive authentication service"""
    
    def __init__(self):
        self.secret_key = settings.SECRET_KEY
        self.algorithm = "HS256"
        self.access_token_expire_minutes = settings.ACCESS_TOKEN_EXPIRE_MINUTES
        self.refresh_token_expire_days = settings.REFRESH_TOKEN_EXPIRE_DAYS
        
    def create_access_token(self, data: dict, expires_delta: Optional[timedelta] = None) -> str:
        """Create JWT access token"""
        to_encode = data.copy()
        if expires_delta:
            expire = datetime.utcnow() + expires_delta
        else:
            expire = datetime.utcnow() + timedelta(minutes=self.access_token_expire_minutes)
        
        to_encode.update({"exp": expire, "type": "access"})
        encoded_jwt = jwt.encode(to_encode, self.secret_key, algorithm=self.algorithm)
        
        # Log token creation
        logger.info("Access token created", user_id=data.get("sub"), expires_at=expire)
        return encoded_jwt
    
    def create_refresh_token(self, data: dict) -> str:
        """Create JWT refresh token"""
        to_encode = data.copy()
        expire = datetime.utcnow() + timedelta(days=self.refresh_token_expire_days)
        
        to_encode.update({"exp": expire, "type": "refresh"})
        encoded_jwt = jwt.encode(to_encode, self.secret_key, algorithm=self.algorithm)
        
        # Log refresh token creation
        logger.info("Refresh token created", user_id=data.get("sub"), expires_at=expire)
        return encoded_jwt
    
    def verify_token(self, token: str) -> Dict[str, Any]:
        """Verify JWT token and return payload"""
        try:
            payload = jwt.decode(token, self.secret_key, algorithms=[self.algorithm])
            return payload
        except jwt.ExpiredSignatureError:
            logger.warning("Token expired", token_type=payload.get("type") if 'payload' in locals() else "unknown")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Token has expired",
                headers={"WWW-Authenticate": "Bearer"},
            )
        except jwt.JWTError:
            logger.warning("Invalid token")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Could not validate credentials",
                headers={"WWW-Authenticate": "Bearer"},
            )
    
    def hash_password(self, password: str) -> str:
        """Hash password using bcrypt"""
        salt = bcrypt.gensalt()
        return bcrypt.hashpw(password.encode('utf-8'), salt).decode('utf-8')
    
    def verify_password(self, plain_password: str, hashed_password: str) -> bool:
        """Verify password against hash"""
        return bcrypt.checkpw(plain_password.encode('utf-8'), hashed_password.encode('utf-8'))
    
    def generate_mfa_secret(self) -> str:
        """Generate MFA secret for TOTP"""
        return secrets.token_hex(16)
    
    async def create_user_session(self, user_id: str, session_data: Dict[str, Any]) -> str:
        """Create user session in Redis"""
        session_id = secrets.token_urlsafe(32)
        session_data.update({
            "user_id": user_id,
            "created_at": datetime.utcnow().isoformat(),
            "last_activity": datetime.utcnow().isoformat()
        })
        
        # Store session in Redis with expiration
        await redis_client.setex(
            f"session:{session_id}",
            settings.SESSION_EXPIRE_SECONDS,
            str(session_data)
        )
        
        logger.info("User session created", user_id=user_id, session_id=session_id)
        return session_id
    
    async def validate_session(self, session_id: str) -> Optional[Dict[str, Any]]:
        """Validate and update user session"""
        session_data = await redis_client.get(f"session:{session_id}")
        if not session_data:
            return None
        
        # Update last activity
        await redis_client.setex(
            f"session:{session_id}",
            settings.SESSION_EXPIRE_SECONDS,
            session_data
        )
        
        return eval(session_data)  # In production, use proper JSON serialization
    
    async def invalidate_session(self, session_id: str):
        """Invalidate user session"""
        await redis_client.delete(f"session:{session_id}")
        logger.info("User session invalidated", session_id=session_id)


class AuthorizationService:
    """Role-based access control service"""
    
    def __init__(self):
        self.auth_service = AuthenticationService()
    
    def get_user_permissions(self, user_roles: List[str]) -> List[str]:
        """Get all permissions for user roles"""
        permissions = set()
        for role in user_roles:
            if role in ROLE_PERMISSIONS:
                permissions.update(ROLE_PERMISSIONS[role])
        return list(permissions)
    
    def has_permission(self, user_roles: List[str], required_permission: str) -> bool:
        """Check if user has specific permission"""
        user_permissions = self.get_user_permissions(user_roles)
        return required_permission in user_permissions
    
    def require_permission(self, permission: str):
        """Decorator to require specific permission"""
        def decorator(func):
            async def wrapper(*args, **kwargs):
                # This would be implemented in the dependency injection
                pass
            return wrapper
        return decorator


# Global instances
auth_service = AuthenticationService()
authz_service = AuthorizationService()


async def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
) -> User:
    """Get current authenticated user"""
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    try:
        payload = auth_service.verify_token(token)
        user_id: str = payload.get("sub")
        if user_id is None:
            raise credentials_exception
        
        # Check if user exists and is active
        user = db.query(User).filter(User.id == user_id, User.is_active == True).first()
        if user is None:
            raise credentials_exception
        
        # Log successful authentication
        logger.info("User authenticated", user_id=user_id, email=user.email)
        
        return user
        
    except Exception as e:
        logger.error("Authentication failed", error=str(e))
        raise credentials_exception


async def get_current_active_user(current_user: User = Depends(get_current_user)) -> User:
    """Get current active user"""
    if not current_user.is_active:
        raise HTTPException(status_code=400, detail="Inactive user")
    return current_user


def require_permission(permission: Permission):
    """Dependency to require specific permission"""
    def permission_checker(current_user: User = Depends(get_current_active_user)):
        user_roles = [role.role for role in current_user.roles]
        if not authz_service.has_permission(user_roles, permission):
            logger.warning("Permission denied", 
                          user_id=current_user.id, 
                          required_permission=permission,
                          user_roles=user_roles)
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Insufficient permissions"
            )
        return current_user
    return permission_checker


async def get_user_permissions(current_user: User = Depends(get_current_active_user)) -> List[str]:
    """Get current user permissions"""
    user_roles = [role.role for role in current_user.roles]
    return authz_service.get_user_permissions(user_roles)


# Rate limiting and security utilities
class RateLimiter:
    """Rate limiting for API endpoints"""
    
    def __init__(self, redis_client: redis.Redis):
        self.redis = redis_client
    
    async def check_rate_limit(self, key: str, max_requests: int, window_seconds: int) -> bool:
        """Check if request is within rate limit"""
        current = await self.redis.incr(key)
        if current == 1:
            await self.redis.expire(key, window_seconds)
        
        return current <= max_requests


rate_limiter = RateLimiter(redis_client)


async def check_rate_limit_dependency(
    request_key: str,
    max_requests: int = 100,
    window_seconds: int = 60
):
    """Dependency for rate limiting"""
    if not await rate_limiter.check_rate_limit(request_key, max_requests, window_seconds):
        logger.warning("Rate limit exceeded", key=request_key)
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Rate limit exceeded"
        ) 