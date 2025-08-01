from pydantic import BaseModel
from typing import Dict, Any, List, Optional

class QuantumStatus(BaseModel):
    backend_name: str
    qubits: int
    coherence_time: float
    gate_fidelity: float
    temperature: float
    error_rate: float
    is_connected: bool

class QuantumGate(BaseModel):
    type: str
    qubit: int
    target_qubit: Optional[int] = None
    parameters: Optional[Dict[str, Any]] = None

class QuantumCircuit(BaseModel):
    qubits: int
    depth: int
    gates: List[QuantumGate]
    circuit_string: str 
from typing import Dict, Any, List, Optional

class QuantumStatus(BaseModel):
    backend_name: str
    qubits: int
    coherence_time: float
    gate_fidelity: float
    temperature: float
    error_rate: float
    is_connected: bool

class QuantumGate(BaseModel):
    type: str
    qubit: int
    target_qubit: Optional[int] = None
    parameters: Optional[Dict[str, Any]] = None

class QuantumCircuit(BaseModel):
    qubits: int
    depth: int
    gates: List[QuantumGate]
    circuit_string: str 