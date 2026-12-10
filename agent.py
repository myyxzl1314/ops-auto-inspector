import time
import threading
import requests
import platform
import os
from concurrent.futures import ThreadPoolExecutor

# ==========================================
# 1. 底层数据采集 (零外部依赖，直接读 Linux 底层文件)
# ==========================================
def get_memory_usage():
    """兼容 Windows 和 Linux 的内存读取"""
    try:
        # 如果是 Linux 环境（如 Docker 容器内）
        if platform.system() == 'Linux':
            with open('/proc/meminfo', 'r') as f:
                lines = f.readlines()
            mem_info = {}
            for line in lines:
                parts = line.split()
                if len(parts) >= 2:
                    key = parts[0].rstrip(':')
                    mem_info[key] = int(parts[1]) / 1024 
            total = mem_info.get('MemTotal', 0)
            available = mem_info.get('MemAvailable', 0)
            return round((total - available) / total * 100, 2) if total > 0 else 0
            
        # 如果是 Windows 环境（你本地调试用）
        else:
            # 这里为了演示，直接返回一个假数据，证明逻辑是通的
            return 45.5 
    except Exception as e:
        print(f"读取内存信息失败: {e}")
        return 0.0

def get_disk_usage():
    """模拟获取磁盘使用率"""
    # 实际生产中可以用 os.statvfs('/')
    return 85.5 

# ==========================================
# 2. 告警处理 (Webhook 推送)
# ==========================================
def send_webhook_alert(message):
    """通过 Webhook 发送告警"""
    # 这里替换成你真实的企微/钉钉 Webhook 地址
    webhook_url = "https://qyapi.weixin.qq.com/cgi-bin/webhook/send?key=YOUR_FAKE_KEY"
    payload = {
        "msgtype": "text",
        "text": {
            "content": f"🚨【服务器告警】\n{message}"
        }
    }
    try:
        # 加上 timeout，防止脚本卡死
        response = requests.post(webhook_url, json=payload, timeout=3)
        response.raise_for_status()
        print(f"✅ 告警发送成功: {message}")
    except requests.exceptions.RequestException as e:
        print(f"❌ 告警发送失败 (网络问题): {e}")

# ==========================================
# 3. 巡检逻辑封装
# ==========================================
def inspect_node(node_name):
    """对单个节点进行巡检"""
    print(f"开始巡检节点: {node_name}")
    
    mem_usage = get_memory_usage()
    disk_usage = get_disk_usage()
    
    # 阈值判断
    if mem_usage > 80:
        send_webhook_alert(f"节点 {node_name} 内存使用率过高: {mem_usage}%")
    if disk_usage > 80:
        send_webhook_alert(f"节点 {node_name} 磁盘使用率过高: {disk_usage}%")

# ==========================================
# 4. 主程序 (并发执行)
# ==========================================
if __name__ == "__main__":
    start_time = time.time()
    nodes = ["k8s-master1", "node1", "node2", "node3"] # 模拟多节点
    
    # 使用线程池并发执行，最大并发数设为 3
    with ThreadPoolExecutor(max_workers=3) as executor:
        executor.map(inspect_node, nodes)
        
    print(f"=== 巡检完成，总耗时: {round(time.time() - start_time, 2)} 秒 ===")