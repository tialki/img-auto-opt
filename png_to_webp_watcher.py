#!/usr/bin/env python3
"""
PNG 文件监控和自动转换为 WebP 格式的工具
监测指定目录下的 PNG 文件变化，自动转换为 WebP 格式并保存在同目录下
"""

import os
import sys
import time
from pathlib import Path
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler, FileSystemEvent
from PIL import Image
import logging

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
logger = logging.getLogger(__name__)


class PNGToWebPHandler(FileSystemEventHandler):
    """处理 PNG 文件变化并转换为 WebP 的事件处理器"""
    
    def __init__(self, quality: int = 85):
        """
        初始化处理器
        
        Args:
            quality: WebP 图片质量 (0-100)，默认 85
        """
        super().__init__()
        self.quality = quality
        self.processed_files = set()  # 记录已处理的文件，避免重复处理
        
    def _convert_png_to_webp(self, png_path: Path):
        """
        将 PNG 文件转换为 WebP 格式
        
        Args:
            png_path: PNG 文件路径
        """
        try:
            # 检查文件是否存在且是 PNG 文件
            if not png_path.exists() or png_path.suffix.lower() != '.png':
                return
            
            # 生成 WebP 文件路径（同目录下，在原文件名后加上 __.webp）
            webp_path = png_path.with_name(png_path.name + '__.webp')
            
            # 如果 WebP 文件已存在且比 PNG 文件新，则跳过
            if webp_path.exists():
                if webp_path.stat().st_mtime >= png_path.stat().st_mtime:
                    logger.debug(f"跳过 {png_path.name}，WebP 文件已是最新")
                    return
            
            # 打开并转换图片
            logger.info(f"正在转换: {png_path.name} -> {webp_path.name}")
            with Image.open(png_path) as img:
                # 如果图片有透明度，使用 RGBA 模式
                if img.mode in ('RGBA', 'LA'):
                    img.save(webp_path, 'WEBP', quality=self.quality, method=6)
                else:
                    # 转换为 RGB 模式（WebP 支持）
                    rgb_img = img.convert('RGB')
                    rgb_img.save(webp_path, 'WEBP', quality=self.quality, method=6)
            
            logger.info(f"✓ 转换完成: {webp_path.name}")
            
        except Exception as e:
            logger.error(f"转换失败 {png_path.name}: {str(e)}")
    
    def on_created(self, event: FileSystemEvent):
        """文件创建时触发"""
        if not event.is_directory:
            file_path = Path(event.src_path)
            if file_path.suffix.lower() == '.png':
                # 等待文件写入完成
                time.sleep(0.5)
                self._convert_png_to_webp(file_path)
    
    def on_modified(self, event: FileSystemEvent):
        """文件修改时触发"""
        if not event.is_directory:
            file_path = Path(event.src_path)
            if file_path.suffix.lower() == '.png':
                # 避免重复处理（某些系统会触发多次修改事件）
                file_key = (file_path, file_path.stat().st_mtime)
                if file_key not in self.processed_files:
                    self.processed_files.add(file_key)
                    # 清理旧的记录（保留最近 100 个）
                    if len(self.processed_files) > 100:
                        self.processed_files = set(list(self.processed_files)[-50:])
                    
                    # 等待文件写入完成
                    time.sleep(0.5)
                    self._convert_png_to_webp(file_path)


def watch_directory(directory: str, quality: int = 85, recursive: bool = True):
    """
    监控指定目录下的 PNG 文件变化
    
    Args:
        directory: 要监控的目录路径
        quality: WebP 图片质量 (0-100)
        recursive: 是否递归监控子目录
    """
    watch_path = Path(directory).resolve()
    
    if not watch_path.exists():
        logger.error(f"目录不存在: {watch_path}")
        sys.exit(1)
    
    if not watch_path.is_dir():
        logger.error(f"路径不是目录: {watch_path}")
        sys.exit(1)
    
    logger.info(f"开始监控目录: {watch_path}")
    logger.info(f"WebP 质量: {quality}")
    logger.info(f"递归监控: {recursive}")
    logger.info("按 Ctrl+C 停止监控...")
    
    # 创建事件处理器和观察者
    event_handler = PNGToWebPHandler(quality=quality)
    observer = Observer()
    observer.schedule(event_handler, str(watch_path), recursive=recursive)
    
    # 启动监控
    observer.start()
    
    # 处理已存在的 PNG 文件
    logger.info("处理目录中已存在的 PNG 文件...")
    png_files = list(watch_path.rglob('*.png')) if recursive else list(watch_path.glob('*.png'))
    for png_file in png_files:
        event_handler._convert_png_to_webp(png_file)
    logger.info(f"已处理 {len(png_files)} 个 PNG 文件")
    
    try:
        # 保持运行
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        logger.info("\n正在停止监控...")
        observer.stop()
    
    observer.join()
    logger.info("监控已停止")


def main():
    """主函数"""
    import argparse
    
    parser = argparse.ArgumentParser(
        description='监控目录下的 PNG 文件并自动转换为 WebP 格式',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  %(prog)s /path/to/images
  %(prog)s /path/to/images --quality 90
  %(prog)s /path/to/images --no-recursive
        """
    )
    
    parser.add_argument(
        'directory',
        help='要监控的目录路径'
    )
    
    parser.add_argument(
        '--quality',
        type=int,
        default=85,
        choices=range(0, 101),
        metavar='0-100',
        help='WebP 图片质量 (默认: 85)'
    )
    
    parser.add_argument(
        '--no-recursive',
        action='store_true',
        help='不递归监控子目录'
    )
    
    args = parser.parse_args()
    
    watch_directory(
        directory=args.directory,
        quality=args.quality,
        recursive=not args.no_recursive
    )


if __name__ == '__main__':
    main()

