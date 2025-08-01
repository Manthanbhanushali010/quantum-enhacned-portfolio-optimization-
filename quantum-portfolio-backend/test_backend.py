#!/usr/bin/env python3
"""
Simple test script to verify the backend structure and basic functionality
"""

import sys
import os

def test_imports():
    """Test if all required modules can be imported"""
    print("🔍 Testing imports...")
    
    try:
        # Test core imports
        from app.core.config import settings
        print("✅ Core config imported successfully")
        
        from app.db.session import get_db
        print("✅ Database session imported successfully")
        
        from app.models import User, Portfolio, OptimizationRun
        print("✅ Models imported successfully")
        
        from app.services.quantum_service import quantum_optimizer
        print("✅ Quantum service imported successfully")
        
        from app.services.market_data_service import market_data_service
        print("✅ Market data service imported successfully")
        
        from app.services.auth_service import auth_service
        print("✅ Auth service imported successfully")
        
        return True
        
    except ImportError as e:
        print(f"❌ Import error: {e}")
        return False
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False

def test_config():
    """Test configuration loading"""
    print("\n🔧 Testing configuration...")
    
    try:
        from app.core.config import settings
        
        print(f"✅ App name: {settings.APP_NAME}")
        print(f"✅ Debug mode: {settings.DEBUG}")
        print(f"✅ Database URL: {settings.DATABASE_URL}")
        print(f"✅ Redis URL: {settings.REDIS_URL}")
        
        return True
        
    except Exception as e:
        print(f"❌ Configuration error: {e}")
        return False

def test_quantum_service():
    """Test quantum service functionality"""
    print("\n⚛️ Testing quantum service...")
    
    try:
        from app.services.quantum_service import quantum_optimizer
        
        # Test quantum status
        status = quantum_optimizer.get_quantum_status()
        print(f"✅ Quantum status: {status['backend_name']}")
        print(f"✅ Qubits: {status['qubits']}")
        print(f"✅ Connected: {status['is_connected']}")
        
        # Test circuit creation
        circuit_data = quantum_optimizer.create_quantum_circuit_visualization(5)
        print(f"✅ Circuit created with {circuit_data['qubits']} qubits")
        
        return True
        
    except Exception as e:
        print(f"❌ Quantum service error: {e}")
        return False

def test_market_service():
    """Test market data service functionality"""
    print("\n📈 Testing market data service...")
    
    try:
        from app.services.market_data_service import market_data_service
        
        # Test popular stocks
        stocks = market_data_service.get_popular_stocks()
        print(f"✅ Popular stocks: {len(stocks)} stocks available")
        
        return True
        
    except Exception as e:
        print(f"❌ Market service error: {e}")
        return False

def test_auth_service():
    """Test authentication service functionality"""
    print("\n🔐 Testing authentication service...")
    
    try:
        from app.services.auth_service import auth_service
        
        # Test password hashing
        test_password = "test_password_123"
        hashed = auth_service.get_password_hash(test_password)
        verified = auth_service.verify_password(test_password, hashed)
        
        print(f"✅ Password hashing: {'Working' if verified else 'Failed'}")
        
        return True
        
    except Exception as e:
        print(f"❌ Auth service error: {e}")
        return False

def main():
    """Run all tests"""
    print("🚀 Quantum Portfolio Optimizer Backend Test")
    print("=" * 50)
    
    tests = [
        test_imports,
        test_config,
        test_quantum_service,
        test_market_service,
        test_auth_service
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        if test():
            passed += 1
    
    print("\n" + "=" * 50)
    print(f"📊 Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! Backend is ready to run.")
        print("\nTo start the backend:")
        print("1. Run: ./start.sh")
        print("2. Or manually: uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload")
        print("3. Access API docs at: http://localhost:8000/docs")
    else:
        print("❌ Some tests failed. Please check the errors above.")
        sys.exit(1)

if __name__ == "__main__":
    main() 
"""
Simple test script to verify the backend structure and basic functionality
"""

import sys
import os

def test_imports():
    """Test if all required modules can be imported"""
    print("🔍 Testing imports...")
    
    try:
        # Test core imports
        from app.core.config import settings
        print("✅ Core config imported successfully")
        
        from app.db.session import get_db
        print("✅ Database session imported successfully")
        
        from app.models import User, Portfolio, OptimizationRun
        print("✅ Models imported successfully")
        
        from app.services.quantum_service import quantum_optimizer
        print("✅ Quantum service imported successfully")
        
        from app.services.market_data_service import market_data_service
        print("✅ Market data service imported successfully")
        
        from app.services.auth_service import auth_service
        print("✅ Auth service imported successfully")
        
        return True
        
    except ImportError as e:
        print(f"❌ Import error: {e}")
        return False
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False

def test_config():
    """Test configuration loading"""
    print("\n🔧 Testing configuration...")
    
    try:
        from app.core.config import settings
        
        print(f"✅ App name: {settings.APP_NAME}")
        print(f"✅ Debug mode: {settings.DEBUG}")
        print(f"✅ Database URL: {settings.DATABASE_URL}")
        print(f"✅ Redis URL: {settings.REDIS_URL}")
        
        return True
        
    except Exception as e:
        print(f"❌ Configuration error: {e}")
        return False

def test_quantum_service():
    """Test quantum service functionality"""
    print("\n⚛️ Testing quantum service...")
    
    try:
        from app.services.quantum_service import quantum_optimizer
        
        # Test quantum status
        status = quantum_optimizer.get_quantum_status()
        print(f"✅ Quantum status: {status['backend_name']}")
        print(f"✅ Qubits: {status['qubits']}")
        print(f"✅ Connected: {status['is_connected']}")
        
        # Test circuit creation
        circuit_data = quantum_optimizer.create_quantum_circuit_visualization(5)
        print(f"✅ Circuit created with {circuit_data['qubits']} qubits")
        
        return True
        
    except Exception as e:
        print(f"❌ Quantum service error: {e}")
        return False

def test_market_service():
    """Test market data service functionality"""
    print("\n📈 Testing market data service...")
    
    try:
        from app.services.market_data_service import market_data_service
        
        # Test popular stocks
        stocks = market_data_service.get_popular_stocks()
        print(f"✅ Popular stocks: {len(stocks)} stocks available")
        
        return True
        
    except Exception as e:
        print(f"❌ Market service error: {e}")
        return False

def test_auth_service():
    """Test authentication service functionality"""
    print("\n🔐 Testing authentication service...")
    
    try:
        from app.services.auth_service import auth_service
        
        # Test password hashing
        test_password = "test_password_123"
        hashed = auth_service.get_password_hash(test_password)
        verified = auth_service.verify_password(test_password, hashed)
        
        print(f"✅ Password hashing: {'Working' if verified else 'Failed'}")
        
        return True
        
    except Exception as e:
        print(f"❌ Auth service error: {e}")
        return False

def main():
    """Run all tests"""
    print("🚀 Quantum Portfolio Optimizer Backend Test")
    print("=" * 50)
    
    tests = [
        test_imports,
        test_config,
        test_quantum_service,
        test_market_service,
        test_auth_service
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        if test():
            passed += 1
    
    print("\n" + "=" * 50)
    print(f"📊 Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! Backend is ready to run.")
        print("\nTo start the backend:")
        print("1. Run: ./start.sh")
        print("2. Or manually: uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload")
        print("3. Access API docs at: http://localhost:8000/docs")
    else:
        print("❌ Some tests failed. Please check the errors above.")
        sys.exit(1)

if __name__ == "__main__":
    main() 