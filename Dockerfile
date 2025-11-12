# Multi-stage build optimized for ARM64 (Raspberry Pi 5)
FROM python:3.10-slim-bookworm as builder

# Set platform explicitly
ARG TARGETPLATFORM
ARG BUILDPLATFORM

# Install system dependencies in smaller batches to avoid memory issues
# Basic build tools
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    gcc \
    g++ \
    cmake \
    pkg-config \
    && rm -rf /var/lib/apt/lists/*

# Math and optimization libraries
RUN apt-get update && apt-get install -y --no-install-recommends \
    libopenblas-dev \
    liblapack-dev \
    gfortran \
    libatlas-base-dev \
    && rm -rf /var/lib/apt/lists/*

# Image processing libraries
RUN apt-get update && apt-get install -y --no-install-recommends \
    libjpeg-dev \
    libpng-dev \
    libtiff-dev \
    && rm -rf /var/lib/apt/lists/*

# Video processing libraries
RUN apt-get update && apt-get install -y --no-install-recommends \
    libavcodec-dev \
    libavformat-dev \
    libswscale-dev \
    libv4l-dev \
    && rm -rf /var/lib/apt/lists/*

# Additional tools
RUN apt-get update && apt-get install -y --no-install-recommends \
    git \
    wget \
    libhdf5-dev \
    libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

# Create virtual environment
RUN python -m venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

# Upgrade pip and install build tools
RUN pip install --no-cache-dir --upgrade pip setuptools wheel

# Copy requirements
COPY requirements.txt .

# Install numpy first (required for many packages)
RUN pip install --no-cache-dir numpy==1.24.3

# Install PyTorch for ARM64 (CPU-only, optimized for Raspberry Pi)
RUN pip install --no-cache-dir \
    torch==2.1.2 \
    torchvision==0.16.2 \
    --index-url https://download.pytorch.org/whl/cpu

# Install opencv-python-headless (lighter weight, no GUI dependencies)
RUN pip install --no-cache-dir opencv-python-headless==4.9.0.80

# Install remaining requirements (excluding already installed packages)
RUN grep -v "^opencv-python==" requirements.txt | \
    grep -v "^opencv-contrib-python==" | \
    grep -v "^torch==" | \
    grep -v "^torchvision==" | \
    grep -v "^numpy==" > requirements_filtered.txt && \
    pip install --no-cache-dir -r requirements_filtered.txt || \
    (echo "Installing packages individually..." && \
     cat requirements_filtered.txt | xargs -n 1 pip install --no-cache-dir || true)

# Install ultralytics separately
RUN pip install --no-cache-dir ultralytics==8.1.9 || \
    pip install --no-cache-dir ultralytics


# Production stage
FROM python:3.10-slim-bookworm

# Install runtime dependencies (minimal for ARM64)
RUN apt-get update && apt-get install -y --no-install-recommends \
    libopenblas0 \
    libgomp1 \
    libglib2.0-0 \
    libsm6 \
    libxext6 \
    libxrender1 \
    && rm -rf /var/lib/apt/lists/*

# Additional runtime libraries
RUN apt-get update && apt-get install -y --no-install-recommends \
    libavcodec59 \
    libavformat59 \
    libswscale6 \
    libjpeg62-turbo \
    libpng16-16 \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copy virtual environment from builder
COPY --from=builder /opt/venv /opt/venv

# Set working directory
WORKDIR /app

# Copy application code
COPY app app/
COPY .env .env

# Create necessary directories
RUN mkdir -p logs data

# Set environment variables optimized for Raspberry Pi
ENV PATH="/opt/venv/bin:$PATH" \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    OMP_NUM_THREADS=4 \
    OPENBLAS_NUM_THREADS=4 \
    MKL_NUM_THREADS=4 \
    VECLIB_MAXIMUM_THREADS=4 \
    NUMEXPR_NUM_THREADS=4

# Expose port
EXPOSE 8000

# Health check (using curl instead of Python requests)
HEALTHCHECK --interval=60s --timeout=10s --start-period=60s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

# Run application with optimized settings for Raspberry Pi
CMD ["python", "-m", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "2"]