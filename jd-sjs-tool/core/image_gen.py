#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
图片生成核心模块
从 shopConfig.json 读取店铺名称，批量生成带围边的图片
"""

import json
from typing import Optional, List
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path


def create_image(
    text: str = "Hello",
    bg_color: str = "#ffffff",
    text_color: str = "#000000",
    border_color: str = "#000000",
    width: int = 640,
    height: int = 914,
    border_width: int = 20,
    font_size: int = 48,
    font_path: Optional[str] = None,
    output_dir: str = ".",
    filename_prefix: Optional[str] = None,
) -> Path:
    """
    生成带围边的图片

    Args:
        text: 图片中心的文字
        bg_color: 背景颜色 (HEX 格式，如 #ffffff)
        text_color: 文字颜色 (HEX 格式)
        border_color: 围边颜色 (HEX 格式)
        width: 图片宽度 (包含围边)
        height: 图片高度 (包含围边)
        border_width: 围边宽度 (像素)
        font_size: 文字大小 (像素)
        font_path: 字体文件路径，默认使用系统字体
        output_dir: 输出目录
        filename_prefix: 文件名前缀

    Returns:
        生成图片的路径
    """
    # 计算内容区域 (去除围边)
    inner_width = width - 2 * border_width
    inner_height = height - 2 * border_width

    # 创建图片 (先画围边背景)
    img = Image.new("RGB", (width, height), border_color)

    # 绘制内部背景
    draw = ImageDraw.Draw(img)
    inner_rect = [
        border_width,
        border_width,
        width - border_width,
        height - border_width,
    ]
    draw.rectangle(inner_rect, fill=bg_color)

    # 加载字体
    if font_path:
        try:
            font = ImageFont.truetype(font_path, font_size)
        except Exception:
            font = ImageFont.load_default()
    else:
        # 尝试加载中文字体
        system_fonts = [
            "C:/Windows/Fonts/simhei.ttf",      # 黑体
            "C:/Windows/Fonts/simsun.ttc",      # 宋体
            "C:/Windows/Fonts/msyh.ttc",        # 微软雅黑
            "/System/Library/Fonts/PingFang.ttc",  # macOS 苹方
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        ]
        font = ImageFont.load_default()
        for font_file in system_fonts:
            try:
                font = ImageFont.truetype(font_file, font_size)
                break
            except Exception:
                continue

    # 计算文字位置 (居中)
    bbox = draw.textbbox((0, 0), text, font=font)
    text_width = bbox[2] - bbox[0]
    text_height = bbox[3] - bbox[1]

    text_x = (inner_width - text_width) // 2 + border_width
    text_y = (inner_height - text_height) // 2 + border_width

    # 绘制文字
    draw.text((text_x, text_y), text, fill=text_color, font=font)

    # 生成文件名
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    # 创建文件名
    prefix = filename_prefix if filename_prefix else "".join(c if c.isalnum() or c in "-_." else "_" for c in text[:20])
    filename = f"{prefix}.png"
    filepath = output_path / filename

    # 保存图片
    img.save(filepath, "PNG")

    return filepath


def generate_preview_image(
    text: str = "预览文字",
    bg_color: str = "#ffffff",
    text_color: str = "#000000",
    border_color: str = "#000000",
    width: int = 640,
    height: int = 914,
    border_width: int = 20,
    font_size: int = 40,
) -> Image.Image:
    """
    生成预览图片（不保存，返回 Image 对象）

    Args:
        text: 图片中心的文字
        bg_color: 背景颜色 (HEX 格式)
        text_color: 文字颜色 (HEX 格式)
        border_color: 围边颜色 (HEX 格式)
        width: 图片宽度
        height: 图片高度
        border_width: 围边宽度
        font_size: 文字大小

    Returns:
        PIL Image 对象
    """
    inner_width = width - 2 * border_width
    inner_height = height - 2 * border_width

    img = Image.new("RGB", (width, height), border_color)
    draw = ImageDraw.Draw(img)

    inner_rect = [
        border_width,
        border_width,
        width - border_width,
        height - border_width,
    ]
    draw.rectangle(inner_rect, fill=bg_color)

    # 加载字体
    system_fonts = [
        "C:/Windows/Fonts/simhei.ttf",
        "C:/Windows/Fonts/simsun.ttc",
        "C:/Windows/Fonts/msyh.ttc",
    ]
    font = ImageFont.load_default()
    for font_file in system_fonts:
        try:
            font = ImageFont.truetype(font_file, font_size)
            break
        except Exception:
            continue

    # 计算文字位置
    bbox = draw.textbbox((0, 0), text, font=font)
    text_width = bbox[2] - bbox[0]
    text_height = bbox[3] - bbox[1]

    text_x = (inner_width - text_width) // 2 + border_width
    text_y = (inner_height - text_height) // 2 + border_width

    draw.text((text_x, text_y), text, fill=text_color, font=font)

    return img


def load_shop_config(config_path: str) -> List[dict]:
    """
    读取店铺配置文件

    Args:
        config_path: shopConfig.json 文件路径

    Returns:
        店铺配置列表
    """
    config_file = Path(config_path)
    if not config_file.exists():
        raise FileNotFoundError(f"配置文件不存在：{config_path}")

    with open(config_file, "r", encoding="utf-8") as f:
        return json.load(f)


def generate_batch(
    shop_config: List[dict],
    output_dir: str,
    bg_color: str = "#ffffff",
    text_color: str = "#000000",
    border_color: str = "#000000",
    border_width: int = 20,
    font_size: int = 40,
    progress_callback=None,
) -> tuple:
    """
    批量生成图片

    Args:
        shop_config: 店铺配置列表
        output_dir: 输出目录
        bg_color: 背景颜色
        text_color: 文字颜色
        border_color: 围边颜色
        border_width: 围边宽度
        font_size: 文字大小
        progress_callback: 进度回调函数，参数为 (current, total, shop_name, success, message)

    Returns:
        (成功数量，失败数量，结果列表)
    """
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    total = len(shop_config)
    success_count = 0
    fail_count = 0
    results = []

    for i, item in enumerate(shop_config):
        shop_id = item.get("shopId", "unknown")
        shop_name = item.get("shopName", "Unknown")

        try:
            filepath = create_image(
                text=shop_name,
                bg_color=bg_color,
                text_color=text_color,
                border_color=border_color,
                width=640,
                height=914,
                border_width=border_width,
                font_size=font_size,
                output_dir=str(output_path),
                filename_prefix=shop_id,
            )
            success_count += 1
            results.append({"shop_id": shop_id, "shop_name": shop_name, "success": True, "filepath": str(filepath)})

            if progress_callback:
                progress_callback(i + 1, total, shop_name, True, str(filepath))

        except Exception as e:
            fail_count += 1
            results.append({"shop_id": shop_id, "shop_name": shop_name, "success": False, "error": str(e)})

            if progress_callback:
                progress_callback(i + 1, total, shop_name, False, str(e))

    return success_count, fail_count, results
