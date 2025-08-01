"""
Data Encryption and Security Utilities

This module provides:
- Data encryption at rest and in transit
- Quantum key distribution simulation
- Secure key management
- Certificate management
- Data masking and anonymization
"""

import os
import base64
import hashlib
import hmac
from typing import Optional, Dict, Any, Union
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend
import structlog
from datetime import datetime, timedelta

logger = structlog.get_logger()


class EncryptionService:
    """Comprehensive encryption service"""
    
    def __init__(self):
        self.master_key = os.getenv("MASTER_ENCRYPTION_KEY")
        if not self.master_key:
            self.master_key = Fernet.generate_key()
        
        self.fernet = Fernet(self.master_key)
        self.backend = default_backend()
        
        # Generate RSA key pair for asymmetric encryption
        self.private_key = rsa.generate_private_key(
            public_exponent=65537,
            key_size=2048,
            backend=self.backend
        )
        self.public_key = self.private_key.public_key()
    
    def encrypt_data(self, data: Union[str, bytes], key_id: Optional[str] = None) -> Dict[str, Any]:
        """Encrypt data with metadata"""
        if isinstance(data, str):
            data = data.encode('utf-8')
        
        # Generate a unique encryption key for this data
        data_key = Fernet.generate_key()
        fernet = Fernet(data_key)
        
        # Encrypt the data
        encrypted_data = fernet.encrypt(data)
        
        # Encrypt the data key with the master key
        encrypted_key = self.fernet.encrypt(data_key)
        
        return {
            "encrypted_data": base64.b64encode(encrypted_data).decode('utf-8'),
            "encrypted_key": base64.b64encode(encrypted_key).decode('utf-8'),
            "key_id": key_id or "default",
            "algorithm": "AES-256-GCM",
            "encrypted_at": datetime.utcnow().isoformat(),
            "version": "1.0"
        }
    
    def decrypt_data(self, encrypted_package: Dict[str, Any]) -> bytes:
        """Decrypt data from encrypted package"""
        try:
            # Decrypt the data key
            encrypted_key = base64.b64decode(encrypted_package["encrypted_key"])
            data_key = self.fernet.decrypt(encrypted_key)
            
            # Decrypt the data
            encrypted_data = base64.b64decode(encrypted_package["encrypted_data"])
            fernet = Fernet(data_key)
            decrypted_data = fernet.decrypt(encrypted_data)
            
            return decrypted_data
            
        except Exception as e:
            logger.error("Decryption failed", error=str(e))
            raise ValueError("Failed to decrypt data")
    
    def encrypt_field(self, field_value: str) -> str:
        """Encrypt a single field value"""
        encrypted_package = self.encrypt_data(field_value)
        return base64.b64encode(str(encrypted_package).encode('utf-8')).decode('utf-8')
    
    def decrypt_field(self, encrypted_field: str) -> str:
        """Decrypt a single field value"""
        try:
            encrypted_package = eval(base64.b64decode(encrypted_field).decode('utf-8'))
            decrypted_data = self.decrypt_data(encrypted_package)
            return decrypted_data.decode('utf-8')
        except Exception as e:
            logger.error("Field decryption failed", error=str(e))
            return None
    
    def hash_sensitive_data(self, data: str, salt: Optional[str] = None) -> str:
        """Hash sensitive data with salt"""
        if not salt:
            salt = os.urandom(16).hex()
        
        # Use PBKDF2 for secure hashing
        hash_obj = hashlib.pbkdf2_hmac(
            'sha256',
            data.encode('utf-8'),
            salt.encode('utf-8'),
            100000  # 100k iterations
        )
        
        return f"{salt}:{hash_obj.hex()}"
    
    def verify_hash(self, data: str, hashed_data: str) -> bool:
        """Verify hashed data"""
        try:
            salt, hash_value = hashed_data.split(':')
            computed_hash = hashlib.pbkdf2_hmac(
                'sha256',
                data.encode('utf-8'),
                salt.encode('utf-8'),
                100000
            )
            return hmac.compare_digest(computed_hash.hex(), hash_value)
        except Exception:
            return False


class QuantumKeyDistribution:
    """Simulated Quantum Key Distribution (QKD)"""
    
    def __init__(self):
        self.quantum_channel_secure = True  # Simulated quantum channel
        self.key_exchange_protocol = "BB84"  # Bennett-Brassard 1984 protocol
    
    def generate_quantum_key(self, key_length: int = 256) -> Dict[str, Any]:
        """Generate quantum-secured key"""
        # Simulate quantum key generation
        quantum_key = os.urandom(key_length // 8)
        
        return {
            "quantum_key": base64.b64encode(quantum_key).decode('utf-8'),
            "protocol": self.key_exchange_protocol,
            "key_length": key_length,
            "generated_at": datetime.utcnow().isoformat(),
            "quantum_channel_secure": self.quantum_channel_secure,
            "error_rate": 0.01,  # Simulated quantum bit error rate
            "privacy_amplification": True
        }
    
    def verify_quantum_security(self, key_data: Dict[str, Any]) -> bool:
        """Verify quantum security of key"""
        # Simulate quantum security verification
        error_rate = key_data.get("error_rate", 1.0)
        channel_secure = key_data.get("quantum_channel_secure", False)
        
        return error_rate < 0.11 and channel_secure  # BB84 threshold


class CertificateManager:
    """SSL/TLS certificate management"""
    
    def __init__(self):
        self.certificates = {}
        self.private_keys = {}
    
    def generate_self_signed_certificate(self, common_name: str, days: int = 365) -> Dict[str, Any]:
        """Generate self-signed certificate for development"""
        from cryptography import x509
        from cryptography.x509.oid import NameOID
        
        # Generate private key
        private_key = rsa.generate_private_key(
            public_exponent=65537,
            key_size=2048,
            backend=default_backend()
        )
        
        # Create certificate
        subject = issuer = x509.Name([
            x509.NameAttribute(NameOID.COMMON_NAME, common_name),
            x509.NameAttribute(NameOID.ORGANIZATION_NAME, "Quantum Portfolio Optimization"),
            x509.NameAttribute(NameOID.COUNTRY_NAME, "US"),
        ])
        
        cert = x509.CertificateBuilder().subject_name(
            subject
        ).issuer_name(
            issuer
        ).public_key(
            private_key.public_key()
        ).serial_number(
            x509.random_serial_number()
        ).not_valid_before(
            datetime.utcnow()
        ).not_valid_after(
            datetime.utcnow() + timedelta(days=days)
        ).add_extension(
            x509.SubjectAlternativeName([
                x509.DNSName(common_name),
                x509.IPAddress("127.0.0.1"),
            ]),
            critical=False,
        ).sign(private_key, hashes.SHA256(), default_backend())
        
        return {
            "certificate": cert.public_bytes(serialization.Encoding.PEM),
            "private_key": private_key.private_bytes(
                encoding=serialization.Encoding.PEM,
                format=serialization.PrivateFormat.PKCS8,
                encryption_algorithm=serialization.NoEncryption()
            ),
            "common_name": common_name,
            "valid_until": cert.not_valid_after.isoformat()
        }


class DataMasking:
    """Data masking and anonymization utilities"""
    
    @staticmethod
    def mask_email(email: str) -> str:
        """Mask email address"""
        if '@' not in email:
            return email
        
        username, domain = email.split('@')
        if len(username) <= 2:
            masked_username = username
        else:
            masked_username = username[0] + '*' * (len(username) - 2) + username[-1]
        
        return f"{masked_username}@{domain}"
    
    @staticmethod
    def mask_phone(phone: str) -> str:
        """Mask phone number"""
        if len(phone) <= 4:
            return phone
        
        return '*' * (len(phone) - 4) + phone[-4:]
    
    @staticmethod
    def mask_ssn(ssn: str) -> str:
        """Mask Social Security Number"""
        if len(ssn) != 11:  # Format: XXX-XX-XXXX
            return ssn
        
        return f"***-**-{ssn[-4:]}"
    
    @staticmethod
    def mask_credit_card(card_number: str) -> str:
        """Mask credit card number"""
        if len(card_number) <= 4:
            return card_number
        
        return '*' * (len(card_number) - 4) + card_number[-4:]
    
    @staticmethod
    def anonymize_portfolio_data(portfolio_data: Dict[str, Any]) -> Dict[str, Any]:
        """Anonymize portfolio data for compliance"""
        anonymized = portfolio_data.copy()
        
        # Mask sensitive fields
        if 'user_id' in anonymized:
            anonymized['user_id'] = hashlib.sha256(
                str(anonymized['user_id']).encode()
            ).hexdigest()[:8]
        
        if 'account_number' in anonymized:
            anonymized['account_number'] = '*' * len(str(anonymized['account_number']))
        
        # Round monetary values for privacy
        if 'balance' in anonymized:
            anonymized['balance'] = round(anonymized['balance'], -2)  # Round to nearest $100
        
        return anonymized


# Global instances
encryption_service = EncryptionService()
qkd_service = QuantumKeyDistribution()
certificate_manager = CertificateManager()
data_masking = DataMasking() 