import numpy as np
import pandas as pd
from qiskit import QuantumCircuit
from qiskit_aer import Aer
from qiskit.algorithms import VQE, NumPyMinimumEigensolver
from qiskit.algorithms.optimizers import SPSA
from qiskit.circuit.library import TwoLocal
from qiskit.quantum_info import Pauli
from qiskit.primitives import Sampler
from qiskit_ibm_runtime import QiskitRuntimeService, Sampler as IBMSampler
from typing import Dict, List, Tuple, Optional
import structlog
from app.core.config import settings
from app.services.advanced_quantum_service import advanced_quantum_optimizer
from app.services.hybrid_algorithms import hybrid_optimizer
from app.services.quantum_circuits import quantum_circuit_library

logger = structlog.get_logger()

class QuantumPortfolioOptimizer:
    def __init__(self):
        self.service = None
        self.backend = None
        self._initialize_quantum_service()
    
    def _initialize_quantum_service(self):
        """Initialize IBM Quantum service if token is available"""
        if settings.IBM_QUANTUM_TOKEN:
            try:
                self.service = QiskitRuntimeService(
                    channel="ibm_quantum",
                    token=settings.IBM_QUANTUM_TOKEN
                )
                # Get the least busy backend
                self.backend = self.service.least_busy(
                    operational=True, 
                    simulator=False,
                    min_num_qubits=5
                )
                logger.info("Connected to IBM Quantum backend", backend=self.backend.name)
            except Exception as e:
                logger.warning("Failed to connect to IBM Quantum", error=str(e))
                self.backend = None
        else:
            logger.info("Using local quantum simulator")
            self.backend = Aer.get_backend('qasm_simulator')
    
    def get_quantum_status(self) -> Dict:
        """Get quantum computing system status"""
        try:
            if self.backend and hasattr(self.backend, 'properties'):
                properties = self.backend.properties()
                return {
                    "backend_name": self.backend.name,
                    "qubits": self.backend.configuration().n_qubits,
                    "coherence_time": properties.qubit_property(0, 'T1')[0] if properties else 0,
                    "gate_fidelity": properties.gate_property('cx', (0, 1), 'gate_fidelity')[0] if properties else 0,
                    "temperature": properties.qubit_property(0, 'temperature')[0] if properties else 0,
                    "error_rate": properties.qubit_property(0, 'readout_error')[0] if properties else 0,
                    "is_connected": True
                }
            else:
                return {
                    "backend_name": "qasm_simulator",
                    "qubits": 32,
                    "coherence_time": 0,
                    "gate_fidelity": 1.0,
                    "temperature": 0,
                    "error_rate": 0,
                    "is_connected": True
                }
        except Exception as e:
            logger.error("Error getting quantum status", error=str(e))
            return {
                "backend_name": "unknown",
                "qubits": 0,
                "coherence_time": 0,
                "gate_fidelity": 0,
                "temperature": 0,
                "error_rate": 1.0,
                "is_connected": False
            }
    
    def optimize_portfolio_quantum(self, assets: List[str], prices: pd.DataFrame, 
                                 risk_tolerance: float, target_return: float, 
                                 esg_weight: float = 0.3, algorithm: str = "advanced") -> Dict:
        """Optimize portfolio using quantum algorithms"""
        try:
            logger.info("Starting quantum portfolio optimization", 
                       num_assets=len(assets), algorithm=algorithm)
            
            # Calculate returns and covariance matrix
            returns = prices.pct_change().dropna()
            mean_returns = returns.mean()
            cov_matrix = returns.cov()
            
            if algorithm == "advanced":
                # Use advanced quantum algorithms
                return self._advanced_quantum_optimization(
                    assets, returns, risk_tolerance, target_return, esg_weight
                )
            elif algorithm == "hybrid":
                # Use hybrid quantum-classical algorithms
                return self._hybrid_quantum_optimization(
                    assets, returns, risk_tolerance, target_return, esg_weight
                )
            else:
                # Use basic quantum optimization
                return self._basic_quantum_optimization(
                    assets, returns, risk_tolerance, target_return, esg_weight
                )
                
        except Exception as e:
            logger.error("Quantum optimization failed", error=str(e))
            raise Exception(f"Quantum optimization failed: {str(e)}")
    
    def _advanced_quantum_optimization(self, assets: List[str], returns: pd.DataFrame,
                                     risk_tolerance: float, target_return: float, 
                                     esg_weight: float) -> Dict:
        """Advanced quantum optimization using multiple algorithms"""
        try:
            results = {}
            
            # 1. Quantum Annealing Optimization
            qaoa_result = advanced_quantum_optimizer.quantum_annealing_optimization(
                assets, returns, risk_tolerance, target_return
            )
            results["qaoa"] = qaoa_result
            
            # 2. Variational Quantum Eigensolver
            vqe_result = advanced_quantum_optimizer.variational_quantum_eigensolver(
                assets, returns, risk_tolerance
            )
            results["vqe"] = vqe_result
            
            # 3. Multi-objective Optimization
            objectives = {
                "risk": risk_tolerance,
                "return": target_return,
                "esg": esg_weight
            }
            multi_obj_result = advanced_quantum_optimizer.multi_objective_optimization(
                assets, returns, objectives
            )
            results["multi_objective"] = multi_obj_result
            
            # 4. Risk Parity Quantum Calculation
            risk_parity_result = advanced_quantum_optimizer.risk_parity_quantum_calculation(
                assets, returns
            )
            results["risk_parity"] = risk_parity_result
            
            # 5. Ensemble the results
            ensemble_result = self._ensemble_quantum_results(results, assets)
            
            return {
                "method": "advanced_quantum_optimization",
                "ensemble_result": ensemble_result,
                "algorithm_results": results,
                "quantum_circuit": {
                    "num_qubits": len(assets),
                    "algorithms_used": list(results.keys()),
                    "total_circuits": len(results)
                },
                "execution_info": {
                    "backend": self.backend.name if self.backend else "simulator",
                    "algorithms": list(results.keys()),
                    "status": "completed"
                }
            }
            
        except Exception as e:
            logger.error("Advanced quantum optimization failed", error=str(e))
            raise
    
    def _hybrid_quantum_optimization(self, assets: List[str], returns: pd.DataFrame,
                                   risk_tolerance: float, target_return: float, 
                                   esg_weight: float) -> Dict:
        """Hybrid quantum-classical optimization"""
        try:
            optimization_config = {
                "use_qaoa": True,
                "use_vqe": True,
                "use_monte_carlo": True,
                "risk_tolerance": risk_tolerance,
                "ansatz_type": "real_amplitudes",
                "num_simulations": 1000
            }
            
            hybrid_result = hybrid_optimizer.hybrid_optimization_pipeline(
                assets, returns, optimization_config
            )
            
            return {
                "method": "hybrid_quantum_classical_optimization",
                "hybrid_result": hybrid_result,
                "quantum_circuit": {
                    "num_qubits": len(assets),
                    "pipeline_steps": len(hybrid_result)
                },
                "execution_info": {
                    "backend": self.backend.name if self.backend else "simulator",
                    "pipeline": "hybrid_quantum_classical",
                    "status": "completed"
                }
            }
            
        except Exception as e:
            logger.error("Hybrid quantum optimization failed", error=str(e))
            raise
    
    def _basic_quantum_optimization(self, assets: List[str], returns: pd.DataFrame,
                                  risk_tolerance: float, target_return: float, 
                                  esg_weight: float) -> Dict:
        """Basic quantum optimization (original implementation)"""
        try:
            # Normalize data
            mean_returns_norm = (returns.mean() - returns.mean().min()) / (returns.mean().max() - returns.mean().min())
            cov_matrix_norm = returns.cov() / returns.cov().max().max()
            
            # Create quantum circuit
            qc = self.create_portfolio_optimization_circuit(
                len(assets), 
                cov_matrix_norm.values, 
                mean_returns_norm.values, 
                risk_tolerance
            )
            
            # Execute quantum circuit
            if self.backend:
                job = self.backend.run(qc, shots=settings.QUANTUM_SHOTS)
                result = job.result()
                counts = result.get_counts(qc)
            else:
                # Fallback to simulator
                job = Aer.get_backend('qasm_simulator').run(qc, shots=settings.QUANTUM_SHOTS)
                result = job.result()
                counts = result.get_counts(qc)
            
            # Process results
            allocations = self._process_quantum_results(counts, assets, returns.mean(), returns.cov())
            
            # Calculate portfolio metrics
            portfolio_metrics = self._calculate_portfolio_metrics(allocations, returns.mean(), returns.cov())
            
            # Apply ESG weighting if provided
            if esg_weight > 0:
                allocations = self._apply_esg_weighting(allocations, esg_weight)
            
            logger.info("Basic quantum optimization completed", 
                       expected_return=portfolio_metrics['expected_return'],
                       volatility=portfolio_metrics['volatility'])
            
            return {
                "method": "basic_quantum_optimization",
                "allocations": allocations,
                "metrics": portfolio_metrics,
                "quantum_circuit": {
                    "num_qubits": qc.num_qubits,
                    "depth": qc.depth(),
                    "gates": str(qc.count_ops())
                },
                "execution_info": {
                    "backend": self.backend.name if self.backend else "simulator",
                    "shots": settings.QUANTUM_SHOTS,
                    "status": "completed"
                }
            }
            
        except Exception as e:
            logger.error("Basic quantum optimization failed", error=str(e))
            raise
    
    def _ensemble_quantum_results(self, results: Dict, assets: List[str]) -> Dict:
        """Ensemble multiple quantum algorithm results"""
        try:
            # Collect weights from all algorithms
            all_weights = []
            for algorithm, result in results.items():
                if "weights" in result:
                    weights = list(result["weights"].values())
                    all_weights.append(weights)
            
            if not all_weights:
                raise ValueError("No valid weights found in results")
            
            # Calculate ensemble weights (simple average)
            ensemble_weights = np.mean(all_weights, axis=0)
            ensemble_weights = ensemble_weights / np.sum(ensemble_weights)  # Normalize
            
            # Create ensemble result
            ensemble_allocations = {asset: float(weight) for asset, weight in zip(assets, ensemble_weights)}
            
            return {
                "weights": ensemble_allocations,
                "algorithm_count": len(all_weights),
                "ensemble_method": "weighted_average"
            }
            
        except Exception as e:
            logger.error("Error creating ensemble result", error=str(e))
            raise
    
    def create_portfolio_optimization_circuit(self, num_assets: int, risk_matrix: np.ndarray, 
                                           return_vector: np.ndarray, risk_tolerance: float) -> QuantumCircuit:
        """Create quantum circuit for portfolio optimization"""
        from qiskit import QuantumRegister, ClassicalRegister
        
        num_qubits = num_assets
        
        # Create quantum circuit
        qc = QuantumCircuit(num_qubits, num_qubits)
        
        # Apply Hadamard gates to create superposition
        for i in range(num_qubits):
            qc.h(i)
        
        # Apply rotation gates based on expected returns
        for i in range(num_qubits):
            angle = return_vector[i] * np.pi
            qc.ry(angle, i)
        
        # Apply entangling gates based on risk matrix
        for i in range(num_qubits):
            for j in range(i + 1, num_qubits):
                if risk_matrix[i, j] > 0.1:  # Only entangle if correlation is significant
                    qc.cx(i, j)
                    qc.rz(risk_matrix[i, j] * np.pi, j)
                    qc.cx(i, j)
        
        # Apply final rotation based on risk tolerance
        for i in range(num_qubits):
            qc.rz(risk_tolerance * np.pi, i)
        
        # Measure all qubits
        qc.measure_all()
        
        return qc
    
    def _process_quantum_results(self, counts: Dict, assets: List[str], 
                               mean_returns: pd.Series, cov_matrix: pd.DataFrame) -> Dict[str, float]:
        """Process quantum measurement results into portfolio allocations"""
        # Get the most frequent measurement
        most_likely_state = max(counts, key=counts.get)
        
        # Convert binary string to allocations
        allocations = {}
        total_weight = 0
        
        for i, asset in enumerate(assets):
            if i < len(most_likely_state):
                # Weight based on qubit state and expected return
                weight = float(most_likely_state[i]) * (1 + mean_returns[asset])
                allocations[asset] = weight
                total_weight += weight
        
        # Normalize allocations
        if total_weight > 0:
            for asset in allocations:
                allocations[asset] = allocations[asset] / total_weight
        else:
            # Equal weight if no valid allocation
            equal_weight = 1.0 / len(assets)
            for asset in assets:
                allocations[asset] = equal_weight
        
        return allocations
    
    def _calculate_portfolio_metrics(self, allocations: Dict[str, float], 
                                   mean_returns: pd.Series, 
                                   cov_matrix: pd.DataFrame) -> Dict:
        """Calculate portfolio performance metrics"""
        # Convert allocations to vector
        alloc_vector = np.array([allocations[asset] for asset in mean_returns.index])
        
        # Calculate metrics
        expected_return = np.dot(alloc_vector, mean_returns)
        portfolio_variance = np.dot(alloc_vector.T, np.dot(cov_matrix, alloc_vector))
        volatility = np.sqrt(portfolio_variance)
        sharpe_ratio = expected_return / volatility if volatility > 0 else 0
        
        return {
            "expected_return": float(expected_return),
            "volatility": float(volatility),
            "sharpe_ratio": float(sharpe_ratio),
            "variance": float(portfolio_variance)
        }
    
    def _apply_esg_weighting(self, allocations: Dict[str, float], esg_weight: float) -> Dict[str, float]:
        """Apply ESG weighting to allocations"""
        # Mock ESG scores (in real implementation, these would come from ESG data provider)
        esg_scores = {
            asset: np.random.uniform(0.5, 1.0) for asset in allocations.keys()
        }
        
        # Adjust allocations based on ESG scores
        adjusted_allocations = {}
        total_weight = 0
        
        for asset, allocation in allocations.items():
            esg_adjustment = 1 + (esg_scores[asset] - 0.75) * esg_weight
            adjusted_allocation = allocation * esg_adjustment
            adjusted_allocations[asset] = adjusted_allocation
            total_weight += adjusted_allocation
        
        # Renormalize
        for asset in adjusted_allocations:
            adjusted_allocations[asset] = adjusted_allocations[asset] / total_weight
        
        return adjusted_allocations
    
    def create_quantum_circuit_visualization(self, num_assets: int) -> Dict:
        """Create quantum circuit visualization data"""
        from qiskit import QuantumRegister, ClassicalRegister
        
        qc = QuantumCircuit(num_assets, num_assets)
        
        # Add some quantum gates for visualization
        gates = []
        for i in range(num_assets):
            qc.h(i)
            gates.append({
                "type": "H",
                "qubit": i,
                "position": {"x": 0, "y": i}
            })
        
        for i in range(num_assets - 1):
            qc.cx(i, i + 1)
            gates.append({
                "type": "CNOT",
                "qubit": i,
                "targetQubit": i + 1,
                "position": {"x": 1, "y": i}
            })
        
        for i in range(num_assets):
            qc.measure(i, i)
            gates.append({
                "type": "MEASURE",
                "qubit": i,
                "position": {"x": 2, "y": i}
            })
        
        return {
            "qubits": num_assets,
            "depth": qc.depth(),
            "gates": gates,
            "circuit": str(qc)
        }

# Global quantum optimizer instance
quantum_optimizer = QuantumPortfolioOptimizer() 
import pandas as pd
from qiskit import QuantumCircuit
from qiskit_aer import Aer
from qiskit.algorithms import VQE, NumPyMinimumEigensolver
from qiskit.algorithms.optimizers import SPSA
from qiskit.circuit.library import TwoLocal
from qiskit.quantum_info import Pauli
from qiskit.primitives import Sampler
from qiskit_ibm_runtime import QiskitRuntimeService, Sampler as IBMSampler
from typing import Dict, List, Tuple, Optional
import structlog
from app.core.config import settings
from app.services.advanced_quantum_service import advanced_quantum_optimizer
from app.services.hybrid_algorithms import hybrid_optimizer
from app.services.quantum_circuits import quantum_circuit_library

logger = structlog.get_logger()

class QuantumPortfolioOptimizer:
    def __init__(self):
        self.service = None
        self.backend = None
        self._initialize_quantum_service()
    
    def _initialize_quantum_service(self):
        """Initialize IBM Quantum service if token is available"""
        if settings.IBM_QUANTUM_TOKEN:
            try:
                self.service = QiskitRuntimeService(
                    channel="ibm_quantum",
                    token=settings.IBM_QUANTUM_TOKEN
                )
                # Get the least busy backend
                self.backend = self.service.least_busy(
                    operational=True, 
                    simulator=False,
                    min_num_qubits=5
                )
                logger.info("Connected to IBM Quantum backend", backend=self.backend.name)
            except Exception as e:
                logger.warning("Failed to connect to IBM Quantum", error=str(e))
                self.backend = None
        else:
            logger.info("Using local quantum simulator")
            self.backend = Aer.get_backend('qasm_simulator')
    
    def get_quantum_status(self) -> Dict:
        """Get quantum computing system status"""
        try:
            if self.backend and hasattr(self.backend, 'properties'):
                properties = self.backend.properties()
                return {
                    "backend_name": self.backend.name,
                    "qubits": self.backend.configuration().n_qubits,
                    "coherence_time": properties.qubit_property(0, 'T1')[0] if properties else 0,
                    "gate_fidelity": properties.gate_property('cx', (0, 1), 'gate_fidelity')[0] if properties else 0,
                    "temperature": properties.qubit_property(0, 'temperature')[0] if properties else 0,
                    "error_rate": properties.qubit_property(0, 'readout_error')[0] if properties else 0,
                    "is_connected": True
                }
            else:
                return {
                    "backend_name": "qasm_simulator",
                    "qubits": 32,
                    "coherence_time": 0,
                    "gate_fidelity": 1.0,
                    "temperature": 0,
                    "error_rate": 0,
                    "is_connected": True
                }
        except Exception as e:
            logger.error("Error getting quantum status", error=str(e))
            return {
                "backend_name": "unknown",
                "qubits": 0,
                "coherence_time": 0,
                "gate_fidelity": 0,
                "temperature": 0,
                "error_rate": 1.0,
                "is_connected": False
            }
    
    def optimize_portfolio_quantum(self, assets: List[str], prices: pd.DataFrame, 
                                 risk_tolerance: float, target_return: float, 
                                 esg_weight: float = 0.3, algorithm: str = "advanced") -> Dict:
        """Optimize portfolio using quantum algorithms"""
        try:
            logger.info("Starting quantum portfolio optimization", 
                       num_assets=len(assets), algorithm=algorithm)
            
            # Calculate returns and covariance matrix
            returns = prices.pct_change().dropna()
            mean_returns = returns.mean()
            cov_matrix = returns.cov()
            
            if algorithm == "advanced":
                # Use advanced quantum algorithms
                return self._advanced_quantum_optimization(
                    assets, returns, risk_tolerance, target_return, esg_weight
                )
            elif algorithm == "hybrid":
                # Use hybrid quantum-classical algorithms
                return self._hybrid_quantum_optimization(
                    assets, returns, risk_tolerance, target_return, esg_weight
                )
            else:
                # Use basic quantum optimization
                return self._basic_quantum_optimization(
                    assets, returns, risk_tolerance, target_return, esg_weight
                )
                
        except Exception as e:
            logger.error("Quantum optimization failed", error=str(e))
            raise Exception(f"Quantum optimization failed: {str(e)}")
    
    def _advanced_quantum_optimization(self, assets: List[str], returns: pd.DataFrame,
                                     risk_tolerance: float, target_return: float, 
                                     esg_weight: float) -> Dict:
        """Advanced quantum optimization using multiple algorithms"""
        try:
            results = {}
            
            # 1. Quantum Annealing Optimization
            qaoa_result = advanced_quantum_optimizer.quantum_annealing_optimization(
                assets, returns, risk_tolerance, target_return
            )
            results["qaoa"] = qaoa_result
            
            # 2. Variational Quantum Eigensolver
            vqe_result = advanced_quantum_optimizer.variational_quantum_eigensolver(
                assets, returns, risk_tolerance
            )
            results["vqe"] = vqe_result
            
            # 3. Multi-objective Optimization
            objectives = {
                "risk": risk_tolerance,
                "return": target_return,
                "esg": esg_weight
            }
            multi_obj_result = advanced_quantum_optimizer.multi_objective_optimization(
                assets, returns, objectives
            )
            results["multi_objective"] = multi_obj_result
            
            # 4. Risk Parity Quantum Calculation
            risk_parity_result = advanced_quantum_optimizer.risk_parity_quantum_calculation(
                assets, returns
            )
            results["risk_parity"] = risk_parity_result
            
            # 5. Ensemble the results
            ensemble_result = self._ensemble_quantum_results(results, assets)
            
            return {
                "method": "advanced_quantum_optimization",
                "ensemble_result": ensemble_result,
                "algorithm_results": results,
                "quantum_circuit": {
                    "num_qubits": len(assets),
                    "algorithms_used": list(results.keys()),
                    "total_circuits": len(results)
                },
                "execution_info": {
                    "backend": self.backend.name if self.backend else "simulator",
                    "algorithms": list(results.keys()),
                    "status": "completed"
                }
            }
            
        except Exception as e:
            logger.error("Advanced quantum optimization failed", error=str(e))
            raise
    
    def _hybrid_quantum_optimization(self, assets: List[str], returns: pd.DataFrame,
                                   risk_tolerance: float, target_return: float, 
                                   esg_weight: float) -> Dict:
        """Hybrid quantum-classical optimization"""
        try:
            optimization_config = {
                "use_qaoa": True,
                "use_vqe": True,
                "use_monte_carlo": True,
                "risk_tolerance": risk_tolerance,
                "ansatz_type": "real_amplitudes",
                "num_simulations": 1000
            }
            
            hybrid_result = hybrid_optimizer.hybrid_optimization_pipeline(
                assets, returns, optimization_config
            )
            
            return {
                "method": "hybrid_quantum_classical_optimization",
                "hybrid_result": hybrid_result,
                "quantum_circuit": {
                    "num_qubits": len(assets),
                    "pipeline_steps": len(hybrid_result)
                },
                "execution_info": {
                    "backend": self.backend.name if self.backend else "simulator",
                    "pipeline": "hybrid_quantum_classical",
                    "status": "completed"
                }
            }
            
        except Exception as e:
            logger.error("Hybrid quantum optimization failed", error=str(e))
            raise
    
    def _basic_quantum_optimization(self, assets: List[str], returns: pd.DataFrame,
                                  risk_tolerance: float, target_return: float, 
                                  esg_weight: float) -> Dict:
        """Basic quantum optimization (original implementation)"""
        try:
            # Normalize data
            mean_returns_norm = (returns.mean() - returns.mean().min()) / (returns.mean().max() - returns.mean().min())
            cov_matrix_norm = returns.cov() / returns.cov().max().max()
            
            # Create quantum circuit
            qc = self.create_portfolio_optimization_circuit(
                len(assets), 
                cov_matrix_norm.values, 
                mean_returns_norm.values, 
                risk_tolerance
            )
            
            # Execute quantum circuit
            if self.backend:
                job = self.backend.run(qc, shots=settings.QUANTUM_SHOTS)
                result = job.result()
                counts = result.get_counts(qc)
            else:
                # Fallback to simulator
                job = Aer.get_backend('qasm_simulator').run(qc, shots=settings.QUANTUM_SHOTS)
                result = job.result()
                counts = result.get_counts(qc)
            
            # Process results
            allocations = self._process_quantum_results(counts, assets, returns.mean(), returns.cov())
            
            # Calculate portfolio metrics
            portfolio_metrics = self._calculate_portfolio_metrics(allocations, returns.mean(), returns.cov())
            
            # Apply ESG weighting if provided
            if esg_weight > 0:
                allocations = self._apply_esg_weighting(allocations, esg_weight)
            
            logger.info("Basic quantum optimization completed", 
                       expected_return=portfolio_metrics['expected_return'],
                       volatility=portfolio_metrics['volatility'])
            
            return {
                "method": "basic_quantum_optimization",
                "allocations": allocations,
                "metrics": portfolio_metrics,
                "quantum_circuit": {
                    "num_qubits": qc.num_qubits,
                    "depth": qc.depth(),
                    "gates": str(qc.count_ops())
                },
                "execution_info": {
                    "backend": self.backend.name if self.backend else "simulator",
                    "shots": settings.QUANTUM_SHOTS,
                    "status": "completed"
                }
            }
            
        except Exception as e:
            logger.error("Basic quantum optimization failed", error=str(e))
            raise
    
    def _ensemble_quantum_results(self, results: Dict, assets: List[str]) -> Dict:
        """Ensemble multiple quantum algorithm results"""
        try:
            # Collect weights from all algorithms
            all_weights = []
            for algorithm, result in results.items():
                if "weights" in result:
                    weights = list(result["weights"].values())
                    all_weights.append(weights)
            
            if not all_weights:
                raise ValueError("No valid weights found in results")
            
            # Calculate ensemble weights (simple average)
            ensemble_weights = np.mean(all_weights, axis=0)
            ensemble_weights = ensemble_weights / np.sum(ensemble_weights)  # Normalize
            
            # Create ensemble result
            ensemble_allocations = {asset: float(weight) for asset, weight in zip(assets, ensemble_weights)}
            
            return {
                "weights": ensemble_allocations,
                "algorithm_count": len(all_weights),
                "ensemble_method": "weighted_average"
            }
            
        except Exception as e:
            logger.error("Error creating ensemble result", error=str(e))
            raise
    
    def create_portfolio_optimization_circuit(self, num_assets: int, risk_matrix: np.ndarray, 
                                           return_vector: np.ndarray, risk_tolerance: float) -> QuantumCircuit:
        """Create quantum circuit for portfolio optimization"""
        from qiskit import QuantumRegister, ClassicalRegister
        
        num_qubits = num_assets
        
        # Create quantum circuit
        qc = QuantumCircuit(num_qubits, num_qubits)
        
        # Apply Hadamard gates to create superposition
        for i in range(num_qubits):
            qc.h(i)
        
        # Apply rotation gates based on expected returns
        for i in range(num_qubits):
            angle = return_vector[i] * np.pi
            qc.ry(angle, i)
        
        # Apply entangling gates based on risk matrix
        for i in range(num_qubits):
            for j in range(i + 1, num_qubits):
                if risk_matrix[i, j] > 0.1:  # Only entangle if correlation is significant
                    qc.cx(i, j)
                    qc.rz(risk_matrix[i, j] * np.pi, j)
                    qc.cx(i, j)
        
        # Apply final rotation based on risk tolerance
        for i in range(num_qubits):
            qc.rz(risk_tolerance * np.pi, i)
        
        # Measure all qubits
        qc.measure_all()
        
        return qc
    
    def _process_quantum_results(self, counts: Dict, assets: List[str], 
                               mean_returns: pd.Series, cov_matrix: pd.DataFrame) -> Dict[str, float]:
        """Process quantum measurement results into portfolio allocations"""
        # Get the most frequent measurement
        most_likely_state = max(counts, key=counts.get)
        
        # Convert binary string to allocations
        allocations = {}
        total_weight = 0
        
        for i, asset in enumerate(assets):
            if i < len(most_likely_state):
                # Weight based on qubit state and expected return
                weight = float(most_likely_state[i]) * (1 + mean_returns[asset])
                allocations[asset] = weight
                total_weight += weight
        
        # Normalize allocations
        if total_weight > 0:
            for asset in allocations:
                allocations[asset] = allocations[asset] / total_weight
        else:
            # Equal weight if no valid allocation
            equal_weight = 1.0 / len(assets)
            for asset in assets:
                allocations[asset] = equal_weight
        
        return allocations
    
    def _calculate_portfolio_metrics(self, allocations: Dict[str, float], 
                                   mean_returns: pd.Series, 
                                   cov_matrix: pd.DataFrame) -> Dict:
        """Calculate portfolio performance metrics"""
        # Convert allocations to vector
        alloc_vector = np.array([allocations[asset] for asset in mean_returns.index])
        
        # Calculate metrics
        expected_return = np.dot(alloc_vector, mean_returns)
        portfolio_variance = np.dot(alloc_vector.T, np.dot(cov_matrix, alloc_vector))
        volatility = np.sqrt(portfolio_variance)
        sharpe_ratio = expected_return / volatility if volatility > 0 else 0
        
        return {
            "expected_return": float(expected_return),
            "volatility": float(volatility),
            "sharpe_ratio": float(sharpe_ratio),
            "variance": float(portfolio_variance)
        }
    
    def _apply_esg_weighting(self, allocations: Dict[str, float], esg_weight: float) -> Dict[str, float]:
        """Apply ESG weighting to allocations"""
        # Mock ESG scores (in real implementation, these would come from ESG data provider)
        esg_scores = {
            asset: np.random.uniform(0.5, 1.0) for asset in allocations.keys()
        }
        
        # Adjust allocations based on ESG scores
        adjusted_allocations = {}
        total_weight = 0
        
        for asset, allocation in allocations.items():
            esg_adjustment = 1 + (esg_scores[asset] - 0.75) * esg_weight
            adjusted_allocation = allocation * esg_adjustment
            adjusted_allocations[asset] = adjusted_allocation
            total_weight += adjusted_allocation
        
        # Renormalize
        for asset in adjusted_allocations:
            adjusted_allocations[asset] = adjusted_allocations[asset] / total_weight
        
        return adjusted_allocations
    
    def create_quantum_circuit_visualization(self, num_assets: int) -> Dict:
        """Create quantum circuit visualization data"""
        from qiskit import QuantumRegister, ClassicalRegister
        
        qc = QuantumCircuit(num_assets, num_assets)
        
        # Add some quantum gates for visualization
        gates = []
        for i in range(num_assets):
            qc.h(i)
            gates.append({
                "type": "H",
                "qubit": i,
                "position": {"x": 0, "y": i}
            })
        
        for i in range(num_assets - 1):
            qc.cx(i, i + 1)
            gates.append({
                "type": "CNOT",
                "qubit": i,
                "targetQubit": i + 1,
                "position": {"x": 1, "y": i}
            })
        
        for i in range(num_assets):
            qc.measure(i, i)
            gates.append({
                "type": "MEASURE",
                "qubit": i,
                "position": {"x": 2, "y": i}
            })
        
        return {
            "qubits": num_assets,
            "depth": qc.depth(),
            "gates": gates,
            "circuit": str(qc)
        }

# Global quantum optimizer instance
quantum_optimizer = QuantumPortfolioOptimizer() 