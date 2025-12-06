#!/bin/bash
# 安装 systemd 服务的脚本

set -e

# 颜色输出
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${GREEN}PNG to WebP 服务安装脚本${NC}"
echo ""

# 获取脚本所在目录
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SERVICE_FILE="$SCRIPT_DIR/img-auto-opt.service"
SYSTEMD_DIR="/etc/systemd/system"

# 检查服务文件是否存在
if [ ! -f "$SERVICE_FILE" ]; then
    echo -e "${RED}错误: 找不到服务文件 $SERVICE_FILE${NC}"
    exit 1
fi

# 获取用户输入
read -p "请输入要监控的目录路径: " WATCH_DIR
read -p "请输入运行服务的用户名 (默认: $USER): " SERVICE_USER
SERVICE_USER=${SERVICE_USER:-$USER}

read -p "请输入 WebP 质量 (0-100, 默认: 85): " QUALITY
QUALITY=${QUALITY:-85}

read -p "是否递归监控子目录? (y/n, 默认: y): " RECURSIVE
RECURSIVE=${RECURSIVE:-y}

# 构建命令
CMD="$SCRIPT_DIR/.venv/bin/python $SCRIPT_DIR/png_to_webp_watcher.py $WATCH_DIR --quality $QUALITY"
if [ "$RECURSIVE" != "y" ]; then
    CMD="$CMD --no-recursive"
fi

# 创建临时服务文件
TEMP_SERVICE=$(mktemp)
sed "s|/path/to/img-auto-opt|$SCRIPT_DIR|g" "$SERVICE_FILE" | \
sed "s|/path/to/watch/directory|$WATCH_DIR|g" | \
sed "s|%i|$SERVICE_USER|g" | \
sed "s|ExecStart=.*|ExecStart=$CMD|g" > "$TEMP_SERVICE"

# 复制到 systemd 目录
echo -e "${YELLOW}需要 sudo 权限来安装服务...${NC}"
sudo cp "$TEMP_SERVICE" "$SYSTEMD_DIR/img-auto-opt.service"
rm "$TEMP_SERVICE"

# 重新加载 systemd
sudo systemctl daemon-reload

echo ""
echo -e "${GREEN}服务安装完成!${NC}"
echo ""
echo "使用以下命令管理服务:"
echo -e "  ${YELLOW}启动服务:${NC} sudo systemctl start img-auto-opt"
echo -e "  ${YELLOW}停止服务:${NC} sudo systemctl stop img-auto-opt"
echo -e "  ${YELLOW}查看状态:${NC} sudo systemctl status img-auto-opt"
echo -e "  ${YELLOW}查看日志:${NC} sudo journalctl -u img-auto-opt -f"
echo -e "  ${YELLOW}开机自启:${NC} sudo systemctl enable img-auto-opt"
echo -e "  ${YELLOW}取消自启:${NC} sudo systemctl disable img-auto-opt"
echo ""

read -p "是否现在启动服务? (y/n): " START_NOW
if [ "$START_NOW" = "y" ]; then
    sudo systemctl start img-auto-opt
    echo -e "${GREEN}服务已启动${NC}"
    sudo systemctl status img-auto-opt
fi

