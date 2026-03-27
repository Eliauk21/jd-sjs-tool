#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
京东商家工具 - 主应用入口
整合图片生成和京东商家自动化功能
"""

import sys
from pathlib import Path

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent))

import customtkinter as ctk
from gui.app import JDShopToolApp


def main():
    """主函数"""
    # 设置外观
    ctk.set_appearance_mode("light")  # 浅色模式
    ctk.set_default_color_theme("blue")  # 蓝色主题

    # 创建应用
    app = JDShopToolApp()
    app.mainloop()


if __name__ == "__main__":
    main()
