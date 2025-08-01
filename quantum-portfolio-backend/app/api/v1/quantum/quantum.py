from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import Dict, Any
import structlog

from app.db.session import get_db
from app.services.auth_service import get_current_active_user
from app.models.user import User
from app.services.quantum_service import quantum_optimizer

logger = structlog.get_logger()

router = APIRouter()

@router.get("/status")
async def get_quantum_status():
    """Get quantum computing system status"""
    try:
        status_data = quantum_optimizer.get_quantum_status()
        logger.info("Quantum status retrieved", backend=status_data.get("backend_name"))
        return status_data
    except Exception as e:
        logger.error("Error getting quantum status", error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get quantum status"
        )

@router.get("/circuit/{num_assets}")
async def get_quantum_circuit(
    num_assets: int,
    current_user: User = Depends(get_current_active_user)
):
    """Get quantum circuit visualization for given number of assets"""
    try:
        if num_assets < 1 or num_assets > 20:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Number of assets must be between 1 and 20"
            )
        
        circuit_data = quantum_optimizer.create_quantum_circuit_visualization(num_assets)
        logger.info("Quantum circuit generated", num_assets=num_assets, user_id=current_user.id)
        return circuit_data
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Error generating quantum circuit", error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to generate quantum circuit"
        )

@router.get("/backends")
async def get_available_backends():
    """Get list of available quantum backends"""
    try:
        backends = []
        
        # Add local simulator
        backends.append({
            "name": "qasm_simulator",
            "type": "simulator",
            "qubits": 32,
            "available": True
        })
        
        # Add IBM Quantum backends if available
        if quantum_optimizer.service:
            try:
                available_backends = quantum_optimizer.service.backends()
                for backend in available_backends:
                    if backend.status().operational:
                        backends.append({
                            "name": backend.name(),
                            "type": "quantum",
                            "qubits": backend.configuration().n_qubits,
                            "available": True
                        })
            except Exception as e:
                logger.warning("Failed to get IBM backends", error=str(e))
        
        return {"backends": backends}
    except Exception as e:
        logger.error("Error getting available backends", error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get available backends"
        )

@router.post("/test-circuit")
async def test_quantum_circuit(
    circuit_params: Dict[str, Any],
    current_user: User = Depends(get_current_active_user)
):
    """Test a quantum circuit with given parameters"""
    try:
        num_assets = circuit_params.get("num_assets", 5)
        if num_assets < 1 or num_assets > 10:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Number of assets must be between 1 and 10 for testing"
            )
        
        # Create test circuit
        circuit_data = quantum_optimizer.create_quantum_circuit_visualization(num_assets)
        
        # Add test execution results
        test_result = {
            "circuit": circuit_data,
            "execution_time": 0.5,  # Mock execution time
            "shots": 100,
            "success": True,
            "backend_used": quantum_optimizer.backend.name if quantum_optimizer.backend else "simulator"
        }
        
        logger.info("Quantum circuit test completed", 
                   num_assets=num_assets, 
                   user_id=current_user.id)
        
        return test_result
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Error testing quantum circuit", error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to test quantum circuit"
        ) 
from sqlalchemy.orm import Session
from typing import Dict, Any
import structlog

from app.db.session import get_db
from app.services.auth_service import get_current_active_user
from app.models.user import User
from app.services.quantum_service import quantum_optimizer

logger = structlog.get_logger()

router = APIRouter()

@router.get("/status")
async def get_quantum_status():
    """Get quantum computing system status"""
    try:
        status_data = quantum_optimizer.get_quantum_status()
        logger.info("Quantum status retrieved", backend=status_data.get("backend_name"))
        return status_data
    except Exception as e:
        logger.error("Error getting quantum status", error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get quantum status"
        )

@router.get("/circuit/{num_assets}")
async def get_quantum_circuit(
    num_assets: int,
    current_user: User = Depends(get_current_active_user)
):
    """Get quantum circuit visualization for given number of assets"""
    try:
        if num_assets < 1 or num_assets > 20:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Number of assets must be between 1 and 20"
            )
        
        circuit_data = quantum_optimizer.create_quantum_circuit_visualization(num_assets)
        logger.info("Quantum circuit generated", num_assets=num_assets, user_id=current_user.id)
        return circuit_data
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Error generating quantum circuit", error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to generate quantum circuit"
        )

@router.get("/backends")
async def get_available_backends():
    """Get list of available quantum backends"""
    try:
        backends = []
        
        # Add local simulator
        backends.append({
            "name": "qasm_simulator",
            "type": "simulator",
            "qubits": 32,
            "available": True
        })
        
        # Add IBM Quantum backends if available
        if quantum_optimizer.service:
            try:
                available_backends = quantum_optimizer.service.backends()
                for backend in available_backends:
                    if backend.status().operational:
                        backends.append({
                            "name": backend.name(),
                            "type": "quantum",
                            "qubits": backend.configuration().n_qubits,
                            "available": True
                        })
            except Exception as e:
                logger.warning("Failed to get IBM backends", error=str(e))
        
        return {"backends": backends}
    except Exception as e:
        logger.error("Error getting available backends", error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get available backends"
        )

@router.post("/test-circuit")
async def test_quantum_circuit(
    circuit_params: Dict[str, Any],
    current_user: User = Depends(get_current_active_user)
):
    """Test a quantum circuit with given parameters"""
    try:
        num_assets = circuit_params.get("num_assets", 5)
        if num_assets < 1 or num_assets > 10:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Number of assets must be between 1 and 10 for testing"
            )
        
        # Create test circuit
        circuit_data = quantum_optimizer.create_quantum_circuit_visualization(num_assets)
        
        # Add test execution results
        test_result = {
            "circuit": circuit_data,
            "execution_time": 0.5,  # Mock execution time
            "shots": 100,
            "success": True,
            "backend_used": quantum_optimizer.backend.name if quantum_optimizer.backend else "simulator"
        }
        
        logger.info("Quantum circuit test completed", 
                   num_assets=num_assets, 
                   user_id=current_user.id)
        
        return test_result
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Error testing quantum circuit", error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to test quantum circuit"
        ) 