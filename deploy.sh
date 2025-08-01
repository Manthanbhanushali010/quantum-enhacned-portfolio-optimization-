#!/bin/bash

# Quantum Portfolio Optimization Platform Deployment Script
# This script deploys the complete full-stack application

set -e

echo "🚀 Starting Quantum Portfolio Optimization Platform Deployment..."

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check if Docker is installed
check_docker() {
    print_status "Checking Docker installation..."
    if ! command -v docker &> /dev/null; then
        print_error "Docker is not installed. Please install Docker first."
        exit 1
    fi
    
    if ! command -v docker-compose &> /dev/null; then
        print_error "Docker Compose is not installed. Please install Docker Compose first."
        exit 1
    fi
    
    print_success "Docker and Docker Compose are installed"
}

# Check if ports are available
check_ports() {
    print_status "Checking port availability..."
    
    local ports=("80" "443" "3000" "8000" "5432" "6379" "9090" "3001" "9200" "5601")
    
    for port in "${ports[@]}"; do
        if lsof -Pi :$port -sTCP:LISTEN -t >/dev/null ; then
            print_warning "Port $port is already in use. Please free up the port or modify the configuration."
        fi
    done
    
    print_success "Port availability check completed"
}

# Create SSL certificates for development
create_ssl_certs() {
    print_status "Creating SSL certificates for development..."
    
    mkdir -p nginx/ssl
    
    if [ ! -f nginx/ssl/cert.pem ] || [ ! -f nginx/ssl/key.pem ]; then
        openssl req -x509 -nodes -days 365 -newkey rsa:2048 \
            -keyout nginx/ssl/key.pem \
            -out nginx/ssl/cert.pem \
            -subj "/C=US/ST=State/L=City/O=Organization/CN=localhost"
        
        print_success "SSL certificates created"
    else
        print_status "SSL certificates already exist"
    fi
}

# Build and start the application
deploy_application() {
    print_status "Building and starting the application..."
    
    # Stop any existing containers
    docker-compose down --remove-orphans
    
    # Build images
    print_status "Building Docker images..."
    docker-compose build --no-cache
    
    # Start services
    print_status "Starting services..."
    docker-compose up -d
    
    print_success "Application deployment completed"
}

# Wait for services to be ready
wait_for_services() {
    print_status "Waiting for services to be ready..."
    
    # Wait for database
    print_status "Waiting for PostgreSQL..."
    until docker-compose exec -T postgres pg_isready -U quantum_user -d quantum_portfolio; do
        sleep 2
    done
    
    # Wait for Redis
    print_status "Waiting for Redis..."
    until docker-compose exec -T redis redis-cli ping; do
        sleep 2
    done
    
    # Wait for backend
    print_status "Waiting for Backend API..."
    until curl -f http://localhost:8000/health; do
        sleep 5
    done
    
    # Wait for frontend
    print_status "Waiting for Frontend..."
    until curl -f http://localhost:3000; do
        sleep 5
    done
    
    print_success "All services are ready"
}

# Run database migrations
run_migrations() {
    print_status "Running database migrations..."
    
    docker-compose exec -T backend python -m alembic upgrade head
    
    print_success "Database migrations completed"
}

# Display application information
show_info() {
    echo ""
    echo "🎉 Quantum Portfolio Optimization Platform is now running!"
    echo ""
    echo "📱 Application URLs:"
    echo "   Frontend:     http://localhost:3000"
    echo "   Backend API:  http://localhost:8000"
    echo "   API Docs:     http://localhost:8000/docs"
    echo ""
    echo "🔧 Monitoring & Management:"
    echo "   Grafana:      http://localhost:3001 (admin/admin)"
    echo "   Prometheus:   http://localhost:9090"
    echo "   Kibana:       http://localhost:5601"
    echo "   Elasticsearch: http://localhost:9200"
    echo ""
    echo "🗄️  Database:"
    echo "   PostgreSQL:   localhost:5432"
    echo "   Redis:        localhost:6379"
    echo ""
    echo "📊 Quick Start:"
    echo "   1. Open http://localhost:3000 in your browser"
    echo "   2. Use the demo credentials to log in"
    echo "   3. Explore the quantum portfolio optimization features"
    echo ""
    echo "🛠️  Management Commands:"
    echo "   View logs:    docker-compose logs -f"
    echo "   Stop app:     docker-compose down"
    echo "   Restart app:  docker-compose restart"
    echo "   Update app:   ./deploy.sh"
    echo ""
}

# Main deployment function
main() {
    echo "🚀 Quantum Portfolio Optimization Platform Deployment"
    echo "=================================================="
    echo ""
    
    # Check prerequisites
    check_docker
    check_ports
    
    # Create SSL certificates
    create_ssl_certs
    
    # Deploy application
    deploy_application
    
    # Wait for services
    wait_for_services
    
    # Run migrations
    run_migrations
    
    # Show information
    show_info
    
    print_success "Deployment completed successfully!"
}

# Run main function
main "$@" 