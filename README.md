# SysOps-Agent (轻量级服务器状态巡检与告警 Agent)

## 📖 项目简介 (做什么)
在复杂的私有化现场及多节点集群中，传统依赖人工登录逐台敲命令进行巡检的方式效率极低且容易遗漏。本项目旨在开发一个**零外部依赖、开箱即用的自动化巡检 Agent**，能自动感知服务器底层资源状态，并在触发阈值时自动推送告警，彻底替代人工巡检。

## 🛠️ 技术实现 (怎么做的)
- **底层数据采集**：摒弃调用外部 Linux 命令（如 `free`），直接使用 Python 读取 Linux 内核虚拟文件（如 `/proc/meminfo`），实现真正的**零外部依赖**，能运行在极简的 `alpine` 或 `slim` 镜像中。
- **并发与健壮性**：使用 `concurrent.futures` 线程池实现多节点并发巡检；使用 `try...except` 和 `timeout` 包裹所有外部操作，确保单节点失联或跨平台环境差异不会导致整个程序崩溃。
- **API 与 Webhook 告警**：利用 `requests` 库对接企业微信/钉钉的 Webhook API，将异常指标格式化为 JSON 实时推送。
- **容器化交付**：编写优化的 Dockerfile，使用 `python:3.9-slim` 作为基础镜像，结合数据卷挂载实现配置分离（测试/生产环境隔离）。

## 🚀 效果如何 (业务价值)
1. **效率提升**：单次巡检耗时从人工排查的 30 分钟缩短至 **2 秒内**。
2. **故障闭环**：实现了 7x24 小时无人值守监控，资源超载（如 CPU/内存/磁盘 > 80%）可在 1 分钟内通过 Webhook 触达。
3. **标准化交付**：通过 Docker 封装镜像，彻底解决了不同客户现场 Python 版本不一致、缺依赖包的痛点。

## 💻 如何运行
```bash
# 1. 运行本地测试
pip install -r requirements.txt
python agent.py

# 2. 构建并运行 Docker 容器
docker build -t sysops-agent:v1 .
docker run --rm sysops-agent:v1