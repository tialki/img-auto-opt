# PNG to WebP 自动转换服务

自动监测目录下 PNG 文件变化并转换为 WebP 格式的服务。

## 功能特性

- 自动监控指定目录下的 PNG 文件变化
- 文件创建或修改时自动转换为 WebP 格式
- 转换后的文件命名为：`原文件名__.webp`（例如：`image.png__.webp`）
- 支持递归监控子目录
- 可配置 WebP 质量

## 安装依赖

使用 uv 管理项目：

```bash
uv sync
```

## 运行方式

### 方式 1: 直接运行（前台）

```bash
uv run python png_to_webp_watcher.py /path/to/your/images
```

### 方式 2: 后台运行（使用 nohup）

```bash
nohup uv run python png_to_webp_watcher.py /path/to/your/images > /tmp/png-to-webp.log 2>&1 &
```

### 方式 3: 作为 systemd 服务运行（推荐）

使用安装脚本：

```bash
chmod +x install-service.sh
./install-service.sh
```

脚本会引导你输入：

- 要监控的目录路径
- 运行服务的用户名
- WebP 质量设置
- 是否递归监控

## 服务管理命令

```bash
# 启动服务
sudo systemctl start img-auto-opt

# 停止服务
sudo systemctl stop img-auto-opt

# 重启服务
sudo systemctl restart img-auto-opt

# 查看服务状态
sudo systemctl status img-auto-opt

# 查看服务日志
sudo journalctl -u img-auto-opt -f

# 查看最近 100 行日志
sudo journalctl -u img-auto-opt -n 100

# 开机自启动
sudo systemctl enable img-auto-opt

# 取消开机自启动
sudo systemctl disable img-auto-opt
```

## 命令行参数

```bash
python png_to_webp_watcher.py <目录路径> [选项]

选项:
  --quality 0-100      WebP 图片质量 (默认: 85)
  --no-recursive       不递归监控子目录
```

## 示例

```bash
# 监控 /var/www/images 目录，使用默认质量
python png_to_webp_watcher.py /var/www/images

# 监控目录，设置质量为 90
python png_to_webp_watcher.py /var/www/images --quality 90

# 只监控当前目录，不递归
python png_to_webp_watcher.py /var/www/images --no-recursive
```

## 日志

- 如果作为 systemd 服务运行，日志会输出到 systemd journal
- 使用 `sudo journalctl -u img-auto-opt -f` 查看实时日志
- 如果使用 nohup 运行，日志会输出到指定的日志文件
