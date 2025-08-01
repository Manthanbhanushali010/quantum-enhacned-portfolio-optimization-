#!/bin/bash

# Quantum Portfolio Optimizer Backend Startup Script

echo "🚀 Starting Quantum Portfolio Optimizer Backend..."

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3.11+ first."
    exit 1
fi

# Check Python version
python_version=$(python3 -c 'import sys; print(".".join(map(str, sys.version_info[:2])))')
required_version="3.11"

if [ "$(printf '%s\n' "$required_version" "$python_version" | sort -V | head -n1)" != "$required_version" ]; then
    echo "❌ Python $python_version is installed. Python $required_version+ is required."
    exit 1
fi

echo "✅ Python $python_version detected"

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "📥 Installing dependencies..."
pip install -r requirements.txt

# Check if .env file exists
if [ ! -f ".env" ]; then
    echo "⚙️ Creating .env file..."
    cat > .env << EOF
# Application
SECRET_KEY=your-super-secret-key-change-in-production
DEBUG=True

# Database
DATABASE_URL=postgresql://postgres:password@localhost:5432/quantum_portfolio

# Redis
REDIS_URL=redis://localhost:6379

# Quantum Computing
IBM_QUANTUM_TOKEN=

# Market Data
ALPHA_VANTAGE_API_KEY=

# CORS
ALLOWED_HOSTS=["http://localhost:3000", "http://localhost:8000"]
EOF
    echo "⚠️  Please update the .env file with your API keys"
fi

# Check if Docker is running for database
if command -v docker &> /dev/null; then
    echo "🐳 Checking Docker services..."
    
    # Start PostgreSQL and Redis if not running
    if ! docker ps | grep -q "postgres"; then
        echo "🗄️ Starting PostgreSQL..."
        docker-compose up -d db
    fi
    
    if ! docker ps | grep -q "redis"; then
        echo "🔴 Starting Redis..."
        docker-compose up -d redis
    fi
    
    # Wait for database to be ready
    echo "⏳ Waiting for database to be ready..."
    sleep 10
else
    echo "⚠️  Docker not found. Please ensure PostgreSQL and Redis are running manually."
fi

# Create database tables
echo "🗃️ Setting up database..."
python3 -c "
from app.main import app
from app.db.session import engine
from app.models import Base
try:
    Base.metadata.create_all(bind=engine)
    print('✅ Database tables created successfully')
except Exception as e:
    print(f'❌ Error creating database tables: {e}')
"

# Start the application
echo "🌟 Starting FastAPI application..."
echo "📖 API Documentation will be available at: http://localhost:8000/docs"
echo "🔍 Health check: http://localhost:8000/health"
echo ""

uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload 

# Quantum Portfolio Optimizer Backend Startup Script

echo "🚀 Starting Quantum Portfolio Optimizer Backend..."

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3.11+ first."
    exit 1
fi

# Check Python version
python_version=$(python3 -c 'import sys; print(".".join(map(str, sys.version_info[:2])))')
required_version="3.11"

if [ "$(printf '%s\n' "$required_version" "$python_version" | sort -V | head -n1)" != "$required_version" ]; then
    echo "❌ Python $python_version is installed. Python $required_version+ is required."
    exit 1
fi

echo "✅ Python $python_version detected"

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "📥 Installing dependencies..."
pip install -r requirements.txt

# Check if .env file exists
if [ ! -f ".env" ]; then
    echo "⚙️ Creating .env file..."
    cat > .env << EOF
# Application
SECRET_KEY=your-super-secret-key-change-in-production
DEBUG=True

# Database
DATABASE_URL=postgresql://postgres:password@localhost:5432/quantum_portfolio

# Redis
REDIS_URL=redis://localhost:6379

# Quantum Computing
IBM_QUANTUM_TOKEN=

# Market Data
ALPHA_VANTAGE_API_KEY=

# CORS
ALLOWED_HOSTS=["http://localhost:3000", "http://localhost:8000"]
EOF
    echo "⚠️  Please update the .env file with your API keys"
fi

# Check if Docker is running for database
if command -v docker &> /dev/null; then
    echo "🐳 Checking Docker services..."
    
    # Start PostgreSQL and Redis if not running
    if ! docker ps | grep -q "postgres"; then
        echo "🗄️ Starting PostgreSQL..."
        docker-compose up -d db
    fi
    
    if ! docker ps | grep -q "redis"; then
        echo "🔴 Starting Redis..."
        docker-compose up -d redis
    fi
    
    # Wait for database to be ready
    echo "⏳ Waiting for database to be ready..."
    sleep 10
else
    echo "⚠️  Docker not found. Please ensure PostgreSQL and Redis are running manually."
fi

# Create database tables
echo "🗃️ Setting up database..."
python3 -c "
from app.main import app
from app.db.session import engine
from app.models import Base
try:
    Base.metadata.create_all(bind=engine)
    print('✅ Database tables created successfully')
except Exception as e:
    print(f'❌ Error creating database tables: {e}')
"

# Start the application
echo "🌟 Starting FastAPI application..."
echo "📖 API Documentation will be available at: http://localhost:8000/docs"
echo "🔍 Health check: http://localhost:8000/health"
echo ""

uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload 