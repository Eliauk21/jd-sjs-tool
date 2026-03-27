#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
主应用窗口
"""

import customtkinter as ctk
from tkinter import filedialog, messagebox
from pathlib import Path

from gui.image_generator import ImageGeneratorPanel
from gui.jd_automation import JDAutomationPanel


class JDShopToolApp(ctk.CTk):
    """京东商家工具主应用"""

    def __init__(self):
        super().__init__()

        # 窗口配置
        self.title("京东商家工具 v1.0")
        self.geometry("1100x700")
        self.minsize(900, 600)

        # 设置窗口图标（如果有）
        try:
            icon_path = Path(__file__).parent / "assets" / "icon.ico"
            if icon_path.exists():
                self.iconbitmap(str(icon_path))
        except Exception:
            pass

        # 项目根目录
        self.root_dir = Path(__file__).parent.parent

        # 当前激活的面板
        self.current_panel = None

        # 创建主界面
        self._create_widgets()

    def _create_widgets(self):
        """创建主界面组件"""
        # 主容器
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # 左侧导航栏
        self._create_sidebar()

        # 右侧内容区
        self._create_content_area()

    def _create_sidebar(self):
        """创建左侧导航栏"""
        sidebar = ctk.CTkFrame(self, width=180, corner_radius=0)
        sidebar.grid(row=0, column=0, sticky="ns")
        sidebar.grid_propagate(False)

        # 标题
        title_label = ctk.CTkLabel(
            sidebar,
            text="京东商家工具",
            font=ctk.CTkFont(size=18, weight="bold")
        )
        title_label.pack(pady=20, padx=10)

        # 导航按钮容器
        nav_frame = ctk.CTkFrame(sidebar, fg_color="transparent")
        nav_frame.pack(fill="both", expand=True, padx=10, pady=10)

        # 图片生成按钮
        self.btn_image_gen = ctk.CTkButton(
            nav_frame,
            text="图片生成",
            height=50,
            font=ctk.CTkFont(size=14),
            command=self._show_image_generator
        )
        self.btn_image_gen.pack(fill="x", pady=5)

        # 京东自动化按钮
        self.btn_jd_auto = ctk.CTkButton(
            nav_frame,
            text="京东自动化",
            height=50,
            font=ctk.CTkFont(size=14),
            command=self._show_jd_automation
        )
        self.btn_jd_auto.pack(fill="x", pady=5)

        # 底部版本信息
        version_label = ctk.CTkLabel(
            sidebar,
            text="v1.0.0",
            font=ctk.CTkFont(size=10),
            text_color="gray"
        )
        version_label.pack(side="bottom", pady=10)

    def _create_content_area(self):
        """创建右侧内容区"""
        self.content_frame = ctk.CTkFrame(self, corner_radius=0, fg_color="transparent")
        self.content_frame.grid(row=0, column=1, sticky="nsew")
        self.content_frame.grid_columnconfigure(0, weight=1)
        self.content_frame.grid_rowconfigure(0, weight=1)

        # 默认显示图片生成面板
        self._show_image_generator()

    def _show_image_generator(self):
        """显示图片生成面板"""
        # 更新按钮状态
        self.btn_image_gen.configure(fg_color="#1E90FF")
        self.btn_jd_auto.configure(fg_color="#2E2E2E")

        # 清除现有内容
        if self.current_panel:
            self.current_panel.destroy()

        # 创建新的图片生成面板
        self.current_panel = ImageGeneratorPanel(
            self.content_frame,
            root_dir=self.root_dir
        )
        self.current_panel.grid(row=0, column=0, sticky="nsew")

    def _show_jd_automation(self):
        """显示京东自动化面板"""
        # 更新按钮状态
        self.btn_jd_auto.configure(fg_color="#1E90FF")
        self.btn_image_gen.configure(fg_color="#2E2E2E")

        # 清除现有内容
        if self.current_panel:
            self.current_panel.destroy()

        # 创建新的京东自动化面板
        self.current_panel = JDAutomationPanel(
            self.content_frame,
            root_dir=self.root_dir
        )
        self.current_panel.grid(row=0, column=0, sticky="nsew")
