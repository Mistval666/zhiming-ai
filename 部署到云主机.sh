#!/usr/bin/env bash
# 知命 AI · 云主机一键部署脚本
# 用法：
#   1. 把 D:\知命AI-仓库.zip 上传到服务器并解压，进入导出的目录
#   2. 在这个目录里执行： bash 部署到云主机.sh
#   3. 脚本会安装 Docker、构建镜像、启动容器（端口 8000）
set -euo pipefail

cd "$(dirname "$0")"

echo "== 知命 AI 部署开始 =="
echo "当前目录：$(pwd)"

# 1) 环境变量：没有 .env 就交互式写入
if [ ! -f .env ]; then
  echo
  echo "没有找到 .env，需要你的 DeepSeek API Key（只在本机保存）"
  read -r -p "DEEPSEEK_API_KEY: " KEY
  if [ -z "$KEY" ]; then
    echo "Key 不能为空，退出"; exit 1
  fi
  cat > .env <<EOF
DEEPSEEK_API_KEY=$KEY
DEEPSEEK_MODEL=deepseek-chat
EOF
  chmod 600 .env
  echo "已生成 .env"
fi

# 2) 安装 Docker（按系统自动选择）
if ! command -v docker >/dev/null 2>&1; then
  echo
  echo "== 安装 Docker（使用阿里云镜像） =="
  if [ -f /etc/debian_version ]; then
    apt-get update -y
    apt-get install -y curl ca-certificates
  elif [ -f /etc/redhat-release ]; then
    yum install -y curl ca-certificates
  fi
  curl -fsSL https://get.docker.com | bash -s docker --mirror Aliyun
  systemctl enable --now docker
else
  echo "Docker 已安装：$(docker --version)"
fi

# 3) 构建镜像
echo
echo "== 构建镜像（约 1–3 分钟） =="
docker build -t zhiming-ai:latest .

# 4) 启动容器（替换旧容器）
echo
echo "== 启动容器 =="
docker rm -f zhiming-ai >/dev/null 2>&1 || true
docker run -d \
  --name zhiming-ai \
  --restart unless-stopped \
  --env-file .env \
  -p 8000:8000 \
  zhiming-ai:latest

echo
echo "== 完成 =="
IP=$(hostname -I 2>/dev/null | awk '{print $1}')
echo "访问地址： http://${IP:-你的服务器IP}:8000"
echo "如果访问不了："
echo "  1) 云厂商控制台的安全组里放行 TCP 8000"
echo "  2) 系统防火墙放行 8000（如 ufw allow 8000 / firewall-cmd --add-port=8000/tcp）"
echo
echo "查看日志： docker logs -f zhiming-ai"
