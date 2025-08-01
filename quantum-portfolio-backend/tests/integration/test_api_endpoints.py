import pytest
import json
from fastapi.testclient import TestClient
from unittest.mock import patch, MagicMock
from app.main import app
from app.schemas.optimization import OptimizationRequest
from app.schemas.portfolio import PortfolioAsset

client = TestClient(app)


class TestOptimizationEndpoints:
    """Integration tests for optimization API endpoints"""

    @pytest.fixture
    def sample_optimization_request(self):
        """Sample optimization request data"""
        return {
            "assets": [
                {"symbol": "AAPL", "current_price": 150.0, "weight": 0.25},
                {"symbol": "GOOGL", "current_price": 2800.0, "weight": 0.30},
                {"symbol": "MSFT", "current_price": 300.0, "weight": 0.25},
                {"symbol": "TSLA", "current_price": 800.0, "weight": 0.20}
            ],
            "risk_tolerance": 0.5,
            "target_return": 0.08,
            "esg_weight": 0.3,
            "time_horizon": 5,
            "max_drawdown": 0.15,
            "algorithm": "qaoa"
        }

    @pytest.mark.api
    def test_optimize_portfolio_endpoint(self, sample_optimization_request):
        """Test portfolio optimization endpoint"""
        with patch('app.api.v1.optimize.quantum_service.optimize_portfolio_quantum') as mock_optimize:
            mock_optimize.return_value = {
                "allocations": [0.3, 0.3, 0.2, 0.2],
                "expected_return": 0.09,
                "volatility": 0.16,
                "sharpe_ratio": 0.56,
                "quantum_score": 0.85,
                "optimization_time": 2.5
            }
            
            response = client.post("/api/v1/optimize", json=sample_optimization_request)
            
            assert response.status_code == 200
            data = response.json()
            assert "allocations" in data
            assert "expected_return" in data
            assert "volatility" in data
            assert "sharpe_ratio" in data
            assert "quantum_score" in data

    @pytest.mark.api
    def test_optimize_portfolio_invalid_request(self):
        """Test optimization endpoint with invalid request"""
        invalid_request = {
            "assets": [],  # Empty assets list
            "risk_tolerance": 0.5,
            "target_return": 0.08,
            "esg_weight": 0.3,
            "time_horizon": 5,
            "max_drawdown": 0.15,
            "algorithm": "qaoa"
        }
        
        response = client.post("/api/v1/optimize", json=invalid_request)
        
        assert response.status_code == 422  # Validation error

    @pytest.mark.api
    def test_optimize_portfolio_invalid_algorithm(self, sample_optimization_request):
        """Test optimization with invalid algorithm"""
        sample_optimization_request["algorithm"] = "invalid_algorithm"
        
        response = client.post("/api/v1/optimize", json=sample_optimization_request)
        
        assert response.status_code == 400
        assert "Invalid algorithm" in response.json()["detail"]

    @pytest.mark.api
    def test_optimize_portfolio_server_error(self, sample_optimization_request):
        """Test optimization endpoint with server error"""
        with patch('app.api.v1.optimize.quantum_service.optimize_portfolio_quantum', 
                  side_effect=Exception("Quantum backend error")):
            response = client.post("/api/v1/optimize", json=sample_optimization_request)
            
            assert response.status_code == 500
            assert "Internal server error" in response.json()["detail"]


class TestPortfolioEndpoints:
    """Integration tests for portfolio API endpoints"""

    @pytest.mark.api
    def test_get_portfolio_endpoint(self):
        """Test get portfolio endpoint"""
        with patch('app.api.v1.portfolio.get_portfolio') as mock_get:
            mock_get.return_value = {
                "id": "test-portfolio-id",
                "name": "Test Portfolio",
                "assets": [
                    {"symbol": "AAPL", "allocation": 0.25, "price": 150.0},
                    {"symbol": "GOOGL", "allocation": 0.30, "price": 2800.0}
                ],
                "metrics": {
                    "expected_return": 0.08,
                    "volatility": 0.16,
                    "sharpe_ratio": 0.50
                }
            }
            
            response = client.get("/api/v1/portfolio/test-portfolio-id")
            
            assert response.status_code == 200
            data = response.json()
            assert data["id"] == "test-portfolio-id"
            assert "assets" in data
            assert "metrics" in data

    @pytest.mark.api
    def test_get_portfolio_not_found(self):
        """Test get portfolio with non-existent ID"""
        with patch('app.api.v1.portfolio.get_portfolio', side_effect=ValueError("Portfolio not found")):
            response = client.get("/api/v1/portfolio/non-existent-id")
            
            assert response.status_code == 404
            assert "Portfolio not found" in response.json()["detail"]


class TestQuantumEndpoints:
    """Integration tests for quantum API endpoints"""

    @pytest.mark.api
    def test_get_quantum_status(self):
        """Test quantum status endpoint"""
        with patch('app.api.v1.quantum.get_quantum_status') as mock_status:
            mock_status.return_value = {
                "qubits": 50,
                "coherence": 0.95,
                "gate_fidelity": 0.99,
                "temperature": 0.015,
                "error_rate": 0.001,
                "last_calibration": "2024-01-01T00:00:00Z",
                "status": "operational"
            }
            
            response = client.get("/api/v1/quantum/status")
            
            assert response.status_code == 200
            data = response.json()
            assert "qubits" in data
            assert "coherence" in data
            assert "gate_fidelity" in data
            assert "status" in data

    @pytest.mark.api
    def test_get_quantum_status_error(self):
        """Test quantum status endpoint with error"""
        with patch('app.api.v1.quantum.get_quantum_status', 
                  side_effect=Exception("Quantum backend unavailable")):
            response = client.get("/api/v1/quantum/status")
            
            assert response.status_code == 503
            assert "Quantum backend unavailable" in response.json()["detail"]


class TestMarketDataEndpoints:
    """Integration tests for market data API endpoints"""

    @pytest.mark.api
    def test_get_market_data(self):
        """Test market data endpoint"""
        with patch('app.api.v1.market.get_market_data') as mock_market:
            mock_market.return_value = {
                "symbol": "AAPL",
                "price": 150.0,
                "change": 2.5,
                "change_percent": 1.67,
                "volume": 1000000,
                "market_cap": 2500000000000,
                "timestamp": "2024-01-01T12:00:00Z"
            }
            
            response = client.get("/api/v1/market/data/AAPL")
            
            assert response.status_code == 200
            data = response.json()
            assert data["symbol"] == "AAPL"
            assert "price" in data
            assert "change" in data

    @pytest.mark.api
    def test_get_market_data_not_found(self):
        """Test market data endpoint with invalid symbol"""
        with patch('app.api.v1.market.get_market_data', 
                  side_effect=ValueError("Symbol not found")):
            response = client.get("/api/v1/market/data/INVALID")
            
            assert response.status_code == 404
            assert "Symbol not found" in response.json()["detail"]


class TestRiskEndpoints:
    """Integration tests for risk analysis API endpoints"""

    @pytest.mark.api
    def test_calculate_risk(self):
        """Test risk calculation endpoint"""
        risk_request = {
            "assets": [
                {"symbol": "AAPL", "allocation": 0.25},
                {"symbol": "GOOGL", "allocation": 0.30},
                {"symbol": "MSFT", "allocation": 0.25},
                {"symbol": "TSLA", "allocation": 0.20}
            ],
            "time_horizon": 5,
            "confidence_level": 0.95
        }
        
        with patch('app.api.v1.risk.calculate_portfolio_risk') as mock_risk:
            mock_risk.return_value = {
                "var_95": 0.15,
                "cvar_95": 0.20,
                "volatility": 0.16,
                "beta": 1.1,
                "sharpe_ratio": 0.50,
                "max_drawdown": 0.25
            }
            
            response = client.post("/api/v1/risk/calculate", json=risk_request)
            
            assert response.status_code == 200
            data = response.json()
            assert "var_95" in data
            assert "cvar_95" in data
            assert "volatility" in data


class TestAuthenticationEndpoints:
    """Integration tests for authentication endpoints"""

    @pytest.mark.api
    def test_login_endpoint(self):
        """Test login endpoint"""
        login_data = {
            "username": "testuser",
            "password": "testpassword"
        }
        
        with patch('app.api.v1.auth.authenticate_user') as mock_auth:
            mock_auth.return_value = {
                "access_token": "test_token",
                "token_type": "bearer",
                "expires_in": 3600
            }
            
            response = client.post("/api/v1/auth/login", data=login_data)
            
            assert response.status_code == 200
            data = response.json()
            assert "access_token" in data
            assert data["token_type"] == "bearer"

    @pytest.mark.api
    def test_login_invalid_credentials(self):
        """Test login with invalid credentials"""
        login_data = {
            "username": "invaliduser",
            "password": "invalidpassword"
        }
        
        with patch('app.api.v1.auth.authenticate_user', 
                  side_effect=ValueError("Invalid credentials")):
            response = client.post("/api/v1/auth/login", data=login_data)
            
            assert response.status_code == 401
            assert "Invalid credentials" in response.json()["detail"]


class TestWebSocketEndpoints:
    """Integration tests for WebSocket endpoints"""

    @pytest.mark.websocket
    def test_websocket_connection(self):
        """Test WebSocket connection"""
        with client.websocket_connect("/ws/optimization") as websocket:
            # Send test message
            websocket.send_text(json.dumps({
                "type": "ping",
                "data": "test"
            }))
            
            # Receive response
            data = websocket.receive_text()
            response = json.loads(data)
            
            assert response["type"] == "pong"

    @pytest.mark.websocket
    def test_websocket_optimization_updates(self):
        """Test WebSocket optimization updates"""
        with client.websocket_connect("/ws/optimization") as websocket:
            # Send optimization request
            websocket.send_text(json.dumps({
                "type": "START_OPTIMIZATION",
                "data": {
                    "assets": [
                        {"symbol": "AAPL", "current_price": 150.0, "weight": 0.25},
                        {"symbol": "GOOGL", "current_price": 2800.0, "weight": 0.30}
                    ],
                    "risk_tolerance": 0.5,
                    "target_return": 0.08,
                    "algorithm": "qaoa"
                }
            }))
            
            # Receive optimization updates
            for _ in range(3):
                data = websocket.receive_text()
                response = json.loads(data)
                
                assert "type" in response
                assert response["type"] in ["OPTIMIZATION_PROGRESS", "OPTIMIZATION_COMPLETE"]


class TestErrorHandling:
    """Integration tests for error handling"""

    @pytest.mark.api
    def test_404_error(self):
        """Test 404 error handling"""
        response = client.get("/api/v1/nonexistent")
        
        assert response.status_code == 404
        assert "Not Found" in response.json()["detail"]

    @pytest.mark.api
    def test_422_validation_error(self):
        """Test validation error handling"""
        invalid_request = {
            "risk_tolerance": "invalid",  # Should be float
            "target_return": 0.08,
            "esg_weight": 0.3
        }
        
        response = client.post("/api/v1/optimize", json=invalid_request)
        
        assert response.status_code == 422
        assert "validation error" in response.json()["detail"].lower()

    @pytest.mark.api
    def test_500_internal_error(self):
        """Test internal server error handling"""
        with patch('app.api.v1.optimize.quantum_service.optimize_portfolio_quantum', 
                  side_effect=Exception("Unexpected error")):
            response = client.post("/api/v1/optimize", json={
                "assets": [{"symbol": "AAPL", "current_price": 150.0, "weight": 0.25}],
                "risk_tolerance": 0.5,
                "target_return": 0.08,
                "esg_weight": 0.3,
                "time_horizon": 5,
                "max_drawdown": 0.15,
                "algorithm": "qaoa"
            })
            
            assert response.status_code == 500
            assert "Internal server error" in response.json()["detail"]


class TestPerformanceEndpoints:
    """Integration tests for performance endpoints"""

    @pytest.mark.api
    @pytest.mark.performance
    def test_optimization_performance(self, sample_optimization_request):
        """Test optimization endpoint performance"""
        import time
        
        start_time = time.time()
        
        with patch('app.api.v1.optimize.quantum_service.optimize_portfolio_quantum') as mock_optimize:
            mock_optimize.return_value = {
                "allocations": [0.25, 0.25, 0.25, 0.25],
                "expected_return": 0.08,
                "volatility": 0.16,
                "sharpe_ratio": 0.50,
                "quantum_score": 0.75
            }
            
            response = client.post("/api/v1/optimize", json=sample_optimization_request)
        
        end_time = time.time()
        execution_time = end_time - start_time
        
        assert response.status_code == 200
        assert execution_time < 1.0  # Should complete within 1 second

    @pytest.mark.api
    @pytest.mark.performance
    def test_concurrent_requests(self, sample_optimization_request):
        """Test concurrent request handling"""
        import asyncio
        import concurrent.futures
        import time
        
        def make_request():
            with patch('app.api.v1.optimize.quantum_service.optimize_portfolio_quantum') as mock_optimize:
                mock_optimize.return_value = {
                    "allocations": [0.25, 0.25, 0.25, 0.25],
                    "expected_return": 0.08,
                    "volatility": 0.16,
                    "sharpe_ratio": 0.50,
                    "quantum_score": 0.75
                }
                return client.post("/api/v1/optimize", json=sample_optimization_request)
        
        start_time = time.time()
        
        # Make 10 concurrent requests
        with concurrent.futures.ThreadPoolExecutor(max_workers=10) as executor:
            futures = [executor.submit(make_request) for _ in range(10)]
            responses = [future.result() for future in concurrent.futures.as_completed(futures)]
        
        end_time = time.time()
        total_time = end_time - start_time
        
        # All requests should succeed
        assert all(response.status_code == 200 for response in responses)
        
        # Total time should be reasonable (less than 5 seconds for 10 requests)
        assert total_time < 5.0 