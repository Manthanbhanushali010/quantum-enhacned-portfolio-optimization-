from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends, HTTPException
from typing import Dict, List, Optional
import json
import structlog
import asyncio
from datetime import datetime

from app.services.auth_service import auth_service
from app.db.session import get_db
from app.models.user import User

logger = structlog.get_logger()

router = APIRouter()

class ConnectionManager:
    def __init__(self):
        self.active_connections: Dict[str, WebSocket] = {}
        self.user_connections: Dict[int, List[str]] = {}
    
    async def connect(self, websocket: WebSocket, user_id: int, connection_id: str):
        await websocket.accept()
        self.active_connections[connection_id] = websocket
        
        if user_id not in self.user_connections:
            self.user_connections[user_id] = []
        self.user_connections[user_id].append(connection_id)
        
        logger.info("WebSocket connected", user_id=user_id, connection_id=connection_id)
    
    def disconnect(self, connection_id: str, user_id: int):
        if connection_id in self.active_connections:
            del self.active_connections[connection_id]
        
        if user_id in self.user_connections:
            if connection_id in self.user_connections[user_id]:
                self.user_connections[user_id].remove(connection_id)
            if not self.user_connections[user_id]:
                del self.user_connections[user_id]
        
        logger.info("WebSocket disconnected", user_id=user_id, connection_id=connection_id)
    
    async def send_personal_message(self, message: dict, connection_id: str):
        if connection_id in self.active_connections:
            try:
                await self.active_connections[connection_id].send_text(json.dumps(message))
            except Exception as e:
                logger.error("Error sending personal message", connection_id=connection_id, error=str(e))
                self.disconnect(connection_id, None)
    
    async def send_to_user(self, message: dict, user_id: int):
        if user_id in self.user_connections:
            for connection_id in self.user_connections[user_id]:
                await self.send_personal_message(message, connection_id)
    
    async def broadcast(self, message: dict):
        for connection_id in list(self.active_connections.keys()):
            await self.send_personal_message(message, connection_id)

manager = ConnectionManager()

async def get_user_from_token(token: str) -> Optional[User]:
    """Get user from JWT token"""
    try:
        db = next(get_db())
        user = auth_service.get_current_user(db, token)
        return user
    except Exception as e:
        logger.error("Error getting user from token", error=str(e))
        return None

@router.websocket("/optimization/{user_id}")
async def websocket_optimization_endpoint(
    websocket: WebSocket,
    user_id: int,
    token: Optional[str] = None
):
    """WebSocket endpoint for optimization updates"""
    connection_id = f"opt_{user_id}_{datetime.now().timestamp()}"
    
    try:
        # Authenticate user
        if not token:
            await websocket.close(code=4001, reason="Authentication required")
            return
        
        user = await get_user_from_token(token)
        if not user or user.id != user_id:
            await websocket.close(code=4001, reason="Invalid authentication")
            return
        
        await manager.connect(websocket, user_id, connection_id)
        
        # Send initial connection message
        await manager.send_personal_message({
            "type": "connection_established",
            "user_id": user_id,
            "connection_id": connection_id,
            "timestamp": datetime.now().isoformat()
        }, connection_id)
        
        # Keep connection alive and handle messages
        while True:
            try:
                data = await websocket.receive_text()
                message = json.loads(data)
                
                # Handle different message types
                if message.get("type") == "ping":
                    await manager.send_personal_message({
                        "type": "pong",
                        "timestamp": datetime.now().isoformat()
                    }, connection_id)
                
                elif message.get("type") == "subscribe_optimization":
                    optimization_id = message.get("optimization_id")
                    if optimization_id:
                        await manager.send_personal_message({
                            "type": "subscription_confirmed",
                            "optimization_id": optimization_id,
                            "timestamp": datetime.now().isoformat()
                        }, connection_id)
                
                elif message.get("type") == "unsubscribe_optimization":
                    optimization_id = message.get("optimization_id")
                    if optimization_id:
                        await manager.send_personal_message({
                            "type": "unsubscription_confirmed",
                            "optimization_id": optimization_id,
                            "timestamp": datetime.now().isoformat()
                        }, connection_id)
                
            except WebSocketDisconnect:
                break
            except json.JSONDecodeError:
                await manager.send_personal_message({
                    "type": "error",
                    "message": "Invalid JSON format",
                    "timestamp": datetime.now().isoformat()
                }, connection_id)
            except Exception as e:
                logger.error("WebSocket error", error=str(e))
                await manager.send_personal_message({
                    "type": "error",
                    "message": "Internal server error",
                    "timestamp": datetime.now().isoformat()
                }, connection_id)
    
    except WebSocketDisconnect:
        pass
    except Exception as e:
        logger.error("WebSocket connection error", error=str(e))
    finally:
        manager.disconnect(connection_id, user_id)

@router.websocket("/market/{user_id}")
async def websocket_market_endpoint(
    websocket: WebSocket,
    user_id: int,
    token: Optional[str] = None
):
    """WebSocket endpoint for market data updates"""
    connection_id = f"market_{user_id}_{datetime.now().timestamp()}"
    
    try:
        # Authenticate user
        if not token:
            await websocket.close(code=4001, reason="Authentication required")
            return
        
        user = await get_user_from_token(token)
        if not user or user.id != user_id:
            await websocket.close(code=4001, reason="Invalid authentication")
            return
        
        await manager.connect(websocket, user_id, connection_id)
        
        # Send initial connection message
        await manager.send_personal_message({
            "type": "connection_established",
            "user_id": user_id,
            "connection_id": connection_id,
            "timestamp": datetime.now().isoformat()
        }, connection_id)
        
        # Keep connection alive and handle messages
        while True:
            try:
                data = await websocket.receive_text()
                message = json.loads(data)
                
                # Handle different message types
                if message.get("type") == "ping":
                    await manager.send_personal_message({
                        "type": "pong",
                        "timestamp": datetime.now().isoformat()
                    }, connection_id)
                
                elif message.get("type") == "subscribe_symbols":
                    symbols = message.get("symbols", [])
                    if symbols:
                        await manager.send_personal_message({
                            "type": "subscription_confirmed",
                            "symbols": symbols,
                            "timestamp": datetime.now().isoformat()
                        }, connection_id)
                
                elif message.get("type") == "unsubscribe_symbols":
                    symbols = message.get("symbols", [])
                    if symbols:
                        await manager.send_personal_message({
                            "type": "unsubscription_confirmed",
                            "symbols": symbols,
                            "timestamp": datetime.now().isoformat()
                        }, connection_id)
                
            except WebSocketDisconnect:
                break
            except json.JSONDecodeError:
                await manager.send_personal_message({
                    "type": "error",
                    "message": "Invalid JSON format",
                    "timestamp": datetime.now().isoformat()
                }, connection_id)
            except Exception as e:
                logger.error("WebSocket error", error=str(e))
                await manager.send_personal_message({
                    "type": "error",
                    "message": "Internal server error",
                    "timestamp": datetime.now().isoformat()
                }, connection_id)
    
    except WebSocketDisconnect:
        pass
    except Exception as e:
        logger.error("WebSocket connection error", error=str(e))
    finally:
        manager.disconnect(connection_id, user_id)

# Functions to send updates to connected clients
async def send_optimization_update(user_id: int, optimization_id: int, status: str, data: dict = None):
    """Send optimization update to user"""
    message = {
        "type": "optimization_update",
        "optimization_id": optimization_id,
        "status": status,
        "data": data,
        "timestamp": datetime.now().isoformat()
    }
    await manager.send_to_user(message, user_id)

async def send_market_update(user_id: int, symbols: List[str], data: dict):
    """Send market data update to user"""
    message = {
        "type": "market_update",
        "symbols": symbols,
        "data": data,
        "timestamp": datetime.now().isoformat()
    }
    await manager.send_to_user(message, user_id)

async def send_quantum_status_update(user_id: int, status: dict):
    """Send quantum status update to user"""
    message = {
        "type": "quantum_status_update",
        "status": status,
        "timestamp": datetime.now().isoformat()
    }
    await manager.send_to_user(message, user_id) 
from typing import Dict, List, Optional
import json
import structlog
import asyncio
from datetime import datetime

from app.services.auth_service import auth_service
from app.db.session import get_db
from app.models.user import User

logger = structlog.get_logger()

router = APIRouter()

class ConnectionManager:
    def __init__(self):
        self.active_connections: Dict[str, WebSocket] = {}
        self.user_connections: Dict[int, List[str]] = {}
    
    async def connect(self, websocket: WebSocket, user_id: int, connection_id: str):
        await websocket.accept()
        self.active_connections[connection_id] = websocket
        
        if user_id not in self.user_connections:
            self.user_connections[user_id] = []
        self.user_connections[user_id].append(connection_id)
        
        logger.info("WebSocket connected", user_id=user_id, connection_id=connection_id)
    
    def disconnect(self, connection_id: str, user_id: int):
        if connection_id in self.active_connections:
            del self.active_connections[connection_id]
        
        if user_id in self.user_connections:
            if connection_id in self.user_connections[user_id]:
                self.user_connections[user_id].remove(connection_id)
            if not self.user_connections[user_id]:
                del self.user_connections[user_id]
        
        logger.info("WebSocket disconnected", user_id=user_id, connection_id=connection_id)
    
    async def send_personal_message(self, message: dict, connection_id: str):
        if connection_id in self.active_connections:
            try:
                await self.active_connections[connection_id].send_text(json.dumps(message))
            except Exception as e:
                logger.error("Error sending personal message", connection_id=connection_id, error=str(e))
                self.disconnect(connection_id, None)
    
    async def send_to_user(self, message: dict, user_id: int):
        if user_id in self.user_connections:
            for connection_id in self.user_connections[user_id]:
                await self.send_personal_message(message, connection_id)
    
    async def broadcast(self, message: dict):
        for connection_id in list(self.active_connections.keys()):
            await self.send_personal_message(message, connection_id)

manager = ConnectionManager()

async def get_user_from_token(token: str) -> Optional[User]:
    """Get user from JWT token"""
    try:
        db = next(get_db())
        user = auth_service.get_current_user(db, token)
        return user
    except Exception as e:
        logger.error("Error getting user from token", error=str(e))
        return None

@router.websocket("/optimization/{user_id}")
async def websocket_optimization_endpoint(
    websocket: WebSocket,
    user_id: int,
    token: Optional[str] = None
):
    """WebSocket endpoint for optimization updates"""
    connection_id = f"opt_{user_id}_{datetime.now().timestamp()}"
    
    try:
        # Authenticate user
        if not token:
            await websocket.close(code=4001, reason="Authentication required")
            return
        
        user = await get_user_from_token(token)
        if not user or user.id != user_id:
            await websocket.close(code=4001, reason="Invalid authentication")
            return
        
        await manager.connect(websocket, user_id, connection_id)
        
        # Send initial connection message
        await manager.send_personal_message({
            "type": "connection_established",
            "user_id": user_id,
            "connection_id": connection_id,
            "timestamp": datetime.now().isoformat()
        }, connection_id)
        
        # Keep connection alive and handle messages
        while True:
            try:
                data = await websocket.receive_text()
                message = json.loads(data)
                
                # Handle different message types
                if message.get("type") == "ping":
                    await manager.send_personal_message({
                        "type": "pong",
                        "timestamp": datetime.now().isoformat()
                    }, connection_id)
                
                elif message.get("type") == "subscribe_optimization":
                    optimization_id = message.get("optimization_id")
                    if optimization_id:
                        await manager.send_personal_message({
                            "type": "subscription_confirmed",
                            "optimization_id": optimization_id,
                            "timestamp": datetime.now().isoformat()
                        }, connection_id)
                
                elif message.get("type") == "unsubscribe_optimization":
                    optimization_id = message.get("optimization_id")
                    if optimization_id:
                        await manager.send_personal_message({
                            "type": "unsubscription_confirmed",
                            "optimization_id": optimization_id,
                            "timestamp": datetime.now().isoformat()
                        }, connection_id)
                
            except WebSocketDisconnect:
                break
            except json.JSONDecodeError:
                await manager.send_personal_message({
                    "type": "error",
                    "message": "Invalid JSON format",
                    "timestamp": datetime.now().isoformat()
                }, connection_id)
            except Exception as e:
                logger.error("WebSocket error", error=str(e))
                await manager.send_personal_message({
                    "type": "error",
                    "message": "Internal server error",
                    "timestamp": datetime.now().isoformat()
                }, connection_id)
    
    except WebSocketDisconnect:
        pass
    except Exception as e:
        logger.error("WebSocket connection error", error=str(e))
    finally:
        manager.disconnect(connection_id, user_id)

@router.websocket("/market/{user_id}")
async def websocket_market_endpoint(
    websocket: WebSocket,
    user_id: int,
    token: Optional[str] = None
):
    """WebSocket endpoint for market data updates"""
    connection_id = f"market_{user_id}_{datetime.now().timestamp()}"
    
    try:
        # Authenticate user
        if not token:
            await websocket.close(code=4001, reason="Authentication required")
            return
        
        user = await get_user_from_token(token)
        if not user or user.id != user_id:
            await websocket.close(code=4001, reason="Invalid authentication")
            return
        
        await manager.connect(websocket, user_id, connection_id)
        
        # Send initial connection message
        await manager.send_personal_message({
            "type": "connection_established",
            "user_id": user_id,
            "connection_id": connection_id,
            "timestamp": datetime.now().isoformat()
        }, connection_id)
        
        # Keep connection alive and handle messages
        while True:
            try:
                data = await websocket.receive_text()
                message = json.loads(data)
                
                # Handle different message types
                if message.get("type") == "ping":
                    await manager.send_personal_message({
                        "type": "pong",
                        "timestamp": datetime.now().isoformat()
                    }, connection_id)
                
                elif message.get("type") == "subscribe_symbols":
                    symbols = message.get("symbols", [])
                    if symbols:
                        await manager.send_personal_message({
                            "type": "subscription_confirmed",
                            "symbols": symbols,
                            "timestamp": datetime.now().isoformat()
                        }, connection_id)
                
                elif message.get("type") == "unsubscribe_symbols":
                    symbols = message.get("symbols", [])
                    if symbols:
                        await manager.send_personal_message({
                            "type": "unsubscription_confirmed",
                            "symbols": symbols,
                            "timestamp": datetime.now().isoformat()
                        }, connection_id)
                
            except WebSocketDisconnect:
                break
            except json.JSONDecodeError:
                await manager.send_personal_message({
                    "type": "error",
                    "message": "Invalid JSON format",
                    "timestamp": datetime.now().isoformat()
                }, connection_id)
            except Exception as e:
                logger.error("WebSocket error", error=str(e))
                await manager.send_personal_message({
                    "type": "error",
                    "message": "Internal server error",
                    "timestamp": datetime.now().isoformat()
                }, connection_id)
    
    except WebSocketDisconnect:
        pass
    except Exception as e:
        logger.error("WebSocket connection error", error=str(e))
    finally:
        manager.disconnect(connection_id, user_id)

# Functions to send updates to connected clients
async def send_optimization_update(user_id: int, optimization_id: int, status: str, data: dict = None):
    """Send optimization update to user"""
    message = {
        "type": "optimization_update",
        "optimization_id": optimization_id,
        "status": status,
        "data": data,
        "timestamp": datetime.now().isoformat()
    }
    await manager.send_to_user(message, user_id)

async def send_market_update(user_id: int, symbols: List[str], data: dict):
    """Send market data update to user"""
    message = {
        "type": "market_update",
        "symbols": symbols,
        "data": data,
        "timestamp": datetime.now().isoformat()
    }
    await manager.send_to_user(message, user_id)

async def send_quantum_status_update(user_id: int, status: dict):
    """Send quantum status update to user"""
    message = {
        "type": "quantum_status_update",
        "status": status,
        "timestamp": datetime.now().isoformat()
    }
    await manager.send_to_user(message, user_id) 