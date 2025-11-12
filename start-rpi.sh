#!/bin/bash

# AI Video Streaming Server - Raspberry Pi 5 Startup Script
# This script starts the Docker container with optimizations for Raspberry Pi

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Print banner
echo -e "${GREEN}"
echo "╔═══════════════════════════════════════════════════╗"
echo "║   AI Video Streaming Server - Raspberry Pi 5     ║"
echo "╚═══════════════════════════════════════════════════╝"
echo -e "${NC}"

# Check if running on ARM architecture
ARCH=$(uname -m)
if [[ "$ARCH" != "aarch64" && "$ARCH" != "arm64" ]]; then
    echo -e "${YELLOW}Warning: Not running on ARM64 architecture (detected: $ARCH)${NC}"
    echo "This script is optimized for Raspberry Pi 5 (ARM64)"
    read -p "Continue anyway? (y/N) " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
fi

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo -e "${RED}Error: Docker is not installed${NC}"
    echo "Please install Docker first:"
    echo "  curl -fsSL https://get.docker.com -o get-docker.sh"
    echo "  sudo sh get-docker.sh"
    exit 1
fi

# Check if Docker Compose is available
if ! docker compose version &> /dev/null; then
    echo -e "${RED}Error: Docker Compose is not installed${NC}"
    echo "Please install Docker Compose plugin:"
    echo "  sudo apt install -y docker-compose-plugin"
    exit 1
fi

# Check if .env file exists
if [ ! -f .env ]; then
    echo -e "${YELLOW}Warning: .env file not found${NC}"
    if [ -f .env.example ]; then
        echo "Creating .env from .env.example..."
        cp .env.example .env
        echo -e "${YELLOW}Please edit .env file with your configuration${NC}"
        exit 1
    else
        echo -e "${RED}Error: No .env or .env.example file found${NC}"
        exit 1
    fi
fi

# Create necessary directories
echo "Creating necessary directories..."
mkdir -p logs data

# Check system resources
echo ""
echo "System Information:"
echo "-------------------"
TOTAL_MEM=$(free -m | awk 'NR==2{print $2}')
FREE_MEM=$(free -m | awk 'NR==2{print $7}')
CPU_CORES=$(nproc)
TEMP=$(vcgencmd measure_temp 2>/dev/null || echo "temp=N/A")

echo "Total Memory: ${TOTAL_MEM}MB"
echo "Available Memory: ${FREE_MEM}MB"
echo "CPU Cores: ${CPU_CORES}"
echo "Temperature: ${TEMP}"
echo ""

# Check if temperature is too high
if [[ $TEMP =~ temp=([0-9.]+) ]]; then
    TEMP_VALUE=${BASH_REMATCH[1]}
    if (( $(echo "$TEMP_VALUE > 75" | bc -l) )); then
        echo -e "${YELLOW}Warning: High temperature detected (${TEMP_VALUE}°C)${NC}"
        echo "Consider adding cooling before starting heavy workloads"
    fi
fi

# Check available memory
if [ $FREE_MEM -lt 1024 ]; then
    echo -e "${YELLOW}Warning: Low available memory (${FREE_MEM}MB)${NC}"
    echo "Consider closing other applications for better performance"
fi

# Parse command line arguments
BUILD_FLAG=""
DETACHED="-d"
LOGS_FLAG=""

while [[ $# -gt 0 ]]; do
    case $1 in
        --build)
            BUILD_FLAG="--build"
            shift
            ;;
        --logs|-l)
            LOGS_FLAG="true"
            shift
            ;;
        --foreground|-f)
            DETACHED=""
            shift
            ;;
        --help|-h)
            echo "Usage: $0 [OPTIONS]"
            echo ""
            echo "Options:"
            echo "  --build          Force rebuild of Docker image"
            echo "  --logs, -l       Show logs after starting"
            echo "  --foreground, -f Run in foreground (not detached)"
            echo "  --help, -h       Show this help message"
            echo ""
            echo "Examples:"
            echo "  $0                # Start service in background"
            echo "  $0 --build        # Rebuild and start"
            echo "  $0 --logs         # Start and show logs"
            echo "  $0 --foreground   # Start in foreground"
            exit 0
            ;;
        *)
            echo -e "${RED}Unknown option: $1${NC}"
            echo "Use --help for usage information"
            exit 1
            ;;
    esac
done

# Stop existing container if running
if docker ps -a --format '{{.Names}}' | grep -q '^ai-video-streaming-server$'; then
    echo "Stopping existing container..."
    docker compose down
fi

# Build if requested or if image doesn't exist
if [ ! -z "$BUILD_FLAG" ] || ! docker images | grep -q 'server-ai'; then
    echo ""
    echo -e "${YELLOW}Building Docker image (this may take 20-40 minutes on Raspberry Pi)...${NC}"
    echo "You can monitor progress in another terminal with:"
    echo "  docker compose build --progress=plain"
    echo ""
    docker compose build $BUILD_FLAG
fi

# Start the service
echo ""
echo "Starting AI Video Streaming Server..."
docker compose up $DETACHED

# Check if started successfully
if [ ! -z "$DETACHED" ]; then
    sleep 5
    if docker ps | grep -q 'ai-video-streaming-server'; then
        echo -e "${GREEN}✓ Service started successfully!${NC}"
        echo ""
        echo "Access the service at:"
        echo "  http://localhost:8000"
        echo "  http://$(hostname -I | awk '{print $1}'):8000"
        echo ""
        echo "API Documentation:"
        echo "  http://localhost:8000/docs"
        echo ""
        echo "Useful commands:"
        echo "  docker compose logs -f          # View logs"
        echo "  docker compose ps               # Check status"
        echo "  docker compose down             # Stop service"
        echo "  docker compose restart          # Restart service"
        echo "  docker stats ai-video-streaming-server  # Monitor resources"
        echo ""
        
        if [ ! -z "$LOGS_FLAG" ]; then
            echo "Showing logs (Ctrl+C to exit)..."
            echo ""
            docker compose logs -f
        fi
    else
        echo -e "${RED}✗ Failed to start service${NC}"
        echo "Check logs with: docker compose logs"
        exit 1
    fi
fi