FROM condaforge/miniforge3:25.3.1-0

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /workspace

# Copy project source into the image.
COPY . /workspace

# Install this package into the base conda Python environment.
RUN python -m pip install --no-cache-dir --upgrade pip \
    && python -m pip install --no-cache-dir .

# Preinstall and normalize the WhiteboxTools standalone executable layout.
RUN python /workspace/container/preinstall_wbt.py

# Smoke test: instantiate WhiteboxTools and validate executable usage.
RUN python /workspace/container/smoke_test_whitebox.py
