# Raspberry Pi 5 Compatibility Changes

This document summarizes all changes made to ensure seamless compatibility with Raspberry Pi 5 (ARM64 architecture).

## Changes Overview

### 1. Dockerfile Optimizations

**File:** [`Dockerfile`](Dockerfile)

**Key Changes:**
- ✅ Added explicit ARM64 platform support
- ✅ Multi-stage build optimized for ARM architecture
- ✅ Installed ARM-specific build dependencies (libopenblas, liblapack, etc.)
- ✅ CPU-only PyTorch from official ARM64 wheels
- ✅ Replaced `opencv-python` with `opencv-python-headless` (lighter weight, no GUI)
- ✅ Optimized threading environment variables for Raspberry Pi's 4 cores
- ✅ Changed healthcheck from Python requests to curl (lighter)
- ✅ Set worker count to 2 (optimal for RPi5)
- ✅ Extended healthcheck timings for slower ARM startup

**Threading Optimizations:**
```dockerfile
ENV OMP_NUM_THREADS=4 \
    OPENBLAS_NUM_THREADS=4 \
    MKL_NUM_THREADS=4 \
    VECLIB_MAXIMUM_THREADS=4 \
    NUMEXPR_NUM_THREADS=4
```

### 2. Docker Compose Configuration

**File:** [`docker-compose.yml`](docker-compose.yml)

**Key Changes:**
- ✅ Explicit ARM64 platform declaration
- ✅ Resource limits optimized for Raspberry Pi 5 (8GB model)
  - CPU: 3.5 cores max, 2 cores reserved
  - Memory: 4GB max, 2GB reserved
- ✅ Added data volume mount for models and videos
- ✅ Increased healthcheck intervals (60s vs 30s)
- ✅ Extended startup period (90s vs 40s)
- ✅ Added Watchtower service template for auto-updates
- ✅ ARM64-compatible nginx template
- ✅ Security hardening with no-new-privileges

**Resource Configuration:**
```yaml
deploy:
  resources:
    limits:
      cpus: '3.5'
      memory: 4G
    reservations:
      cpus: '2'
      memory: 2G
```

### 3. ARM-Optimized Requirements

**File:** [`requirements-rpi.txt`](requirements-rpi.txt)

**Key Changes:**
- ✅ Removed opencv-python and opencv-contrib-python
- ✅ Removed torch and torchvision (installed separately in Dockerfile)
- ✅ Removed numpy (installed first in Dockerfile)
- ✅ Added requests as explicit dependency
- ✅ Documented ARM64-specific installation order

**Installation Strategy:**
1. Install numpy first (base requirement)
2. Install PyTorch from CPU-only wheels
3. Install opencv-python-headless
4. Install remaining packages from filtered requirements

### 4. Deployment Documentation

**File:** [`RASPBERRY_PI_DEPLOYMENT.md`](RASPBERRY_PI_DEPLOYMENT.md)

**New comprehensive guide including:**
- ✅ Hardware and software requirements
- ✅ Step-by-step installation instructions
- ✅ System preparation and Docker installation
- ✅ Performance optimization tips
- ✅ Resource monitoring commands
- ✅ Troubleshooting guide for common issues
- ✅ Production deployment recommendations
- ✅ Backup and recovery procedures
- ✅ Performance expectations and limitations

### 5. Startup Script

**File:** [`start-rpi.sh`](start-rpi.sh)

**New features:**
- ✅ ARM64 architecture detection
- ✅ Dependency verification (Docker, Docker Compose)
- ✅ System resource checks (memory, CPU, temperature)
- ✅ Warning for low memory or high temperature
- ✅ Automated build detection
- ✅ Support for command-line options (--build, --logs, --foreground)
- ✅ Colorized output for better readability
- ✅ Helpful usage examples

**Usage:**
```bash
chmod +x start-rpi.sh
./start-rpi.sh              # Start in background
./start-rpi.sh --build      # Force rebuild
./start-rpi.sh --logs       # Start and show logs
./start-rpi.sh --foreground # Start in foreground
```

### 6. README Updates

**File:** [`README.md`](README.md)

**Key Changes:**
- ✅ Added Raspberry Pi 5 section at top of Quick Start
- ✅ Link to dedicated Raspberry Pi deployment guide
- ✅ Quick start commands for Raspberry Pi
- ✅ Added Raspberry Pi requirements section
- ✅ Hardware specifications and recommendations

## Architecture-Specific Optimizations

### 1. Python Package Compatibility

| Package | x86_64 Version | ARM64 Version |
|---------|---------------|---------------|
| opencv-python | Standard | opencv-python-headless |
| torch | CUDA/CPU wheels | CPU-only ARM64 wheels |
| torchvision | CUDA/CPU wheels | CPU-only ARM64 wheels |
| numpy | Any | Compiled with OpenBLAS |

### 2. Performance Tuning

**Threading:**
- Set to 4 threads (matching RPi5's 4 cores)
- Prevents over-subscription
- Optimizes for ARM Cortex-A76 architecture

**Memory Management:**
- Reserved 2GB for container
- Limit set to 4GB (for 8GB models)
- Leaves memory for OS and other processes

**Worker Configuration:**
- 2 Uvicorn workers (1 per 2 cores)
- Balances concurrency with resource constraints
- Prevents memory exhaustion

### 3. Build Optimizations

**Build Dependencies:**
```dockerfile
libopenblas-dev     # Optimized BLAS for ARM
liblapack-dev       # Linear algebra routines
libatlas-base-dev   # Optimized math libraries
libhdf5-dev         # High-performance data format
```

**Runtime Dependencies:**
```dockerfile
libopenblas0        # Runtime BLAS library
libgomp1            # OpenMP support
libavcodec59        # Video codec support
libavformat59       # Video container support
libswscale6         # Video scaling
```

## Testing Recommendations

### Before Deployment

1. **Temperature Test:**
   ```bash
   watch -n 1 vcgencmd measure_temp
   ```

2. **Memory Test:**
   ```bash
   docker stats ai-video-streaming-server
   ```

3. **CPU Test:**
   ```bash
   htop
   ```

4. **Load Test:**
   ```bash
   # Single client
   python test_client.py
   
   # Multiple clients (stress test)
   for i in {1..3}; do python test_client.py & done
   ```

### Performance Benchmarks

Expected performance on Raspberry Pi 5 (8GB):

| Metric | Value |
|--------|-------|
| Build Time | 20-40 minutes |
| Startup Time | 30-60 seconds |
| Video FPS (720p) | 15-25 FPS |
| Memory Usage | 1.5-3 GB |
| CPU Usage (streaming) | 60-80% |
| Max Temperature | 70-80°C |
| Concurrent Streams | 2-3 |

## Known Limitations

1. **No GPU Acceleration:**
   - ARM64 builds use CPU-only PyTorch
   - YOLO inference slower than x86_64 with GPU

2. **Build Time:**
   - First build takes 20-40 minutes
   - Subsequent builds use cache (faster)

3. **Memory Constraints:**
   - 4GB model may struggle with multiple streams
   - 8GB model recommended for production

4. **Thermal Throttling:**
   - Active cooling required for sustained loads
   - Monitor temperature during operation

## Migration from x86_64

If migrating from x86_64 deployment:

1. **Rebuild Required:**
   ```bash
   docker compose build --no-cache
   ```

2. **Update Environment:**
   - No changes needed to .env file
   - Paths remain the same

3. **Test Configuration:**
   - Verify model compatibility
   - Test with sample video
   - Monitor resource usage

4. **Adjust Resources:**
   - May need to reduce FPS
   - May need to limit concurrent connections
   - Consider lower resolution

## Compatibility Matrix

| Component | Status | Notes |
|-----------|--------|-------|
| Python 3.10 | ✅ Full | Native ARM64 support |
| FastAPI | ✅ Full | Pure Python, no issues |
| PyTorch 2.1.2 | ✅ CPU-only | Official ARM64 wheels |
| YOLOv8 | ✅ Full | Works with CPU backend |
| OpenCV | ✅ Headless | Compiled for ARM64 |
| WebSockets | ✅ Full | Pure Python, no issues |
| JWT Auth | ✅ Full | Pure Python, no issues |

## Support and Troubleshooting

For Raspberry Pi-specific issues:

1. **Check System Logs:**
   ```bash
   journalctl -u docker -f
   ```

2. **Monitor Container:**
   ```bash
   docker compose logs -f
   ```

3. **Verify Architecture:**
   ```bash
   docker inspect ai-video-streaming-server | grep Architecture
   ```

4. **Test Components:**
   ```bash
   # Test PyTorch
   docker exec ai-video-streaming-server python -c "import torch; print(torch.__version__)"
   
   # Test OpenCV
   docker exec ai-video-streaming-server python -c "import cv2; print(cv2.__version__)"
   ```

## Future Enhancements

Potential improvements for Raspberry Pi deployment:

- [ ] Add ARM64 hardware acceleration (V4L2)
- [ ] Implement dynamic FPS adjustment based on load
- [ ] Add temperature-based throttling
- [ ] Create ARM-optimized YOLO model
- [ ] Implement edge caching
- [ ] Add Prometheus metrics endpoint
- [ ] Create systemd service file

---

**Last Updated:** 2025-11-12
**Tested Platform:** Raspberry Pi 5 (8GB) with Raspberry Pi OS Bookworm 64-bit
**Docker Version:** 24.0+
**Docker Compose Version:** 2.20+