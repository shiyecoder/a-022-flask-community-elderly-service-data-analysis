# 更换网络后 IP 地址修改指南

当虚拟机所在网络环境发生变化（如切换 WiFi、更换网段等），虚拟机 IP 会改变，需要同步修改以下配置，否则系统无法正常连接数据库和 Kafka。

> 假设虚拟机旧 IP 为 `192.168.1.195`，新 IP 为 `192.168.x.x`（以实际为准）

---

## 一、查看虚拟机新 IP

登录虚拟机，执行：

```bash
ip addr show
# 或
ifconfig
```

记下 `ens33`（或 `eth0`）网卡的 inet 地址，即为新 IP。

---

## 二、虚拟机上需要修改的配置

### 1. Kafka 配置文件

文件路径：`/opt/kafka/config/server.properties`

找到 `advertised.listeners` 这一行，将 IP 改为新地址：

```properties
# 修改前
advertised.listeners=PLAINTEXT://192.168.1.195:9092

# 修改后
advertised.listeners=PLAINTEXT://新IP:9092
```

修改后必须重启 Kafka：

```bash
# 停止 Kafka
/opt/kafka/bin/kafka-server-stop.sh

# 等待几秒后启动
/opt/kafka/bin/kafka-server-start.sh -daemon /opt/kafka/config/server.properties
```

### 2. MySQL 远程访问（一般不用改）

MySQL 如果之前已经授权了 `%`（所有 IP 可访问），则不需要修改。如果之前是按具体 IP 授权的，需要更新授权：

```sql
GRANT ALL PRIVILEGES ON elder_care.* TO 'root'@'%' IDENTIFIED BY '123456';
FLUSH PRIVILEGES;
```

---

## 三、代码中需要修改的文件（共 4 个）

以下文件中硬编码了虚拟机 IP，需要将 `192.168.1.195` 替换为新 IP。

### 1. backend/config.py

```
第 6 行  DB_HOST        → MySQL 地址
第 16 行 KAFKA_SERVERS  → Kafka 地址
```

```python
# 修改这两处的 IP
DB_HOST = os.environ.get('DB_HOST', '新IP')
KAFKA_SERVERS = os.environ.get('KAFKA_SERVERS', '新IP:9092')
```

### 2. data_generator/config.py

```
第 8 行  host               → MySQL 地址
第 18 行 bootstrap_servers   → Kafka 地址
```

```python
DB_CONFIG = {
    'host': '新IP',
    ...
}

KAFKA_CONFIG = {
    'bootstrap_servers': '新IP:9092',
    ...
}
```

### 3. data_generator/generate_all.py

```
第 14 行 host → MySQL 地址
```

```python
DB_CONFIG = {
    'host': '新IP',
    ...
}
```

### 4. data_generator/realtime_producer.py

```
第 23 行 KAFKA_SERVERS → Kafka 地址
```

```python
KAFKA_SERVERS = os.environ.get('KAFKA_SERVERS', '新IP:9092')
```

---

## 四、通过环境变量配置的文件（可选）

以下文件使用环境变量读取地址，默认值为 `localhost` / `127.0.0.1`。如果这些脚本在**虚拟机内部**运行，则不需要修改；如果从 **Windows 本机**运行，需要设置环境变量。

| 文件 | 默认值 | 说明 |
|------|--------|------|
| `realtime_analysis/kafka_config.py` | localhost:9092 / 127.0.0.1 | Spark Streaming 消费者配置 |
| `offline_analysis/utils/spark_utils.py` | 127.0.0.1 | 离线分析 JDBC 配置 |

Windows PowerShell 设置环境变量：

```powershell
$env:DB_HOST = "新IP"
$env:KAFKA_SERVERS = "新IP:9092"
```

Linux 设置环境变量：

```bash
export DB_HOST=新IP
export KAFKA_SERVERS=新IP:9092
```

---

## 五、不影响运行的文件（文档类）

以下文件中也包含旧 IP，但只是文档说明，不影响系统运行，可按需更新：

- `docs/部署指南.md`
- `docs/虚拟机环境配置指南(避坑版).md`
- `论文资料/2-系统设计与技术架构.md`
- `论文资料/3-数据库设计.md`
- `论文资料/6-系统测试.md`

---

## 六、修改完成后的验证步骤

1. **测试 MySQL 连通性**（在 Windows 上执行）：

```bash
ping 新IP
mysql -h 新IP -u root -p123456 -e "SELECT 1"
```

2. **测试 Kafka 连通性**（在虚拟机上执行）：

```bash
/opt/kafka/bin/kafka-topics.sh --list --bootstrap-server localhost:9092
```

3. **启动后端验证**：

```bash
cd backend
python app.py
# 看到 Running on http://0.0.0.0:5000 即为正常
```

4. **启动前端验证**：

```bash
cd frontend
npm run dev
# 打开浏览器访问，确认数据正常加载
```

---

## 快速检查清单

| 序号 | 操作 | 位置 |
|------|------|------|
| 1 | 查看虚拟机新 IP | 虚拟机终端 `ip addr` |
| 2 | 修改 Kafka advertised.listeners | 虚拟机 `/opt/kafka/config/server.properties` |
| 3 | 重启 Kafka | 虚拟机终端 |
| 4 | 修改 `backend/config.py` 第 6、16 行 | Windows 项目代码 |
| 5 | 修改 `data_generator/config.py` 第 8、18 行 | Windows 项目代码 |
| 6 | 修改 `data_generator/generate_all.py` 第 14 行 | Windows 项目代码 |
| 7 | 修改 `data_generator/realtime_producer.py` 第 23 行 | Windows 项目代码 |
| 8 | 重启后端 Flask 服务 | Windows 终端 |
