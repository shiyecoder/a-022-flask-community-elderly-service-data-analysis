#!/bin/bash
# ============================================================
# 社区养老服务数据分析系统 — CentOS 7 大数据环境安装脚本
# 安装: JDK + Hadoop + Spark + Kafka + MySQL + Python3
# 前端后端在 Windows 运行, 此处不安装
# 使用: bash install_env.sh
# ============================================================

set -e

GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
CYAN='\033[0;36m'
NC='\033[0m'

info()  { echo -e "${CYAN}[INFO] $1${NC}"; }
ok()    { echo -e "${GREEN}[OK]   $1${NC}"; }
warn()  { echo -e "${YELLOW}[WARN] $1${NC}"; }
fail()  { echo -e "${RED}[FAIL] $1${NC}"; exit 1; }

# 带进度条的下载函数, 自动尝试多个镜像
# 特性:
# 1) 快速失败切换镜像，避免长时间卡住
# 2) 支持断点续传
# 3) 若目标文件已存在且非空，直接复用
download() {
    local output=$1
    shift
    local urls=("$@")
    if [ -s "${output}" ]; then
        ok "  检测到已下载文件, 直接复用: ${output}"
        return 0
    fi
    for url in "${urls[@]}"; do
        info "  尝试下载: ${url}"
        if wget --progress=bar:force --timeout=15 --tries=1 --continue -O "${output}" "${url}" 2>&1; then
            ok "  下载成功: ${output}"
            return 0
        fi
        warn "  该镜像下载失败, 换下一个..."
        rm -f "${output}"
    done
    fail "所有镜像下载均失败, 请检查网络"
}

INSTALL_DIR=/opt
HADOOP_VERSION=3.1.3
SPARK_VERSION=3.2.4
KAFKA_VERSION=2.8.2
SCALA_VERSION=2.13
MYSQL_JDBC_VERSION=5.1.49

echo ""
echo "=========================================================="
echo "  社区养老服务数据分析系统 — 大数据环境安装 (CentOS 7)"
echo "=========================================================="
echo "  安装: JDK + Hadoop + Spark + Kafka + MySQL + Python3"
echo "  前端后端在 Windows 运行, 此处不安装"
echo "=========================================================="
echo ""

if [ "$(id -u)" -ne 0 ]; then
    fail "请使用 root 用户执行此脚本"
fi

# ========== 0. 网络检查 ==========
info "【0】检查网络连通性..."
if ping -c 2 -W 3 baidu.com > /dev/null 2>&1; then
    ok "外网可达 (baidu.com)"
else
    warn "ping baidu.com 失败, 尝试 ping 阿里云..."
    if ping -c 2 -W 3 mirrors.aliyun.com > /dev/null 2>&1; then
        ok "阿里云镜像可达"
    else
        fail "网络不通, 请先检查虚拟机网络配置"
    fi
fi

# 测试下载速度
info "  测试下载速度..."
TEST_START=$(date +%s)
wget --progress=dot -O /dev/null "https://mirrors.huaweicloud.com/centos-vault/7.9.2009/os/x86_64/Packages/wget-1.14-18.el7_6.1.x86_64.rpm" 2>&1 | tail -1
TEST_END=$(date +%s)
TEST_COST=$((TEST_END - TEST_START))
if [ $TEST_COST -gt 30 ]; then
    warn "下载速度较慢 (${TEST_COST}秒), 大文件可能需要较长时间"
else
    ok "下载速度正常 (${TEST_COST}秒)"
fi

# ========== 1. 基础工具 + yum 源 ==========
info "【1/8】安装基础工具 & 配置 yum 源..."

if [ ! -f /etc/yum.repos.d/CentOS-Base.repo.bak ]; then
    cp /etc/yum.repos.d/CentOS-Base.repo /etc/yum.repos.d/CentOS-Base.repo.bak 2>/dev/null || true
fi

cat > /etc/yum.repos.d/CentOS-Base.repo << 'REPOEOF'
[base]
name=CentOS-7 - Base
baseurl=https://mirrors.huaweicloud.com/centos-vault/7.9.2009/os/$basearch/
        https://mirrors.aliyun.com/centos-vault/7.9.2009/os/$basearch/
        https://mirrors.tuna.tsinghua.edu.cn/centos-vault/7.9.2009/os/$basearch/
gpgcheck=0
enabled=1

[updates]
name=CentOS-7 - Updates
baseurl=https://mirrors.huaweicloud.com/centos-vault/7.9.2009/updates/$basearch/
        https://mirrors.aliyun.com/centos-vault/7.9.2009/updates/$basearch/
        https://mirrors.tuna.tsinghua.edu.cn/centos-vault/7.9.2009/updates/$basearch/
gpgcheck=0
enabled=1

[extras]
name=CentOS-7 - Extras
baseurl=https://mirrors.huaweicloud.com/centos-vault/7.9.2009/extras/$basearch/
        https://mirrors.aliyun.com/centos-vault/7.9.2009/extras/$basearch/
        https://mirrors.tuna.tsinghua.edu.cn/centos-vault/7.9.2009/extras/$basearch/
gpgcheck=0
enabled=1
REPOEOF

yum clean all > /dev/null 2>&1
yum makecache fast 2>&1 | tail -3
yum install -y wget vim net-tools lsof unzip tar gcc make 2>&1 | tail -3

ok "基础工具就绪"

# ========== 2. JDK 1.8 ==========
info "【2/8】安装 JDK 1.8..."

if java -version 2>&1 | grep -q "1.8"; then
    ok "JDK 1.8 已存在, 跳过"
else
    yum install -y java-1.8.0-openjdk java-1.8.0-openjdk-devel 2>&1 | tail -3
    ok "JDK 1.8 安装完成"
fi

JAVA_HOME_FINAL=$(ls -d /usr/lib/jvm/java-1.8.0-openjdk-* 2>/dev/null | head -1)
if [ -z "$JAVA_HOME_FINAL" ]; then
    JAVA_HOME_FINAL=/usr/lib/jvm/java-1.8.0-openjdk
fi
ok "JAVA_HOME = ${JAVA_HOME_FINAL}"

# ========== 3. Hadoop 3.1.3 ==========
info "【3/8】安装 Hadoop ${HADOOP_VERSION} (约 340MB)..."

if [ -d "${INSTALL_DIR}/hadoop" ]; then
    ok "Hadoop 目录已存在, 跳过下载"
else
    cd /tmp
    download "hadoop.tar.gz" \
        "https://mirrors.huaweicloud.com/apache/hadoop/common/hadoop-${HADOOP_VERSION}/hadoop-${HADOOP_VERSION}.tar.gz" \
        "https://mirrors.tuna.tsinghua.edu.cn/apache/hadoop/common/hadoop-${HADOOP_VERSION}/hadoop-${HADOOP_VERSION}.tar.gz" \
        "https://mirrors.aliyun.com/apache/hadoop/common/hadoop-${HADOOP_VERSION}/hadoop-${HADOOP_VERSION}.tar.gz" \
        "https://dlcdn.apache.org/hadoop/common/hadoop-${HADOOP_VERSION}/hadoop-${HADOOP_VERSION}.tar.gz" \
        "https://archive.apache.org/dist/hadoop/common/hadoop-${HADOOP_VERSION}/hadoop-${HADOOP_VERSION}.tar.gz"

    info "  解压中..."
    tar -xzf hadoop.tar.gz -C ${INSTALL_DIR}/
    mv ${INSTALL_DIR}/hadoop-${HADOOP_VERSION} ${INSTALL_DIR}/hadoop
    rm -f hadoop.tar.gz
    ok "Hadoop 解压完成"
fi

echo "export JAVA_HOME=${JAVA_HOME_FINAL}" > ${INSTALL_DIR}/hadoop/etc/hadoop/hadoop-env.sh

cat > ${INSTALL_DIR}/hadoop/etc/hadoop/core-site.xml << 'EOF'
<?xml version="1.0"?>
<configuration>
  <property><name>fs.defaultFS</name><value>hdfs://localhost:9000</value></property>
  <property><name>hadoop.tmp.dir</name><value>/opt/hadoop/tmp</value></property>
</configuration>
EOF

cat > ${INSTALL_DIR}/hadoop/etc/hadoop/hdfs-site.xml << 'EOF'
<?xml version="1.0"?>
<configuration>
  <property><name>dfs.replication</name><value>1</value></property>
  <property><name>dfs.namenode.name.dir</name><value>/opt/hadoop/data/namenode</value></property>
  <property><name>dfs.datanode.data.dir</name><value>/opt/hadoop/data/datanode</value></property>
</configuration>
EOF

mkdir -p ${INSTALL_DIR}/hadoop/tmp ${INSTALL_DIR}/hadoop/data/namenode ${INSTALL_DIR}/hadoop/data/datanode
ok "Hadoop 配置完成"

# ========== 4. Spark 3.2.4 ==========
info "【4/8】安装 Spark ${SPARK_VERSION} (约 280MB)..."

if [ -d "${INSTALL_DIR}/spark" ]; then
    ok "Spark 目录已存在, 跳过下载"
else
    SPARK_PKG="spark-${SPARK_VERSION}-bin-hadoop3.2"
    cd /tmp
    download "spark.tgz" \
        "https://mirrors.huaweicloud.com/apache/spark/spark-${SPARK_VERSION}/${SPARK_PKG}.tgz" \
        "https://mirrors.tuna.tsinghua.edu.cn/apache/spark/spark-${SPARK_VERSION}/${SPARK_PKG}.tgz" \
        "https://mirrors.aliyun.com/apache/spark/spark-${SPARK_VERSION}/${SPARK_PKG}.tgz" \
        "https://dlcdn.apache.org/spark/spark-${SPARK_VERSION}/${SPARK_PKG}.tgz" \
        "https://archive.apache.org/dist/spark/spark-${SPARK_VERSION}/${SPARK_PKG}.tgz"

    info "  解压中..."
    tar -xzf spark.tgz -C ${INSTALL_DIR}/
    mv ${INSTALL_DIR}/${SPARK_PKG} ${INSTALL_DIR}/spark
    rm -f spark.tgz
    ok "Spark 解压完成"
fi

ok "Spark 配置完成"

# ========== 5. Kafka 2.8.2 ==========
info "【5/8】安装 Kafka ${KAFKA_VERSION} (约 80MB)..."

if [ -d "${INSTALL_DIR}/kafka" ]; then
    ok "Kafka 目录已存在, 跳过下载"
else
    cd /tmp
    # 支持手工预放文件:
    # 1) /tmp/kafka.tgz
    # 2) /tmp/kafka_2.13-2.8.2.tgz 或 /tmp/kafka_2.12-2.8.2.tgz
    if [ -s "/tmp/kafka.tgz" ]; then
        info "检测到预下载文件 /tmp/kafka.tgz, 校验完整性..."
        if tar -tzf /tmp/kafka.tgz > /dev/null 2>&1; then
            ok "预下载包校验通过, 跳过在线下载"
        else
            warn "预下载包损坏(不完整), 已删除并重新下载"
            rm -f /tmp/kafka.tgz
        fi
    fi

    if [ ! -s "/tmp/kafka.tgz" ]; then
        download "kafka.tgz" \
            "https://mirrors.tuna.tsinghua.edu.cn/apache/kafka/${KAFKA_VERSION}/kafka_2.13-${KAFKA_VERSION}.tgz" \
            "https://mirrors.aliyun.com/apache/kafka/${KAFKA_VERSION}/kafka_2.13-${KAFKA_VERSION}.tgz" \
            "https://mirrors.huaweicloud.com/apache/kafka/${KAFKA_VERSION}/kafka_2.13-${KAFKA_VERSION}.tgz" \
            "https://mirrors.tuna.tsinghua.edu.cn/apache/kafka/${KAFKA_VERSION}/kafka_2.12-${KAFKA_VERSION}.tgz" \
            "https://mirrors.aliyun.com/apache/kafka/${KAFKA_VERSION}/kafka_2.12-${KAFKA_VERSION}.tgz" \
            "https://mirrors.huaweicloud.com/apache/kafka/${KAFKA_VERSION}/kafka_2.12-${KAFKA_VERSION}.tgz" \
            "https://dlcdn.apache.org/kafka/${KAFKA_VERSION}/kafka_2.13-${KAFKA_VERSION}.tgz" \
            "https://archive.apache.org/dist/kafka/${KAFKA_VERSION}/kafka_2.13-${KAFKA_VERSION}.tgz" \
            "https://archive.apache.org/dist/kafka/${KAFKA_VERSION}/kafka_2.12-${KAFKA_VERSION}.tgz"
    fi

    # 二次校验，避免下载中断导致 tar 解压失败
    if ! tar -tzf /tmp/kafka.tgz > /dev/null 2>&1; then
        rm -f /tmp/kafka.tgz
        fail "Kafka 压缩包校验失败(文件不完整)，请重新执行脚本"
    fi

    info "  解压中..."
    tar -xzf kafka.tgz -C ${INSTALL_DIR}/
    if [ -d "${INSTALL_DIR}/kafka_2.13-${KAFKA_VERSION}" ]; then
        mv "${INSTALL_DIR}/kafka_2.13-${KAFKA_VERSION}" "${INSTALL_DIR}/kafka"
    elif [ -d "${INSTALL_DIR}/kafka_2.12-${KAFKA_VERSION}" ]; then
        mv "${INSTALL_DIR}/kafka_2.12-${KAFKA_VERSION}" "${INSTALL_DIR}/kafka"
    else
        fail "Kafka 解压目录未找到, 请检查 kafka.tgz 是否完整"
    fi
    rm -f kafka.tgz
    ok "Kafka 解压完成"
fi

mkdir -p /tmp/kafka-logs /tmp/zookeeper

# Kafka 开放外部访问
sed -i "s|#listeners=PLAINTEXT://:9092|listeners=PLAINTEXT://0.0.0.0:9092|g" ${INSTALL_DIR}/kafka/config/server.properties
LOCAL_IP=$(hostname -I | awk '{print $1}')
sed -i "s|#advertised.listeners=PLAINTEXT://your.host.name:9092|advertised.listeners=PLAINTEXT://${LOCAL_IP}:9092|g" ${INSTALL_DIR}/kafka/config/server.properties

ok "Kafka 配置完成 (已开放外部访问)"

# ========== 6. MySQL 5.7 ==========
info "【6/8】安装 MySQL..."

if systemctl list-unit-files 2>/dev/null | grep -q mysqld; then
    ok "MySQL 已安装, 跳过"
elif systemctl list-unit-files 2>/dev/null | grep -q mariadb; then
    ok "MariaDB 已安装, 跳过"
else
    info "  安装 MariaDB (CentOS 7 自带源, 快速)..."
    yum install -y mariadb-server mariadb 2>&1 | tail -3
    ok "MariaDB 安装完成"
fi

systemctl start mysqld 2>/dev/null || systemctl start mariadb 2>/dev/null
systemctl enable mysqld 2>/dev/null || systemctl enable mariadb 2>/dev/null

if systemctl is-active --quiet mysqld; then
    TEMP_PWD=$(grep 'temporary password' /var/log/mysqld.log 2>/dev/null | tail -1 | awk '{print $NF}')
    if [ -n "$TEMP_PWD" ]; then
        info "  MySQL 临时密码: ${TEMP_PWD}"
        mysql --connect-expired-password -uroot -p"${TEMP_PWD}" -e "
            SET GLOBAL validate_password_policy=LOW;
            SET GLOBAL validate_password_length=6;
            ALTER USER 'root'@'localhost' IDENTIFIED BY '123456';
            FLUSH PRIVILEGES;
        " 2>/dev/null && ok "密码已设为 123456" || warn "密码修改需手动处理"
    else
        mysql -uroot -p123456 -e "SELECT 1" 2>/dev/null && ok "密码已是 123456" || \
        warn "请手动设置密码为 123456"
    fi
elif systemctl is-active --quiet mariadb; then
    mysqladmin -u root password '123456' 2>/dev/null || true
    mysql -uroot -p123456 -e "SELECT 1" 2>/dev/null && ok "密码已设为 123456" || \
    warn "请手动设置密码"
fi

mysql -uroot -p123456 -e "
    GRANT ALL PRIVILEGES ON *.* TO 'root'@'%' IDENTIFIED BY '123456' WITH GRANT OPTION;
    FLUSH PRIVILEGES;
" 2>/dev/null && ok "MySQL 远程连接已开启" || warn "远程授权需手动执行"

ok "MySQL 就绪"

# ========== 7. Python 3 + pip ==========
info "【7/8】安装 Python 3..."

if python3 --version 2>/dev/null | grep -q "Python 3"; then
    ok "Python 3 已存在"
else
    yum install -y python3 python3-pip python3-devel 2>&1 | tail -3
    ok "Python 3 安装完成"
fi

mkdir -p ~/.pip
cat > ~/.pip/pip.conf << 'PIPEOF'
[global]
# pip 国内镜像加速（主：清华，备：阿里、华为）
# 说明：
# - index-url 是主镜像
# - extra-index-url 是备用镜像（同一包可从不同源获取，且部分包在不同源同步速度不同）
index-url = https://pypi.tuna.tsinghua.edu.cn/simple
extra-index-url = https://mirrors.aliyun.com/pypi/simple/
extra-index-url = https://repo.huaweicloud.com/repository/pypi/simple

trusted-host = pypi.tuna.tsinghua.edu.cn
trusted-host = mirrors.aliyun.com
trusted-host = repo.huaweicloud.com

# 适当的网络超时与重试，避免“卡住像不动”
timeout = 30
retries = 2
PIPEOF

pip3 install --upgrade pip > /dev/null 2>&1
pip3 install pymysql pyspark kafka-python faker 2>&1 | tail -5

ok "Python 依赖安装完成"

# ========== 8. MySQL JDBC 驱动 ==========
info "【8/8】下载 MySQL JDBC 驱动 (约 1MB)..."

JDBC_JAR="mysql-connector-java-${MYSQL_JDBC_VERSION}.jar"
JDBC_DIR="${INSTALL_DIR}/spark/jars"

if [ -f "${JDBC_DIR}/${JDBC_JAR}" ]; then
    ok "JDBC 驱动已存在"
else
    cd /tmp
    download "${JDBC_JAR}" \
        "https://repo1.maven.org/maven2/mysql/mysql-connector-java/${MYSQL_JDBC_VERSION}/${JDBC_JAR}" \
        "https://mirrors.huaweicloud.com/repository/maven/mysql/mysql-connector-java/${MYSQL_JDBC_VERSION}/${JDBC_JAR}"

    cp ${JDBC_JAR} ${JDBC_DIR}/
    rm -f ${JDBC_JAR}
    ok "JDBC 驱动已放入 Spark jars"
fi

# ============================================================
# 环境变量
# ============================================================
info "写入环境变量..."

cat > /etc/profile.d/bigdata_env.sh << ENVEOF
export JAVA_HOME=${JAVA_HOME_FINAL}
export HADOOP_HOME=${INSTALL_DIR}/hadoop
export SPARK_HOME=${INSTALL_DIR}/spark
export KAFKA_HOME=${INSTALL_DIR}/kafka
export PYSPARK_PYTHON=python3
export PATH=\$JAVA_HOME/bin:\$HADOOP_HOME/bin:\$HADOOP_HOME/sbin:\$SPARK_HOME/bin:\$KAFKA_HOME/bin:\$PATH
export MYSQL_JDBC_JAR=${INSTALL_DIR}/spark/jars/${JDBC_JAR}
ENVEOF

source /etc/profile.d/bigdata_env.sh
ok "环境变量写入 /etc/profile.d/bigdata_env.sh"

# ============================================================
# SSH 免密
# ============================================================
info "配置 SSH 免密登录..."

if [ ! -f ~/.ssh/id_rsa ]; then
    ssh-keygen -t rsa -P '' -f ~/.ssh/id_rsa > /dev/null 2>&1
fi
cat ~/.ssh/id_rsa.pub >> ~/.ssh/authorized_keys 2>/dev/null
chmod 600 ~/.ssh/authorized_keys
ssh-keyscan -H localhost >> ~/.ssh/known_hosts 2>/dev/null
ssh-keyscan -H 0.0.0.0 >> ~/.ssh/known_hosts 2>/dev/null

ok "SSH 免密配置完成"

# ============================================================
# 格式化 HDFS
# ============================================================
info "格式化 HDFS..."

if [ ! -d "${INSTALL_DIR}/hadoop/data/namenode/current" ]; then
    ${INSTALL_DIR}/hadoop/bin/hdfs namenode -format -force > /dev/null 2>&1
    ok "HDFS 格式化完成"
else
    ok "HDFS 已格式化, 跳过"
fi

# ============================================================
# 关闭防火墙
# ============================================================
info "关闭防火墙..."

systemctl stop firewalld 2>/dev/null || true
systemctl disable firewalld 2>/dev/null || true
setenforce 0 2>/dev/null || true
sed -i 's/SELINUX=enforcing/SELINUX=disabled/g' /etc/selinux/config 2>/dev/null || true

ok "防火墙已关闭"

# ============================================================
# 验证
# ============================================================
LOCAL_IP=$(hostname -I | awk '{print $1}')

echo ""
echo "=========================================================="
echo -e "${GREEN}  大数据环境安装完成!${NC}"
echo "=========================================================="
echo ""
echo -n "  Java:   "; java -version 2>&1 | head -1
echo -n "  Python: "; python3 --version 2>&1
echo "  Hadoop: ${INSTALL_DIR}/hadoop (v${HADOOP_VERSION})"
echo "  Spark:  ${INSTALL_DIR}/spark  (v${SPARK_VERSION})"
echo "  Kafka:  ${INSTALL_DIR}/kafka  (v${KAFKA_VERSION})"
echo "  MySQL:  已启动, root/123456"
echo "  JDBC:   ${INSTALL_DIR}/spark/jars/${JDBC_JAR}"
echo ""
echo "=========================================================="
echo -e "${YELLOW}  执行以下命令使环境变量生效:${NC}"
echo "    source /etc/profile.d/bigdata_env.sh"
echo ""
echo "  虚拟机 IP: ${LOCAL_IP}"
echo "  Windows 连接地址:"
echo "    MySQL:  ${LOCAL_IP}:3306"
echo "    Kafka:  ${LOCAL_IP}:9092"
echo "=========================================================="
