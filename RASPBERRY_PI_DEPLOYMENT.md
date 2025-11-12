# Raspberry Pi 5 Deployment Guide

This guide provides step-by-step instructions for deploying the AI Video Streaming Server on Raspberry Pi 5.

## Prerequisites

### Hardware Requirements
- **Raspberry Pi 5** (4GB or 8GB RAM recommended)
- **microSD card** (32GB or larger, Class 10 or better)
- **Power supply** (Official Raspberry Pi 5 USB-C power supply recommended)
- **Active cooling** (heat sink or fan recommended for AI workloads)
- **Network connection** (Ethernet recommended for stability)

### Software Requirements
- **Raspberry Pi OS** (64-bit) - Bookworm or later
- **Docker** and **Docker Compose**
- **Git** (for cloning the repository)

## Installation Steps

### 1. Prepare Raspberry Pi 5

Update your system:
```bash
sudo apt update && sudo apt upgrade -y
```

Install required system packages:
```bash
sudo apt install -y git curl
```

### 2. Install Docker

Install Docker using the official script:
```bash
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh
```

Add your user to the docker group:
```bash
sudo usermod -aG docker $USER
```

Log out and back in for the group change to take effect.

Verify Docker installation:
```bash
docker --version
```

### 3. Install Docker Compose

Docker Compose is typically included with Docker, but verify:
```bash
docker compose version
```

If not installed:
```bash
sudo apt install -y docker-compose-plugin
```

### 4. Clone the Repository

```bash
cd ~
git clone <your-repository-url> ai-video-server
cd ai-video-server
```

### 5. Configure Environment

Copy and edit the environment file:
```bash
cp .env.example .env
nano .env
```

Update the following settings for Raspberry Pi:
```env
# Server Configuration
HOST=0.0.0.0
PORT=8000
LOG_LEVEL=INFO

# JWT Configuration (generate a secure secret key)
JWT_SECRET_KEY=your-very-secure-secret-key-here
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# File Paths (adjust as needed)
VIDEO_PATH=/app/data/stream_video.mp4
MODEL_DIR=/app/data/trained_model
YOLO_MODEL=/app/data/best.pt
```

Generate a secure JWT secret key:
```bash
python3 -c "import secrets; print(secrets.token_urlsafe(32))"
```

### 6. Prepare Data Directory

Create and populate the data directory:
```bash
mkdir -p data
# Copy your video files and models to the data directory
# Example:
# cp /path/to/your/video.mp4 data/stream_video.mp4
# cp /path/to/your/model.pt data/best.pt
```

### 7. Build the Docker Image

Build the image (this may take 20-40 minutes on Raspberry Pi):
```bash
docker compose build
```

**Note:** The first build will take considerable time as it compiles packages for ARM64 architecture.

### 8. Start the Service

Start the container:
```bash
docker compose up -d
```

Check the logs:
```bash
docker compose logs -f
```

### 9. Verify Deployment

Check container status:
```bash
docker compose ps
```

Test the health endpoint:
```bash
curl http://localhost:8000/health
```

Access the API documentation:
```
http://<raspberry-pi-ip>:8000/docs
```

## Performance Optimization

### 1. Resource Limits

The docker-compose.yml is pre-configured with resource limits suitable for Raspberry Pi 5 with 8GB RAM:
- CPU: 3.5 cores max (reserving 0.5 core for system)
- Memory: 4GB max, 2GB reserved

For 4GB Raspberry Pi models, adjust in docker-compose.yml:
```yaml
deploy:
  resources:
    limits:
      cpus: '3'
      memory: 2G
    reservations:
      cpus: '1.5'
      memory: 1G
```

### 2. Enable Hardware Acceleration

For better video processing performance, ensure your Raspberry Pi 5's GPU is accessible:
```bash
# Add your user to the video group
sudo usermod -aG video $USER
```

### 3. Monitor Performance

Monitor container resources:
```bash
docker stats ai-video-streaming-server
```

Monitor system resources:
```bash
htop
```

Check temperature:
```bash
vcgencmd measure_temp
```

**Warning:** Keep temperature below 80°C. Use active cooling if needed.

## Troubleshooting

### Build Issues

If the build fails due to memory constraints:
```bash
# Increase swap space temporarily
sudo dphys-swapfile swapoff
sudo nano /etc/dphys-swapfile
# Set CONF_SWAPSIZE=2048
sudo dphys-swapfile setup
sudo dphys-swapfile swapon
```

### Performance Issues

1. **Reduce worker count** in Dockerfile (line 114):
   ```dockerfile
   CMD ["python", "-m", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "1"]
   ```

2. **Limit concurrent streams** in your application configuration

3. **Use lower resolution videos** for testing

### Out of Memory Errors

1. Check and increase swap space
2. Reduce resource limits in docker-compose.yml
3. Close unnecessary applications
4. Restart the Raspberry Pi

### Network Issues

If you can't access the service from other devices:
```bash
# Check firewall
sudo ufw status

# Allow port 8000 if needed
sudo ufw allow 8000/tcp
```

## Production Deployment

### 1. Enable Auto-Start on Boot

```bash
# Install Docker as a system service (should already be done)
sudo systemctl enable docker

# The restart policy in docker-compose.yml ensures the container starts automatically
```

### 2. Set Up Nginx Reverse Proxy (Optional)

Uncomment the nginx section in docker-compose.yml and create nginx.conf:

```bash
mkdir -p nginx
nano nginx/nginx.conf
```

### 3. Enable HTTPS (Recommended)

Install Certbot for Let's Encrypt certificates:
```bash
sudo apt install -y certbot
sudo certbot certonly --standalone -d your-domain.com
```

### 4. Regular Maintenance

Create a maintenance script:
```bash
cat > ~/ai-video-maintenance.sh << 'EOF'
#!/bin/bash
cd ~/ai-video-server

# Update and restart
docker compose pull
docker compose up -d

# Clean up old images
docker image prune -f

# Check logs
docker compose logs --tail=50
EOF

chmod +x ~/ai-video-maintenance.sh
```

### 5. Monitoring

Consider setting up monitoring tools:
- **Portainer** (Docker management UI)
- **Prometheus + Grafana** (metrics and dashboards)
- **Netdata** (real-time performance monitoring)

## Backup and Recovery

### Backup Configuration

```bash
# Backup environment and data
tar -czf ai-video-backup-$(date +%Y%m%d).tar.gz .env data/ logs/
```

### Restore from Backup

```bash
# Extract backup
tar -xzf ai-video-backup-YYYYMMDD.tar.gz

# Restart services
docker compose down
docker compose up -d
```

## Updating

To update to the latest version:

```bash
cd ~/ai-video-server
git pull
docker compose build
docker compose down
docker compose up -d
```

## Uninstalling

To completely remove the application:

```bash
cd ~/ai-video-server
docker compose down -v
cd ..
sudo rm -rf ai-video-server
```

## Support and Resources

- **Documentation:** See README.md and DEPLOYMENT_GUIDE.md
- **Raspberry Pi Forums:** [raspberrypi.org/forums](https://forums.raspberrypi.com/)
- **Docker Documentation:** [docs.docker.com](https://docs.docker.com/)

## Performance Expectations

On Raspberry Pi 5 (8GB):
- **Build time:** 20-40 minutes
- **Startup time:** 30-60 seconds
- **Video processing:** 15-25 FPS at 720p (depends on model complexity)
- **Concurrent streams:** 2-3 streams recommended
- **Memory usage:** 1.5-3GB (depending on workload)

## Known Limitations

1. **ARM64 PyTorch:** CPU-only version, no GPU acceleration
2. **YOLO Model Performance:** May be slower than x86_64 systems
3. **Concurrent Processing:** Limited by CPU cores and memory
4. **Build Time:** Significantly longer than on x86_64 platforms

---

**Last Updated:** 2025-11-12
**Tested on:** Raspberry Pi 5 (8GB) with Raspberry Pi OS Bookworm 64-bit