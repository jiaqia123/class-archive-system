# 基础镜像：官方 Python 3.11 精简版（不是你服务器上那个 python 镜像，构建时会自动拉取）
FROM python:3.11-slim

# 时区设为东八区，避免容器内 datetime.now() 比北京时间少 8 小时
ENV TZ=Asia/Shanghai
RUN apt-get update \
    && apt-get install -y --no-install-recommends tzdata \
    && ln -snf /usr/share/zoneinfo/$TZ /etc/localtime \
    && echo $TZ > /etc/timezone \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# 先只复制依赖清单并安装，利用 Docker 层缓存：日后只改代码不必重装依赖
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt -i https://mirrors.aliyun.com/pypi/simple/

# 再复制项目全部代码（pages/ static/ download/ 都在里面）
COPY . .

# 应用监听端口，与下方 uvicorn 参数一致
EXPOSE 8000

# 必须以 uvicorn 启动；main.py 里没有 uvicorn.run()，所以只能走命令行
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
