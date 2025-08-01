"""
Load testing for Quantum Portfolio Optimization API
Using Locust for performance testing
"""

from locust import HttpUser, task, between
import json
import random


class QuantumPortfolioUser(HttpUser):
    """Locust user class for quantum portfolio optimization API"""
    
    wait_time = between(1, 3)  # Wait 1-3 seconds between requests
    
    def on_start(self):
        """Setup method called when user starts"""
        # Sample optimization request data
        self.optimization_data = {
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
        
        # Sample risk calculation data
        self.risk_data = {
            "assets": [
                {"symbol": "AAPL", "allocation": 0.25},
                {"symbol": "GOOGL", "allocation": 0.30},
                {"symbol": "MSFT", "allocation": 0.25},
                {"symbol": "TSLA", "allocation": 0.20}
            ],
            "time_horizon": 5,
            "confidence_level": 0.95
        }

    @task(3)
    def test_portfolio_optimization(self):
        """Test portfolio optimization endpoint (high frequency)"""
        # Randomize parameters for realistic load
        self.optimization_data["risk_tolerance"] = random.uniform(0.1, 0.9)
        self.optimization_data["target_return"] = random.uniform(0.05, 0.15)
        self.optimization_data["esg_weight"] = random.uniform(0.1, 0.5)
        self.optimization_data["algorithm"] = random.choice(["qaoa", "vqe", "basic"])
        
        headers = {"Content-Type": "application/json"}
        
        with self.client.post(
            "/api/v1/optimize",
            json=self.optimization_data,
            headers=headers,
            catch_response=True
        ) as response:
            if response.status_code == 200:
                data = response.json()
                if "allocations" in data and "quantum_score" in data:
                    response.success()
                else:
                    response.failure("Invalid response format")
            else:
                response.failure(f"HTTP {response.status_code}")

    @task(2)
    def test_quantum_status(self):
        """Test quantum status endpoint (medium frequency)"""
        with self.client.get("/api/v1/quantum/status", catch_response=True) as response:
            if response.status_code == 200:
                data = response.json()
                if "qubits" in data and "coherence" in data:
                    response.success()
                else:
                    response.failure("Invalid quantum status format")
            else:
                response.failure(f"HTTP {response.status_code}")

    @task(2)
    def test_market_data(self):
        """Test market data endpoint (medium frequency)"""
        symbols = ["AAPL", "GOOGL", "MSFT", "TSLA", "AMZN", "META", "NVDA", "NFLX"]
        symbol = random.choice(symbols)
        
        with self.client.get(f"/api/v1/market/data/{symbol}", catch_response=True) as response:
            if response.status_code == 200:
                data = response.json()
                if "symbol" in data and "price" in data:
                    response.success()
                else:
                    response.failure("Invalid market data format")
            else:
                response.failure(f"HTTP {response.status_code}")

    @task(1)
    def test_risk_calculation(self):
        """Test risk calculation endpoint (low frequency)"""
        # Randomize allocations
        allocations = [random.uniform(0.1, 0.4) for _ in range(4)]
        total = sum(allocations)
        normalized_allocations = [a / total for a in allocations]
        
        self.risk_data["assets"] = [
            {"symbol": "AAPL", "allocation": normalized_allocations[0]},
            {"symbol": "GOOGL", "allocation": normalized_allocations[1]},
            {"symbol": "MSFT", "allocation": normalized_allocations[2]},
            {"symbol": "TSLA", "allocation": normalized_allocations[3]}
        ]
        
        headers = {"Content-Type": "application/json"}
        
        with self.client.post(
            "/api/v1/risk/calculate",
            json=self.risk_data,
            headers=headers,
            catch_response=True
        ) as response:
            if response.status_code == 200:
                data = response.json()
                if "var_95" in data and "volatility" in data:
                    response.success()
                else:
                    response.failure("Invalid risk calculation format")
            else:
                response.failure(f"HTTP {response.status_code}")

    @task(1)
    def test_portfolio_retrieval(self):
        """Test portfolio retrieval endpoint (low frequency)"""
        portfolio_ids = ["test-portfolio-1", "test-portfolio-2", "test-portfolio-3"]
        portfolio_id = random.choice(portfolio_ids)
        
        with self.client.get(f"/api/v1/portfolio/{portfolio_id}", catch_response=True) as response:
            if response.status_code == 200:
                data = response.json()
                if "id" in data and "assets" in data:
                    response.success()
                else:
                    response.failure("Invalid portfolio format")
            elif response.status_code == 404:
                response.success()  # Expected for test portfolios
            else:
                response.failure(f"HTTP {response.status_code}")


class WebSocketUser(HttpUser):
    """Locust user class for WebSocket testing"""
    
    wait_time = between(2, 5)
    
    def on_start(self):
        """Setup WebSocket connection"""
        # Note: Locust doesn't natively support WebSocket testing
        # This would require custom implementation or using a different tool
        pass

    @task
    def test_websocket_connection(self):
        """Test WebSocket connection (placeholder)"""
        # This would require custom WebSocket client implementation
        pass


class DatabaseUser(HttpUser):
    """Locust user class for database performance testing"""
    
    wait_time = between(1, 2)
    
    @task(2)
    def test_database_read(self):
        """Test database read operations"""
        # Test portfolio retrieval (which involves database queries)
        with self.client.get("/api/v1/portfolio/test-portfolio-1", catch_response=True) as response:
            if response.status_code in [200, 404]:
                response.success()
            else:
                response.failure(f"HTTP {response.status_code}")

    @task(1)
    def test_database_write(self):
        """Test database write operations"""
        # Test optimization (which involves database writes)
        optimization_data = {
            "assets": [
                {"symbol": "AAPL", "current_price": 150.0, "weight": 0.25},
                {"symbol": "GOOGL", "current_price": 2800.0, "weight": 0.30}
            ],
            "risk_tolerance": 0.5,
            "target_return": 0.08,
            "esg_weight": 0.3,
            "time_horizon": 5,
            "max_drawdown": 0.15,
            "algorithm": "qaoa"
        }
        
        headers = {"Content-Type": "application/json"}
        
        with self.client.post(
            "/api/v1/optimize",
            json=optimization_data,
            headers=headers,
            catch_response=True
        ) as response:
            if response.status_code == 200:
                response.success()
            else:
                response.failure(f"HTTP {response.status_code}")


class CacheUser(HttpUser):
    """Locust user class for cache performance testing"""
    
    wait_time = between(0.5, 1)
    
    @task(3)
    def test_cached_endpoints(self):
        """Test endpoints that should be cached"""
        # Test quantum status (should be cached)
        with self.client.get("/api/v1/quantum/status", catch_response=True) as response:
            if response.status_code == 200:
                response.success()
            else:
                response.failure(f"HTTP {response.status_code}")

    @task(2)
    def test_market_data_cache(self):
        """Test market data caching"""
        symbols = ["AAPL", "GOOGL", "MSFT", "TSLA"]
        symbol = random.choice(symbols)
        
        with self.client.get(f"/api/v1/market/data/{symbol}", catch_response=True) as response:
            if response.status_code == 200:
                response.success()
            else:
                response.failure(f"HTTP {response.status_code}")


# Custom event handlers for monitoring
def on_request_success(request_type, name, response_time, response_length):
    """Handle successful requests"""
    print(f"SUCCESS: {request_type} {name} - {response_time}ms")

def on_request_failure(request_type, name, response_time, exception):
    """Handle failed requests"""
    print(f"FAILURE: {request_type} {name} - {response_time}ms - {exception}")

def on_request_start(request_type, name, start_time):
    """Handle request start"""
    pass

def on_request_end(request_type, name, start_time, response_time, response_length, exception):
    """Handle request end"""
    pass


# Performance thresholds
PERFORMANCE_THRESHOLDS = {
    "optimization_endpoint": {
        "p95_response_time": 5000,  # 5 seconds
        "p99_response_time": 10000,  # 10 seconds
        "max_error_rate": 0.05,  # 5%
        "max_rps": 100  # 100 requests per second
    },
    "quantum_status": {
        "p95_response_time": 1000,  # 1 second
        "p99_response_time": 2000,  # 2 seconds
        "max_error_rate": 0.01,  # 1%
        "max_rps": 500  # 500 requests per second
    },
    "market_data": {
        "p95_response_time": 500,  # 500ms
        "p99_response_time": 1000,  # 1 second
        "max_error_rate": 0.02,  # 2%
        "max_rps": 1000  # 1000 requests per second
    },
    "risk_calculation": {
        "p95_response_time": 3000,  # 3 seconds
        "p99_response_time": 5000,  # 5 seconds
        "max_error_rate": 0.03,  # 3%
        "max_rps": 50  # 50 requests per second
    }
}


# Load test scenarios
LOAD_TEST_SCENARIOS = {
    "normal_load": {
        "users": 50,
        "spawn_rate": 10,
        "duration": "5m"
    },
    "peak_load": {
        "users": 200,
        "spawn_rate": 20,
        "duration": "10m"
    },
    "stress_test": {
        "users": 500,
        "spawn_rate": 50,
        "duration": "15m"
    },
    "spike_test": {
        "users": 1000,
        "spawn_rate": 100,
        "duration": "5m"
    },
    "endurance_test": {
        "users": 100,
        "spawn_rate": 10,
        "duration": "1h"
    }
}


# Run load test with specific scenario
def run_load_test(scenario_name="normal_load"):
    """Run load test with specified scenario"""
    scenario = LOAD_TEST_SCENARIOS[scenario_name]
    
    print(f"Starting {scenario_name} load test:")
    print(f"Users: {scenario['users']}")
    print(f"Spawn Rate: {scenario['spawn_rate']}")
    print(f"Duration: {scenario['duration']}")
    
    # This would be executed via command line:
    # locust -f test_load.py --host=http://localhost:8000 --users=50 --spawn-rate=10 --run-time=5m


if __name__ == "__main__":
    # Example usage
    run_load_test("normal_load") 