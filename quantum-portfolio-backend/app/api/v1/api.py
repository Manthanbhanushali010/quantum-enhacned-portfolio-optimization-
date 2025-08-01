from fastapi import APIRouter
from app.api.v1 import auth, optimize, portfolio, quantum, market, risk
from app.api.v1.ml import router as ml_router
from app.api.v1.security import router as security_router

api_router = APIRouter()

# Include all API routers
api_router.include_router(auth.router, prefix="/auth", tags=["authentication"])
api_router.include_router(optimize.router, prefix="/optimize", tags=["optimization"])
api_router.include_router(portfolio.router, prefix="/portfolio", tags=["portfolio"])
api_router.include_router(quantum.router, prefix="/quantum", tags=["quantum"])
api_router.include_router(market.router, prefix="/market", tags=["market"])
api_router.include_router(risk.router, prefix="/risk", tags=["risk"])
api_router.include_router(ml_router, tags=["machine_learning"])
api_router.include_router(security_router, tags=["security"]) 
