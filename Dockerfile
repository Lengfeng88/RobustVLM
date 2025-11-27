# 使用官方 Python 3.11 镜像（slim 版，精简）
FROM python:3.11-slim

# 设置环境变量（避免 Python 缓存问题 + 非交互安装）
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    POETRY_HOME=/opt/poetry

# 安装系统依赖（仅需 libgomp1 支持 ONNX Runtime）
RUN apt-get update && apt-get install -y --no-install-recommends \
    libgomp1 \
    && rm -rf /var/lib/apt/lists/*

# 创建应用目录
WORKDIR /app

# 先复制依赖文件（利用缓存：只有 requirements.txt 变更才重装依赖）
COPY requirements.txt .

# 安装 Python 依赖（--no-cache-dir 节省空间）
RUN pip install --no-cache-dir --disable-pip-version-check -r requirements.txt

# 创建非 root 用户（安全最佳实践）
RUN useradd --create-home --shell /bin/bash appuser && \
    chown -R appuser:appuser /app
USER appuser

# 复制应用代码（最后一步，避免缓存失效）
COPY --chown=appuser:appuser . .

# 声明端口（Cloud Run 要求 8080）
EXPOSE 8080

# 启动命令（Cloud Run 要求监听 0.0.0.0:8080）
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8080"]