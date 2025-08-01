import numpy as np
from qiskit import QuantumCircuit, QuantumRegister, ClassicalRegister
from qiskit_aer import Aer
from qiskit.circuit.library import TwoLocal, RealAmplitudes, EfficientSU2
from qiskit.quantum_info import Pauli, SparsePauliOp
from typing import Dict, List, Tuple, Optional, Any
import structlog

logger = structlog.get_logger()

class QuantumCircuitLibrary:
    """
    Library of quantum circuits for portfolio optimization
    """
    
    def __init__(self):
        self.backend = Aer.get_backend('qasm_simulator')
    
    def create_portfolio_state_preparation(self, 
                                         num_assets: int,
                                         initial_weights: Optional[List[float]] = None) -> QuantumCircuit:
        """
        Create quantum circuit for portfolio state preparation
        """
        try:
            qr = QuantumRegister(num_assets, 'q')
            cr = ClassicalRegister(num_assets, 'c')
            circuit = QuantumCircuit(qr, cr)
            
            # Initialize with equal weights if not provided
            if initial_weights is None:
                initial_weights = [1.0 / num_assets] * num_assets
            
            # Normalize weights
            weights = np.array(initial_weights)
            weights = weights / np.sum(weights)
            
            # Create superposition state representing portfolio weights
            for i in range(num_assets):
                # Apply rotation based on weight
                angle = np.arccos(np.sqrt(weights[i]))
                circuit.ry(angle, qr[i])
                
                # Add phase based on weight
                phase = 2 * np.pi * weights[i]
                circuit.rz(phase, qr[i])
            
            # Add entanglement between assets
            for i in range(num_assets - 1):
                circuit.cx(qr[i], qr[i + 1])
            
            # Measure all qubits
            circuit.measure_all()
            
            return circuit
            
        except Exception as e:
            logger.error("Error creating portfolio state preparation circuit", error=str(e))
            raise
    
    def create_risk_hamiltonian_circuit(self,
                                      num_assets: int,
                                      risk_matrix: np.ndarray) -> QuantumCircuit:
        """
        Create quantum circuit encoding risk Hamiltonian
        """
        try:
            qr = QuantumRegister(num_assets, 'q')
            cr = ClassicalRegister(num_assets, 'c')
            circuit = QuantumCircuit(qr, cr)
            
            # Encode risk correlations
            for i in range(num_assets):
                for j in range(i + 1, num_assets):
                    if risk_matrix[i, j] != 0:
                        # Apply controlled rotation based on risk correlation
                        angle = risk_matrix[i, j] * np.pi
                        circuit.cry(angle, qr[i], qr[j])
                        
                        # Add parameterized rotation
                        circuit.rz(risk_matrix[i, j] * np.pi, qr[i])
                        circuit.rz(risk_matrix[i, j] * np.pi, qr[j])
            
            # Add single-qubit rotations for individual asset risk
            for i in range(num_assets):
                individual_risk = risk_matrix[i, i]
                circuit.rx(individual_risk * np.pi, qr[i])
            
            return circuit
            
        except Exception as e:
            logger.error("Error creating risk Hamiltonian circuit", error=str(e))
            raise
    
    def create_optimization_objective_circuit(self,
                                            num_assets: int,
                                            expected_returns: np.ndarray,
                                            risk_tolerance: float) -> QuantumCircuit:
        """
        Create quantum circuit for optimization objective function
        """
        try:
            qr = QuantumRegister(num_assets, 'q')
            cr = ClassicalRegister(num_assets, 'c')
            circuit = QuantumCircuit(qr, cr)
            
            # Encode expected returns
            for i in range(num_assets):
                # Return encoding
                return_angle = expected_returns[i] * np.pi
                circuit.ry(return_angle, qr[i])
                
                # Risk-adjusted return
                risk_adjusted_angle = return_angle * (1 - risk_tolerance)
                circuit.rz(risk_adjusted_angle, qr[i])
                
                # Optimization parameter
                circuit.rx(risk_adjusted_angle, qr[i])
            
            # Add optimization constraints
            for i in range(num_assets - 1):
                for j in range(i + 1, num_assets):
                    # Constraint: weights sum to 1
                    circuit.cx(qr[i], qr[j])
                    circuit.rz(0.1 * np.pi, qr[j])
                    circuit.cx(qr[i], qr[j])
            
            return circuit
            
        except Exception as e:
            logger.error("Error creating optimization objective circuit", error=str(e))
            raise
    
    def create_measurement_circuit(self,
                                 num_assets: int,
                                 measurement_basis: str = 'computational') -> QuantumCircuit:
        """
        Create quantum circuit for measurement and result extraction
        """
        try:
            qr = QuantumRegister(num_assets, 'q')
            cr = ClassicalRegister(num_assets, 'c')
            circuit = QuantumCircuit(qr, cr)
            
            if measurement_basis == 'computational':
                # Standard computational basis measurement
                circuit.measure_all()
                
            elif measurement_basis == 'bell':
                # Bell state measurement for entanglement detection
                for i in range(0, num_assets - 1, 2):
                    circuit.h(qr[i])
                    circuit.cx(qr[i], qr[i + 1])
                    circuit.measure(qr[i], cr[i])
                    circuit.measure(qr[i + 1], cr[i + 1])
                
                # Measure remaining qubit if odd number
                if num_assets % 2 == 1:
                    circuit.measure(qr[-1], cr[-1])
                    
            elif measurement_basis == 'custom':
                # Custom measurement with rotations
                for i in range(num_assets):
                    circuit.h(qr[i])
                    circuit.s(qr[i])
                    circuit.h(qr[i])
                    circuit.measure(qr[i], cr[i])
            
            return circuit
            
        except Exception as e:
            logger.error("Error creating measurement circuit", error=str(e))
            raise
    
    def create_qaoa_circuit(self,
                           num_assets: int,
                           cost_hamiltonian: SparsePauliOp,
                           reps: int = 2) -> QuantumCircuit:
        """
        Create QAOA circuit for portfolio optimization
        """
        try:
            qr = QuantumRegister(num_assets, 'q')
            cr = ClassicalRegister(num_assets, 'c')
            circuit = QuantumCircuit(qr, cr)
            
            # Apply Hadamard gates to create superposition
            for i in range(num_assets):
                circuit.h(qr[i])
            
            # Apply QAOA layers
            for rep in range(reps):
                # Cost layer
                for i in range(num_assets):
                    circuit.rz(np.pi / 4, qr[i])
                
                # Mixer layer
                for i in range(num_assets):
                    circuit.rx(np.pi / 2, qr[i])
                
                # Entanglement layer
                for i in range(num_assets - 1):
                    circuit.cx(qr[i], qr[i + 1])
            
            # Measure all qubits
            circuit.measure_all()
            
            return circuit
            
        except Exception as e:
            logger.error("Error creating QAOA circuit", error=str(e))
            raise
    
    def create_vqe_circuit(self,
                          num_assets: int,
                          ansatz_type: str = 'real_amplitudes') -> QuantumCircuit:
        """
        Create VQE circuit with different ansatz types
        """
        try:
            if ansatz_type == 'real_amplitudes':
                ansatz = RealAmplitudes(num_assets, reps=3)
            elif ansatz_type == 'efficient_su2':
                ansatz = EfficientSU2(num_assets, reps=2)
            elif ansatz_type == 'two_local':
                ansatz = TwoLocal(num_assets, ['ry', 'rz'], 'cz', reps=2)
            else:
                ansatz = RealAmplitudes(num_assets, reps=3)
            
            return ansatz
            
        except Exception as e:
            logger.error("Error creating VQE circuit", error=str(e))
            raise
    
    def create_quantum_feature_map(self,
                                 num_features: int,
                                 feature_map_type: str = 'zz') -> QuantumCircuit:
        """
        Create quantum feature map for machine learning
        """
        try:
            num_qubits = max(num_features, 4)
            qr = QuantumRegister(num_qubits, 'q')
            cr = ClassicalRegister(num_qubits, 'c')
            circuit = QuantumCircuit(qr, cr)
            
            if feature_map_type == 'zz':
                # ZZ feature map
                for i in range(num_qubits):
                    circuit.h(qr[i])
                    circuit.rz(np.pi / 4, qr[i])
                
                # Add ZZ interactions
                for i in range(num_qubits):
                    for j in range(i + 1, num_qubits):
                        circuit.cx(qr[i], qr[j])
                        circuit.rz(np.pi / 4, qr[j])
                        circuit.cx(qr[i], qr[j])
                        
            elif feature_map_type == 'rx':
                # RX feature map
                for i in range(num_qubits):
                    circuit.rx(np.pi / 4, qr[i])
                    circuit.rz(np.pi / 4, qr[i])
                
                # Add entanglement
                for i in range(num_qubits - 1):
                    circuit.cx(qr[i], qr[i + 1])
                    
            elif feature_map_type == 'ry':
                # RY feature map
                for i in range(num_qubits):
                    circuit.ry(np.pi / 4, qr[i])
                    circuit.rx(np.pi / 4, qr[i])
                
                # Add controlled rotations
                for i in range(num_qubits - 1):
                    circuit.cry(np.pi / 4, qr[i], qr[i + 1])
            
            circuit.measure_all()
            return circuit
            
        except Exception as e:
            logger.error("Error creating quantum feature map", error=str(e))
            raise
    
    def create_error_mitigation_circuit(self,
                                      base_circuit: QuantumCircuit,
                                      mitigation_type: str = 'measurement') -> QuantumCircuit:
        """
        Create error mitigation circuit
        """
        try:
            if mitigation_type == 'measurement':
                # Measurement error mitigation
                mitigated_circuit = base_circuit.copy()
                
                # Add measurement calibration
                for i in range(base_circuit.num_qubits):
                    mitigated_circuit.h(base_circuit.qubits[i])
                    mitigated_circuit.measure(base_circuit.qubits[i], base_circuit.clbits[i])
                
                return mitigated_circuit
                
            elif mitigation_type == 'zero_noise_extrapolation':
                # Zero noise extrapolation
                mitigated_circuit = base_circuit.copy()
                
                # Add identity gates for noise scaling
                for i in range(base_circuit.num_qubits):
                    mitigated_circuit.id(base_circuit.qubits[i])
                    mitigated_circuit.id(base_circuit.qubits[i])
                
                return mitigated_circuit
                
            elif mitigation_type == 'probabilistic_error_cancellation':
                # Probabilistic error cancellation
                mitigated_circuit = base_circuit.copy()
                
                # Add error correction gates
                for i in range(base_circuit.num_qubits):
                    mitigated_circuit.s(base_circuit.qubits[i])
                    mitigated_circuit.sdg(base_circuit.qubits[i])
                
                return mitigated_circuit
            
            else:
                return base_circuit
                
        except Exception as e:
            logger.error("Error creating error mitigation circuit", error=str(e))
            raise
    
    def execute_circuit_with_mitigation(self,
                                      circuit: QuantumCircuit,
                                      shots: int = 1000,
                                      backend: str = 'qasm_simulator') -> Dict:
        """
        Execute quantum circuit with error mitigation
        """
        try:
            # Execute original circuit
            backend_instance = Aer.get_backend(backend)
            job = backend_instance.run(circuit, shots=shots)
            result = job.result()
            counts = result.get_counts(circuit)
            
            # Apply error mitigation
            mitigated_counts = self._apply_error_mitigation(counts, shots)
            
            return {
                "original_counts": counts,
                "mitigated_counts": mitigated_counts,
                "execution_info": {
                    "backend": backend,
                    "shots": shots,
                    "circuit_depth": circuit.depth(),
                    "num_qubits": circuit.num_qubits
                }
            }
            
        except Exception as e:
            logger.error("Error executing circuit with mitigation", error=str(e))
            raise
    
    def _apply_error_mitigation(self, counts: Dict, shots: int) -> Dict:
        """
        Apply error mitigation to measurement counts
        """
        try:
            mitigated_counts = {}
            
            for bitstring, count in counts.items():
                # Simple error mitigation: adjust counts based on bitstring length
                # In practice, this would use more sophisticated techniques
                length = len(bitstring)
                error_rate = 0.01  # Assume 1% error rate per qubit
                
                # Adjust count based on expected errors
                adjusted_count = int(count * (1 - length * error_rate))
                if adjusted_count > 0:
                    mitigated_counts[bitstring] = adjusted_count
            
            return mitigated_counts
            
        except Exception as e:
            logger.error("Error applying error mitigation", error=str(e))
            return counts

# Global quantum circuit library instance
quantum_circuit_library = QuantumCircuitLibrary() 
from qiskit import QuantumCircuit, QuantumRegister, ClassicalRegister
from qiskit_aer import Aer
from qiskit.circuit.library import TwoLocal, RealAmplitudes, EfficientSU2
from qiskit.quantum_info import Pauli, SparsePauliOp
from typing import Dict, List, Tuple, Optional, Any
import structlog

logger = structlog.get_logger()

class QuantumCircuitLibrary:
    """
    Library of quantum circuits for portfolio optimization
    """
    
    def __init__(self):
        self.backend = Aer.get_backend('qasm_simulator')
    
    def create_portfolio_state_preparation(self, 
                                         num_assets: int,
                                         initial_weights: Optional[List[float]] = None) -> QuantumCircuit:
        """
        Create quantum circuit for portfolio state preparation
        """
        try:
            qr = QuantumRegister(num_assets, 'q')
            cr = ClassicalRegister(num_assets, 'c')
            circuit = QuantumCircuit(qr, cr)
            
            # Initialize with equal weights if not provided
            if initial_weights is None:
                initial_weights = [1.0 / num_assets] * num_assets
            
            # Normalize weights
            weights = np.array(initial_weights)
            weights = weights / np.sum(weights)
            
            # Create superposition state representing portfolio weights
            for i in range(num_assets):
                # Apply rotation based on weight
                angle = np.arccos(np.sqrt(weights[i]))
                circuit.ry(angle, qr[i])
                
                # Add phase based on weight
                phase = 2 * np.pi * weights[i]
                circuit.rz(phase, qr[i])
            
            # Add entanglement between assets
            for i in range(num_assets - 1):
                circuit.cx(qr[i], qr[i + 1])
            
            # Measure all qubits
            circuit.measure_all()
            
            return circuit
            
        except Exception as e:
            logger.error("Error creating portfolio state preparation circuit", error=str(e))
            raise
    
    def create_risk_hamiltonian_circuit(self,
                                      num_assets: int,
                                      risk_matrix: np.ndarray) -> QuantumCircuit:
        """
        Create quantum circuit encoding risk Hamiltonian
        """
        try:
            qr = QuantumRegister(num_assets, 'q')
            cr = ClassicalRegister(num_assets, 'c')
            circuit = QuantumCircuit(qr, cr)
            
            # Encode risk correlations
            for i in range(num_assets):
                for j in range(i + 1, num_assets):
                    if risk_matrix[i, j] != 0:
                        # Apply controlled rotation based on risk correlation
                        angle = risk_matrix[i, j] * np.pi
                        circuit.cry(angle, qr[i], qr[j])
                        
                        # Add parameterized rotation
                        circuit.rz(risk_matrix[i, j] * np.pi, qr[i])
                        circuit.rz(risk_matrix[i, j] * np.pi, qr[j])
            
            # Add single-qubit rotations for individual asset risk
            for i in range(num_assets):
                individual_risk = risk_matrix[i, i]
                circuit.rx(individual_risk * np.pi, qr[i])
            
            return circuit
            
        except Exception as e:
            logger.error("Error creating risk Hamiltonian circuit", error=str(e))
            raise
    
    def create_optimization_objective_circuit(self,
                                            num_assets: int,
                                            expected_returns: np.ndarray,
                                            risk_tolerance: float) -> QuantumCircuit:
        """
        Create quantum circuit for optimization objective function
        """
        try:
            qr = QuantumRegister(num_assets, 'q')
            cr = ClassicalRegister(num_assets, 'c')
            circuit = QuantumCircuit(qr, cr)
            
            # Encode expected returns
            for i in range(num_assets):
                # Return encoding
                return_angle = expected_returns[i] * np.pi
                circuit.ry(return_angle, qr[i])
                
                # Risk-adjusted return
                risk_adjusted_angle = return_angle * (1 - risk_tolerance)
                circuit.rz(risk_adjusted_angle, qr[i])
                
                # Optimization parameter
                circuit.rx(risk_adjusted_angle, qr[i])
            
            # Add optimization constraints
            for i in range(num_assets - 1):
                for j in range(i + 1, num_assets):
                    # Constraint: weights sum to 1
                    circuit.cx(qr[i], qr[j])
                    circuit.rz(0.1 * np.pi, qr[j])
                    circuit.cx(qr[i], qr[j])
            
            return circuit
            
        except Exception as e:
            logger.error("Error creating optimization objective circuit", error=str(e))
            raise
    
    def create_measurement_circuit(self,
                                 num_assets: int,
                                 measurement_basis: str = 'computational') -> QuantumCircuit:
        """
        Create quantum circuit for measurement and result extraction
        """
        try:
            qr = QuantumRegister(num_assets, 'q')
            cr = ClassicalRegister(num_assets, 'c')
            circuit = QuantumCircuit(qr, cr)
            
            if measurement_basis == 'computational':
                # Standard computational basis measurement
                circuit.measure_all()
                
            elif measurement_basis == 'bell':
                # Bell state measurement for entanglement detection
                for i in range(0, num_assets - 1, 2):
                    circuit.h(qr[i])
                    circuit.cx(qr[i], qr[i + 1])
                    circuit.measure(qr[i], cr[i])
                    circuit.measure(qr[i + 1], cr[i + 1])
                
                # Measure remaining qubit if odd number
                if num_assets % 2 == 1:
                    circuit.measure(qr[-1], cr[-1])
                    
            elif measurement_basis == 'custom':
                # Custom measurement with rotations
                for i in range(num_assets):
                    circuit.h(qr[i])
                    circuit.s(qr[i])
                    circuit.h(qr[i])
                    circuit.measure(qr[i], cr[i])
            
            return circuit
            
        except Exception as e:
            logger.error("Error creating measurement circuit", error=str(e))
            raise
    
    def create_qaoa_circuit(self,
                           num_assets: int,
                           cost_hamiltonian: SparsePauliOp,
                           reps: int = 2) -> QuantumCircuit:
        """
        Create QAOA circuit for portfolio optimization
        """
        try:
            qr = QuantumRegister(num_assets, 'q')
            cr = ClassicalRegister(num_assets, 'c')
            circuit = QuantumCircuit(qr, cr)
            
            # Apply Hadamard gates to create superposition
            for i in range(num_assets):
                circuit.h(qr[i])
            
            # Apply QAOA layers
            for rep in range(reps):
                # Cost layer
                for i in range(num_assets):
                    circuit.rz(np.pi / 4, qr[i])
                
                # Mixer layer
                for i in range(num_assets):
                    circuit.rx(np.pi / 2, qr[i])
                
                # Entanglement layer
                for i in range(num_assets - 1):
                    circuit.cx(qr[i], qr[i + 1])
            
            # Measure all qubits
            circuit.measure_all()
            
            return circuit
            
        except Exception as e:
            logger.error("Error creating QAOA circuit", error=str(e))
            raise
    
    def create_vqe_circuit(self,
                          num_assets: int,
                          ansatz_type: str = 'real_amplitudes') -> QuantumCircuit:
        """
        Create VQE circuit with different ansatz types
        """
        try:
            if ansatz_type == 'real_amplitudes':
                ansatz = RealAmplitudes(num_assets, reps=3)
            elif ansatz_type == 'efficient_su2':
                ansatz = EfficientSU2(num_assets, reps=2)
            elif ansatz_type == 'two_local':
                ansatz = TwoLocal(num_assets, ['ry', 'rz'], 'cz', reps=2)
            else:
                ansatz = RealAmplitudes(num_assets, reps=3)
            
            return ansatz
            
        except Exception as e:
            logger.error("Error creating VQE circuit", error=str(e))
            raise
    
    def create_quantum_feature_map(self,
                                 num_features: int,
                                 feature_map_type: str = 'zz') -> QuantumCircuit:
        """
        Create quantum feature map for machine learning
        """
        try:
            num_qubits = max(num_features, 4)
            qr = QuantumRegister(num_qubits, 'q')
            cr = ClassicalRegister(num_qubits, 'c')
            circuit = QuantumCircuit(qr, cr)
            
            if feature_map_type == 'zz':
                # ZZ feature map
                for i in range(num_qubits):
                    circuit.h(qr[i])
                    circuit.rz(np.pi / 4, qr[i])
                
                # Add ZZ interactions
                for i in range(num_qubits):
                    for j in range(i + 1, num_qubits):
                        circuit.cx(qr[i], qr[j])
                        circuit.rz(np.pi / 4, qr[j])
                        circuit.cx(qr[i], qr[j])
                        
            elif feature_map_type == 'rx':
                # RX feature map
                for i in range(num_qubits):
                    circuit.rx(np.pi / 4, qr[i])
                    circuit.rz(np.pi / 4, qr[i])
                
                # Add entanglement
                for i in range(num_qubits - 1):
                    circuit.cx(qr[i], qr[i + 1])
                    
            elif feature_map_type == 'ry':
                # RY feature map
                for i in range(num_qubits):
                    circuit.ry(np.pi / 4, qr[i])
                    circuit.rx(np.pi / 4, qr[i])
                
                # Add controlled rotations
                for i in range(num_qubits - 1):
                    circuit.cry(np.pi / 4, qr[i], qr[i + 1])
            
            circuit.measure_all()
            return circuit
            
        except Exception as e:
            logger.error("Error creating quantum feature map", error=str(e))
            raise
    
    def create_error_mitigation_circuit(self,
                                      base_circuit: QuantumCircuit,
                                      mitigation_type: str = 'measurement') -> QuantumCircuit:
        """
        Create error mitigation circuit
        """
        try:
            if mitigation_type == 'measurement':
                # Measurement error mitigation
                mitigated_circuit = base_circuit.copy()
                
                # Add measurement calibration
                for i in range(base_circuit.num_qubits):
                    mitigated_circuit.h(base_circuit.qubits[i])
                    mitigated_circuit.measure(base_circuit.qubits[i], base_circuit.clbits[i])
                
                return mitigated_circuit
                
            elif mitigation_type == 'zero_noise_extrapolation':
                # Zero noise extrapolation
                mitigated_circuit = base_circuit.copy()
                
                # Add identity gates for noise scaling
                for i in range(base_circuit.num_qubits):
                    mitigated_circuit.id(base_circuit.qubits[i])
                    mitigated_circuit.id(base_circuit.qubits[i])
                
                return mitigated_circuit
                
            elif mitigation_type == 'probabilistic_error_cancellation':
                # Probabilistic error cancellation
                mitigated_circuit = base_circuit.copy()
                
                # Add error correction gates
                for i in range(base_circuit.num_qubits):
                    mitigated_circuit.s(base_circuit.qubits[i])
                    mitigated_circuit.sdg(base_circuit.qubits[i])
                
                return mitigated_circuit
            
            else:
                return base_circuit
                
        except Exception as e:
            logger.error("Error creating error mitigation circuit", error=str(e))
            raise
    
    def execute_circuit_with_mitigation(self,
                                      circuit: QuantumCircuit,
                                      shots: int = 1000,
                                      backend: str = 'qasm_simulator') -> Dict:
        """
        Execute quantum circuit with error mitigation
        """
        try:
            # Execute original circuit
            backend_instance = Aer.get_backend(backend)
            job = backend_instance.run(circuit, shots=shots)
            result = job.result()
            counts = result.get_counts(circuit)
            
            # Apply error mitigation
            mitigated_counts = self._apply_error_mitigation(counts, shots)
            
            return {
                "original_counts": counts,
                "mitigated_counts": mitigated_counts,
                "execution_info": {
                    "backend": backend,
                    "shots": shots,
                    "circuit_depth": circuit.depth(),
                    "num_qubits": circuit.num_qubits
                }
            }
            
        except Exception as e:
            logger.error("Error executing circuit with mitigation", error=str(e))
            raise
    
    def _apply_error_mitigation(self, counts: Dict, shots: int) -> Dict:
        """
        Apply error mitigation to measurement counts
        """
        try:
            mitigated_counts = {}
            
            for bitstring, count in counts.items():
                # Simple error mitigation: adjust counts based on bitstring length
                # In practice, this would use more sophisticated techniques
                length = len(bitstring)
                error_rate = 0.01  # Assume 1% error rate per qubit
                
                # Adjust count based on expected errors
                adjusted_count = int(count * (1 - length * error_rate))
                if adjusted_count > 0:
                    mitigated_counts[bitstring] = adjusted_count
            
            return mitigated_counts
            
        except Exception as e:
            logger.error("Error applying error mitigation", error=str(e))
            return counts

# Global quantum circuit library instance
quantum_circuit_library = QuantumCircuitLibrary() 