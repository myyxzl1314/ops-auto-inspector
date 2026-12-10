# 1. 使用精简版基础镜像
FROM python:3.9-slim

# 2. 设置工作目录
WORKDIR /app

# 3. 先拷贝依赖文件并安装 (利用 Docker 缓存)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 4. 拷贝业务代码
COPY agent.py .

# 5. 启动 Agent
CMD ["python", "agent.py"]
