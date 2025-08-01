import pytest
import numpy as np
from unittest.mock import Mock, patch, MagicMock
from app.services.quantum_service import QuantumPortfolioOptimizer
from app.schemas.optimization import OptimizationRequest, OptimizationResponse
from app.schemas.portfolio import PortfolioAsset


class TestQuantumPortfolioOptimizer:
    """Test cases for QuantumPortfolioOptimizer"""

    @pytest.fixture
    def optimizer(self):
        """Create a quantum portfolio optimizer instance"""
        return QuantumPortfolioOptimizer()

    @pytest.fixture
    def sample_assets(self):
        """Sample portfolio assets for testing"""
        return [
            PortfolioAsset(symbol="AAPL", current_price=150.0, weight=0.25),
            PortfolioAsset(symbol="GOOGL", current_price=2800.0, weight=0.30),
            PortfolioAsset(symbol="MSFT", current_price=300.0, weight=0.25),
            PortfolioAsset(symbol="TSLA", current_price=800.0, weight=0.20),
        ]

    @pytest.fixture
    def optimization_request(self, sample_assets):
        """Sample optimization request"""
        return OptimizationRequest(
            assets=sample_assets,
            risk_tolerance=0.5,
            target_return=0.08,
            esg_weight=0.3,
            time_horizon=5,
            max_drawdown=0.15,
            algorithm="qaoa"
        )

    def test_optimizer_initialization(self, optimizer):
        """Test quantum optimizer initialization"""
        assert optimizer is not None
        assert hasattr(optimizer, 'quantum_backend')
        assert hasattr(optimizer, 'optimization_history')

    @pytest.mark.quantum
    def test_quantum_annealing_optimization(self, optimizer, optimization_request):
        """Test quantum annealing optimization"""
        with patch.object(optimizer, '_advanced_quantum_optimization') as mock_advanced:
            mock_advanced.return_value = {
                'allocations': [0.3, 0.3, 0.2, 0.2],
                'expected_return': 0.09,
                'volatility': 0.16,
                'sharpe_ratio': 0.56,
                'quantum_score': 0.85
            }
            
            result = optimizer.optimize_portfolio_quantum(optimization_request, "advanced")
            
            assert result is not None
            assert 'allocations' in result
            assert 'expected_return' in result
            assert 'volatility' in result
            assert 'sharpe_ratio' in result
            assert 'quantum_score' in result

    @pytest.mark.quantum
    def test_variational_quantum_eigensolver(self, optimizer, optimization_request):
        """Test VQE optimization"""
        with patch.object(optimizer, '_hybrid_quantum_optimization') as mock_hybrid:
            mock_hybrid.return_value = {
                'allocations': [0.25, 0.35, 0.25, 0.15],
                'expected_return': 0.085,
                'volatility': 0.17,
                'sharpe_ratio': 0.50,
                'quantum_score': 0.78
            }
            
            result = optimizer.optimize_portfolio_quantum(optimization_request, "hybrid")
            
            assert result is not None
            assert len(result['allocations']) == len(optimization_request.assets)

    @pytest.mark.quantum
    def test_quantum_machine_learning_prediction(self, optimizer, optimization_request):
        """Test quantum machine learning prediction"""
        with patch.object(optimizer, '_basic_quantum_optimization') as mock_basic:
            mock_basic.return_value = {
                'allocations': [0.2, 0.4, 0.2, 0.2],
                'expected_return': 0.10,
                'volatility': 0.18,
                'sharpe_ratio': 0.56,
                'quantum_score': 0.72
            }
            
            result = optimizer.optimize_portfolio_quantum(optimization_request, "basic")
            
            assert result is not None
            assert result['quantum_score'] > 0

    def test_invalid_algorithm_handling(self, optimizer, optimization_request):
        """Test handling of invalid algorithm selection"""
        with pytest.raises(ValueError, match="Invalid algorithm"):
            optimizer.optimize_portfolio_quantum(optimization_request, "invalid_algorithm")

    def test_empty_assets_handling(self, optimizer):
        """Test handling of empty assets list"""
        empty_request = OptimizationRequest(
            assets=[],
            risk_tolerance=0.5,
            target_return=0.08,
            esg_weight=0.3,
            time_horizon=5,
            max_drawdown=0.15,
            algorithm="qaoa"
        )
        
        with pytest.raises(ValueError, match="Assets list cannot be empty"):
            optimizer.optimize_portfolio_quantum(empty_request, "basic")

    def test_parameter_validation(self, optimizer, sample_assets):
        """Test parameter validation"""
        # Test invalid risk tolerance
        invalid_request = OptimizationRequest(
            assets=sample_assets,
            risk_tolerance=1.5,  # Invalid: should be 0-1
            target_return=0.08,
            esg_weight=0.3,
            time_horizon=5,
            max_drawdown=0.15,
            algorithm="qaoa"
        )
        
        with pytest.raises(ValueError, match="Risk tolerance must be between 0 and 1"):
            optimizer.optimize_portfolio_quantum(invalid_request, "basic")

    @pytest.mark.quantum
    def test_quantum_circuit_creation(self, optimizer):
        """Test quantum circuit creation"""
        num_assets = 4
        circuit = optimizer._create_portfolio_circuit(num_assets)
        
        assert circuit is not None
        assert circuit.num_qubits == num_assets
        assert circuit.num_clbits == num_assets

    @pytest.mark.quantum
    def test_risk_hamiltonian_encoding(self, optimizer, sample_assets):
        """Test risk Hamiltonian encoding"""
        hamiltonian = optimizer._encode_risk_hamiltonian(sample_assets)
        
        assert hamiltonian is not None
        assert hasattr(hamiltonian, 'num_qubits')

    def test_optimization_history_tracking(self, optimizer, optimization_request):
        """Test optimization history tracking"""
        with patch.object(optimizer, '_basic_quantum_optimization') as mock_basic:
            mock_basic.return_value = {
                'allocations': [0.25, 0.25, 0.25, 0.25],
                'expected_return': 0.08,
                'volatility': 0.16,
                'sharpe_ratio': 0.50,
                'quantum_score': 0.75
            }
            
            # Run optimization
            optimizer.optimize_portfolio_quantum(optimization_request, "basic")
            
            # Check that history was updated
            assert len(optimizer.optimization_history) > 0
            assert optimizer.optimization_history[-1]['algorithm'] == "basic"

    @pytest.mark.quantum
    def test_quantum_noise_mitigation(self, optimizer):
        """Test quantum noise mitigation techniques"""
        # Test error mitigation
        mitigated_result = optimizer._apply_error_mitigation({
            'allocations': [0.25, 0.25, 0.25, 0.25],
            'quantum_score': 0.75
        })
        
        assert mitigated_result is not None
        assert 'error_mitigation_applied' in mitigated_result

    def test_result_validation(self, optimizer, optimization_request):
        """Test result validation"""
        with patch.object(optimizer, '_basic_quantum_optimization') as mock_basic:
            mock_basic.return_value = {
                'allocations': [0.25, 0.25, 0.25, 0.25],
                'expected_return': 0.08,
                'volatility': 0.16,
                'sharpe_ratio': 0.50,
                'quantum_score': 0.75
            }
            
            result = optimizer.optimize_portfolio_quantum(optimization_request, "basic")
            
            # Validate result structure
            assert 'allocations' in result
            assert 'expected_return' in result
            assert 'volatility' in result
            assert 'sharpe_ratio' in result
            assert 'quantum_score' in result
            
            # Validate allocation sum
            assert abs(sum(result['allocations']) - 1.0) < 1e-6

    @pytest.mark.performance
    def test_optimization_performance(self, optimizer, optimization_request):
        """Test optimization performance"""
        import time
        
        start_time = time.time()
        
        with patch.object(optimizer, '_basic_quantum_optimization') as mock_basic:
            mock_basic.return_value = {
                'allocations': [0.25, 0.25, 0.25, 0.25],
                'expected_return': 0.08,
                'volatility': 0.16,
                'sharpe_ratio': 0.50,
                'quantum_score': 0.75
            }
            
            result = optimizer.optimize_portfolio_quantum(optimization_request, "basic")
        
        end_time = time.time()
        execution_time = end_time - start_time
        
        # Optimization should complete within reasonable time
        assert execution_time < 5.0  # 5 seconds
        assert result is not None

    @pytest.mark.quantum
    def test_quantum_backend_fallback(self, optimizer, optimization_request):
        """Test quantum backend fallback mechanism"""
        # Mock quantum backend failure
        with patch.object(optimizer.quantum_backend, 'run', side_effect=Exception("Quantum backend error")):
            with patch.object(optimizer, '_classical_fallback') as mock_fallback:
                mock_fallback.return_value = {
                    'allocations': [0.25, 0.25, 0.25, 0.25],
                    'expected_return': 0.08,
                    'volatility': 0.16,
                    'sharpe_ratio': 0.50,
                    'quantum_score': 0.0  # No quantum advantage
                }
                
                result = optimizer.optimize_portfolio_quantum(optimization_request, "basic")
                
                assert result is not None
                assert result['quantum_score'] == 0.0
                mock_fallback.assert_called_once()

    def test_memory_usage_optimization(self, optimizer, optimization_request):
        """Test memory usage during optimization"""
        import psutil
        import os
        
        process = psutil.Process(os.getpid())
        initial_memory = process.memory_info().rss
        
        with patch.object(optimizer, '_basic_quantum_optimization') as mock_basic:
            mock_basic.return_value = {
                'allocations': [0.25, 0.25, 0.25, 0.25],
                'expected_return': 0.08,
                'volatility': 0.16,
                'sharpe_ratio': 0.50,
                'quantum_score': 0.75
            }
            
            # Run multiple optimizations
            for _ in range(10):
                optimizer.optimize_portfolio_quantum(optimization_request, "basic")
        
        final_memory = process.memory_info().rss
        memory_increase = final_memory - initial_memory
        
        # Memory increase should be reasonable (less than 100MB)
        assert memory_increase < 100 * 1024 * 1024  # 100MB

    @pytest.mark.quantum
    def test_quantum_advantage_measurement(self, optimizer, optimization_request):
        """Test quantum advantage measurement"""
        with patch.object(optimizer, '_basic_quantum_optimization') as mock_basic:
            mock_basic.return_value = {
                'allocations': [0.25, 0.25, 0.25, 0.25],
                'expected_return': 0.08,
                'volatility': 0.16,
                'sharpe_ratio': 0.50,
                'quantum_score': 0.85
            }
            
            result = optimizer.optimize_portfolio_quantum(optimization_request, "basic")
            
            # Check quantum advantage measurement
            assert result['quantum_score'] > 0
            assert result['quantum_score'] <= 1.0

    def test_concurrent_optimization_handling(self, optimizer, optimization_request):
        """Test handling of concurrent optimization requests"""
        import asyncio
        import concurrent.futures
        
        def run_optimization():
            with patch.object(optimizer, '_basic_quantum_optimization') as mock_basic:
                mock_basic.return_value = {
                    'allocations': [0.25, 0.25, 0.25, 0.25],
                    'expected_return': 0.08,
                    'volatility': 0.16,
                    'sharpe_ratio': 0.50,
                    'quantum_score': 0.75
                }
                return optimizer.optimize_portfolio_quantum(optimization_request, "basic")
        
        # Run multiple optimizations concurrently
        with concurrent.futures.ThreadPoolExecutor(max_workers=4) as executor:
            futures = [executor.submit(run_optimization) for _ in range(4)]
            results = [future.result() for future in concurrent.futures.as_completed(futures)]
        
        # All optimizations should complete successfully
        assert len(results) == 4
        for result in results:
            assert result is not None
            assert 'allocations' in result 