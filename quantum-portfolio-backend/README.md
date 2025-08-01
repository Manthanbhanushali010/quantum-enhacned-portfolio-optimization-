# Quantum Portfolio Optimizer - FastAPI Backend

A high-performance FastAPI backend service for quantum-enhanced portfolio optimization with real-time market data integration, quantum computing capabilities, and comprehensive risk analysis.

## 🚀 Features

### Core Functionality
- **Quantum Portfolio Optimization** using Qiskit and IBM Quantum Network
- **Real-time Market Data** integration from multiple sources (Yahoo Finance, Alpha Vantage)
- **Advanced Risk Analysis** with VaR, CVaR, stress testing, and correlation analysis
- **WebSocket Support** for real-time updates and live data streaming
- **JWT Authentication** with secure user management
- **PostgreSQL Database** for persistent data storage
- **Redis Caching** for performance optimization

### Quantum Computing Integration
- **IBM Quantum Network** connection for real quantum hardware
- **Quantum Annealing** algorithms for portfolio optimization
- **Quantum Circuit Visualization** and execution tracking
- **Multiple Backend Support** (simulator and real quantum devices)

### Market Data & Analytics
- **Live Stock Data** with historical price information
- **ESG Scoring** for sustainable investing
- **Correlation Analysis** between assets
- **Technical Indicators** and risk metrics
- **Market Overview** with major indices

### Risk Management
- **Portfolio Risk Metrics** (Sharpe ratio, beta, volatility, drawdown)
- **Value at Risk (VaR)** calculations
- **Stress Testing** with multiple scenarios
- **Real-time Risk Monitoring**

## 🏗️ Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   FastAPI App   │    │  Quantum Engine │    │  Market Data    │
│                 │    │  (Qiskit)       │    │  Integration    │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         ▼                       ▼                       ▼
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│  PostgreSQL DB  │    │   Redis Cache   │    │  WebSocket Hub  │
│                 │    │                 │    │                 │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

## 📋 Prerequisites

- Python 3.11+
- PostgreSQL 15+
- Redis 7+
- Docker & Docker Compose (optional)

## 🛠️ Installation

### 1. Clone the Repository
```bash
git clone <repository-url>
cd quantum-portfolio-backend
```

### 2. Create Virtual Environment
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Environment Configuration
Create a `.env` file in the root directory:
```env
# Application
SECRET_KEY=your-super-secret-key-change-in-production
DEBUG=True

# Database
DATABASE_URL=postgresql://postgres:password@localhost:5432/quantum_portfolio

# Redis
REDIS_URL=redis://localhost:6379

# Quantum Computing
IBM_QUANTUM_TOKEN=your-ibm-quantum-token

# Market Data
ALPHA_VANTAGE_API_KEY=your-alpha-vantage-key

# CORS
ALLOWED_HOSTS=["http://localhost:3000", "http://localhost:8000"]
```

### 5. Database Setup
```bash
# Start PostgreSQL and Redis (using Docker)
docker-compose up -d db redis

# Create database tables
python -c "from app.main import app; from app.db.session import engine; from app.models import Base; Base.metadata.create_all(bind=engine)"
```

## 🚀 Quick Start

### Using Docker Compose (Recommended)
```bash
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f app
```

### Manual Start
```bash
# Start the application
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

### Access the API
- **API Documentation**: http://localhost:8000/docs
- **ReDoc Documentation**: http://localhost:8000/redoc
- **Health Check**: http://localhost:8000/health

## 📚 API Endpoints

### Authentication
- `POST /api/v1/auth/login` - User login
- `POST /api/v1/auth/register` - User registration
- `GET /api/v1/auth/me` - Get current user info
- `POST /api/v1/auth/refresh` - Refresh access token

### Portfolio Management
- `POST /api/v1/portfolio/` - Create portfolio
- `GET /api/v1/portfolio/{id}` - Get portfolio details
- `GET /api/v1/portfolio/` - List user portfolios
- `PUT /api/v1/portfolio/{id}` - Update portfolio
- `DELETE /api/v1/portfolio/{id}` - Delete portfolio

### Optimization
- `POST /api/v1/optimize/portfolio` - Run quantum optimization
- `GET /api/v1/optimize/status/{id}` - Get optimization status
- `GET /api/v1/optimize/history` - Get optimization history
- `DELETE /api/v1/optimize/{id}` - Cancel optimization

### Quantum Computing
- `GET /api/v1/quantum/status` - Get quantum system status
- `GET /api/v1/quantum/circuit/{num_assets}` - Get quantum circuit
- `GET /api/v1/quantum/backends` - List available backends
- `POST /api/v1/quantum/test-circuit` - Test quantum circuit

### Market Data
- `GET /api/v1/market/data/{symbol}` - Get stock data
- `GET /api/v1/market/data` - Get multiple stocks data
- `GET /api/v1/market/overview` - Get market overview
- `GET /api/v1/market/correlation` - Get correlation matrix
- `GET /api/v1/market/esg-scores` - Get ESG scores
- `GET /api/v1/market/popular-stocks` - Get popular stocks

### Risk Analysis
- `POST /api/v1/risk/calculate` - Calculate portfolio risk
- `POST /api/v1/risk/stress-test` - Perform stress testing

### WebSocket Endpoints
- `WS /ws/optimization/{user_id}` - Real-time optimization updates
- `WS /ws/market/{user_id}` - Real-time market data updates

## 🔧 Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `SECRET_KEY` | JWT secret key | Required |
| `DATABASE_URL` | PostgreSQL connection string | Required |
| `REDIS_URL` | Redis connection string | Required |
| `IBM_QUANTUM_TOKEN` | IBM Quantum API token | Optional |
| `ALPHA_VANTAGE_API_KEY` | Alpha Vantage API key | Optional |
| `DEBUG` | Debug mode | False |
| `LOG_LEVEL` | Logging level | INFO |

### Quantum Computing Configuration
```python
# In app/core/config.py
IBM_QUANTUM_HUB = "ibm-q"
IBM_QUANTUM_GROUP = "open"
IBM_QUANTUM_PROJECT = "main"
QUANTUM_SHOTS = 1000
```

## 🧪 Testing

### Run Tests
```bash
# Install test dependencies
pip install pytest pytest-asyncio httpx

# Run tests
pytest

# Run with coverage
pytest --cov=app --cov-report=html
```

### Test API Endpoints
```bash
# Test health endpoint
curl http://localhost:8000/health

# Test quantum status
curl http://localhost:8000/api/v1/quantum/status
```

## 📊 Monitoring & Logging

### Structured Logging
The application uses `structlog` for structured logging with JSON format:

```python
import structlog
logger = structlog.get_logger()
logger.info("User action", user_id=123, action="portfolio_created")
```

### Health Checks
- **Application Health**: `GET /health`
- **Database Health**: Checked in health endpoint
- **Redis Health**: Checked in health endpoint

### Metrics (Future Enhancement)
- Prometheus metrics endpoint
- Custom business metrics
- Performance monitoring

## 🔒 Security

### Authentication
- JWT tokens with configurable expiration
- Password hashing with bcrypt
- Secure token refresh mechanism

### Authorization
- Role-based access control
- User-specific data isolation
- API rate limiting (future enhancement)

### Data Protection
- Input validation with Pydantic
- SQL injection prevention with SQLAlchemy
- CORS configuration
- Environment variable security

## 🚀 Deployment

### Docker Deployment
```bash
# Build image
docker build -t quantum-portfolio-backend .

# Run container
docker run -p 8000:8000 quantum-portfolio-backend
```

### Production Considerations
1. **Environment Variables**: Set all required environment variables
2. **Database**: Use production PostgreSQL instance
3. **Redis**: Use production Redis instance
4. **SSL/TLS**: Configure HTTPS with reverse proxy
5. **Monitoring**: Set up application monitoring
6. **Backup**: Configure database backups
7. **Scaling**: Use load balancer for multiple instances

### Kubernetes Deployment
```yaml
# Example deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: quantum-portfolio-backend
spec:
  replicas: 3
  selector:
    matchLabels:
      app: quantum-portfolio-backend
  template:
    metadata:
      labels:
        app: quantum-portfolio-backend
    spec:
      containers:
      - name: quantum-portfolio-backend
        image: quantum-portfolio-backend:latest
        ports:
        - containerPort: 8000
        env:
        - name: DATABASE_URL
          valueFrom:
            secretKeyRef:
              name: db-secret
              key: url
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

For support and questions:
- Create an issue in the repository
- Check the API documentation at `/docs`
- Review the logs for debugging information

## 🔮 Future Enhancements

- **Machine Learning Integration**: ML-based portfolio optimization
- **Real-time Alerts**: Portfolio performance alerts
- **Advanced Analytics**: More sophisticated risk models
- **Mobile API**: Mobile-optimized endpoints
- **GraphQL Support**: GraphQL API alongside REST
- **Microservices**: Split into microservices architecture
- **Event Sourcing**: Event-driven architecture
- **Advanced Caching**: Multi-level caching strategy 

A high-performance FastAPI backend service for quantum-enhanced portfolio optimization with real-time market data integration, quantum computing capabilities, and comprehensive risk analysis.

## 🚀 Features

### Core Functionality
- **Quantum Portfolio Optimization** using Qiskit and IBM Quantum Network
- **Real-time Market Data** integration from multiple sources (Yahoo Finance, Alpha Vantage)
- **Advanced Risk Analysis** with VaR, CVaR, stress testing, and correlation analysis
- **WebSocket Support** for real-time updates and live data streaming
- **JWT Authentication** with secure user management
- **PostgreSQL Database** for persistent data storage
- **Redis Caching** for performance optimization

### Quantum Computing Integration
- **IBM Quantum Network** connection for real quantum hardware
- **Quantum Annealing** algorithms for portfolio optimization
- **Quantum Circuit Visualization** and execution tracking
- **Multiple Backend Support** (simulator and real quantum devices)

### Market Data & Analytics
- **Live Stock Data** with historical price information
- **ESG Scoring** for sustainable investing
- **Correlation Analysis** between assets
- **Technical Indicators** and risk metrics
- **Market Overview** with major indices

### Risk Management
- **Portfolio Risk Metrics** (Sharpe ratio, beta, volatility, drawdown)
- **Value at Risk (VaR)** calculations
- **Stress Testing** with multiple scenarios
- **Real-time Risk Monitoring**

## 🏗️ Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   FastAPI App   │    │  Quantum Engine │    │  Market Data    │
│                 │    │  (Qiskit)       │    │  Integration    │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         ▼                       ▼                       ▼
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│  PostgreSQL DB  │    │   Redis Cache   │    │  WebSocket Hub  │
│                 │    │                 │    │                 │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

## 📋 Prerequisites

- Python 3.11+
- PostgreSQL 15+
- Redis 7+
- Docker & Docker Compose (optional)

## 🛠️ Installation

### 1. Clone the Repository
```bash
git clone <repository-url>
cd quantum-portfolio-backend
```

### 2. Create Virtual Environment
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Environment Configuration
Create a `.env` file in the root directory:
```env
# Application
SECRET_KEY=your-super-secret-key-change-in-production
DEBUG=True

# Database
DATABASE_URL=postgresql://postgres:password@localhost:5432/quantum_portfolio

# Redis
REDIS_URL=redis://localhost:6379

# Quantum Computing
IBM_QUANTUM_TOKEN=your-ibm-quantum-token

# Market Data
ALPHA_VANTAGE_API_KEY=your-alpha-vantage-key

# CORS
ALLOWED_HOSTS=["http://localhost:3000", "http://localhost:8000"]
```

### 5. Database Setup
```bash
# Start PostgreSQL and Redis (using Docker)
docker-compose up -d db redis

# Create database tables
python -c "from app.main import app; from app.db.session import engine; from app.models import Base; Base.metadata.create_all(bind=engine)"
```

## 🚀 Quick Start

### Using Docker Compose (Recommended)
```bash
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f app
```

### Manual Start
```bash
# Start the application
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

### Access the API
- **API Documentation**: http://localhost:8000/docs
- **ReDoc Documentation**: http://localhost:8000/redoc
- **Health Check**: http://localhost:8000/health

## 📚 API Endpoints

### Authentication
- `POST /api/v1/auth/login` - User login
- `POST /api/v1/auth/register` - User registration
- `GET /api/v1/auth/me` - Get current user info
- `POST /api/v1/auth/refresh` - Refresh access token

### Portfolio Management
- `POST /api/v1/portfolio/` - Create portfolio
- `GET /api/v1/portfolio/{id}` - Get portfolio details
- `GET /api/v1/portfolio/` - List user portfolios
- `PUT /api/v1/portfolio/{id}` - Update portfolio
- `DELETE /api/v1/portfolio/{id}` - Delete portfolio

### Optimization
- `POST /api/v1/optimize/portfolio` - Run quantum optimization
- `GET /api/v1/optimize/status/{id}` - Get optimization status
- `GET /api/v1/optimize/history` - Get optimization history
- `DELETE /api/v1/optimize/{id}` - Cancel optimization

### Quantum Computing
- `GET /api/v1/quantum/status` - Get quantum system status
- `GET /api/v1/quantum/circuit/{num_assets}` - Get quantum circuit
- `GET /api/v1/quantum/backends` - List available backends
- `POST /api/v1/quantum/test-circuit` - Test quantum circuit

### Market Data
- `GET /api/v1/market/data/{symbol}` - Get stock data
- `GET /api/v1/market/data` - Get multiple stocks data
- `GET /api/v1/market/overview` - Get market overview
- `GET /api/v1/market/correlation` - Get correlation matrix
- `GET /api/v1/market/esg-scores` - Get ESG scores
- `GET /api/v1/market/popular-stocks` - Get popular stocks

### Risk Analysis
- `POST /api/v1/risk/calculate` - Calculate portfolio risk
- `POST /api/v1/risk/stress-test` - Perform stress testing

### WebSocket Endpoints
- `WS /ws/optimization/{user_id}` - Real-time optimization updates
- `WS /ws/market/{user_id}` - Real-time market data updates

## 🔧 Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `SECRET_KEY` | JWT secret key | Required |
| `DATABASE_URL` | PostgreSQL connection string | Required |
| `REDIS_URL` | Redis connection string | Required |
| `IBM_QUANTUM_TOKEN` | IBM Quantum API token | Optional |
| `ALPHA_VANTAGE_API_KEY` | Alpha Vantage API key | Optional |
| `DEBUG` | Debug mode | False |
| `LOG_LEVEL` | Logging level | INFO |

### Quantum Computing Configuration
```python
# In app/core/config.py
IBM_QUANTUM_HUB = "ibm-q"
IBM_QUANTUM_GROUP = "open"
IBM_QUANTUM_PROJECT = "main"
QUANTUM_SHOTS = 1000
```

## 🧪 Testing

### Run Tests
```bash
# Install test dependencies
pip install pytest pytest-asyncio httpx

# Run tests
pytest

# Run with coverage
pytest --cov=app --cov-report=html
```

### Test API Endpoints
```bash
# Test health endpoint
curl http://localhost:8000/health

# Test quantum status
curl http://localhost:8000/api/v1/quantum/status
```

## 📊 Monitoring & Logging

### Structured Logging
The application uses `structlog` for structured logging with JSON format:

```python
import structlog
logger = structlog.get_logger()
logger.info("User action", user_id=123, action="portfolio_created")
```

### Health Checks
- **Application Health**: `GET /health`
- **Database Health**: Checked in health endpoint
- **Redis Health**: Checked in health endpoint

### Metrics (Future Enhancement)
- Prometheus metrics endpoint
- Custom business metrics
- Performance monitoring

## 🔒 Security

### Authentication
- JWT tokens with configurable expiration
- Password hashing with bcrypt
- Secure token refresh mechanism

### Authorization
- Role-based access control
- User-specific data isolation
- API rate limiting (future enhancement)

### Data Protection
- Input validation with Pydantic
- SQL injection prevention with SQLAlchemy
- CORS configuration
- Environment variable security

## 🚀 Deployment

### Docker Deployment
```bash
# Build image
docker build -t quantum-portfolio-backend .

# Run container
docker run -p 8000:8000 quantum-portfolio-backend
```

### Production Considerations
1. **Environment Variables**: Set all required environment variables
2. **Database**: Use production PostgreSQL instance
3. **Redis**: Use production Redis instance
4. **SSL/TLS**: Configure HTTPS with reverse proxy
5. **Monitoring**: Set up application monitoring
6. **Backup**: Configure database backups
7. **Scaling**: Use load balancer for multiple instances

### Kubernetes Deployment
```yaml
# Example deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: quantum-portfolio-backend
spec:
  replicas: 3
  selector:
    matchLabels:
      app: quantum-portfolio-backend
  template:
    metadata:
      labels:
        app: quantum-portfolio-backend
    spec:
      containers:
      - name: quantum-portfolio-backend
        image: quantum-portfolio-backend:latest
        ports:
        - containerPort: 8000
        env:
        - name: DATABASE_URL
          valueFrom:
            secretKeyRef:
              name: db-secret
              key: url
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

For support and questions:
- Create an issue in the repository
- Check the API documentation at `/docs`
- Review the logs for debugging information

## 🔮 Future Enhancements

- **Machine Learning Integration**: ML-based portfolio optimization
- **Real-time Alerts**: Portfolio performance alerts
- **Advanced Analytics**: More sophisticated risk models
- **Mobile API**: Mobile-optimized endpoints
- **GraphQL Support**: GraphQL API alongside REST
- **Microservices**: Split into microservices architecture
- **Event Sourcing**: Event-driven architecture
- **Advanced Caching**: Multi-level caching strategy 