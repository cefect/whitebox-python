FROM condaforge/miniforge3:25.3.1-0

ARG CONDA_NAME=wbt

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

ARG wbt_tag=v2.4.0_container

WORKDIR /workspace

# Copy project source into the image.
COPY . /workspace

# Create a dedicated conda environment for whitebox runtime and tooling.
RUN conda create -y -n "${CONDA_NAME}" python=3.12 pip \
    && conda clean -afy

# Install this package into the dedicated conda environment.
RUN conda run -n "${CONDA_NAME}" python -m pip install --no-cache-dir --upgrade pip \
    && conda run -n "${CONDA_NAME}" python -m pip install --no-cache-dir .

# Preinstall and normalize the WhiteboxTools standalone executable layout.
RUN conda run -n "${CONDA_NAME}" python /workspace/container/preinstall_wbt.py --wbt-tag "${wbt_tag}"

# Smoke test: instantiate WhiteboxTools and validate executable usage.
RUN conda run -n "${CONDA_NAME}" python /workspace/container/smoke_test_whitebox.py
