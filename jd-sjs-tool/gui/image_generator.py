#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
图片生成器 GUI 面板
"""

import customtkinter as ctk
from tkinter import filedialog, messagebox
from pathlib import Path
from PIL import Image, ImageTk
import json

from core.image_gen import load_shop_config, generate_preview_image, generate_batch


class ImageGeneratorPanel(ctk.CTkFrame):
    """图片生成器面板"""

    def __init__(self, master, root_dir: Path):
        super().__init__(master)

        self.root_dir = root_dir
        self.config_path = None
        self.shops = []
        self.preview_image_ref = None

        # 默认参数
        self.bg_color = ctk.StringVar(value="#ffffff")
        self.text_color = ctk.StringVar(value="#000000")
        self.border_color = ctk.StringVar(value="#000000")
        self.border_width = ctk.IntVar(value=20)
        self.font_size = ctk.IntVar(value=40)

        self._create_widgets()

    def _create_widgets(self):
        """创建界面组件"""
        # 主布局 - 上下结构
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        # 顶部配置区
        self._create_config_panel()

        # 中间内容区 - 左右结构
        self._create_content_area()

        # 底部状态栏
        self._create_status_bar()

    def _create_config_panel(self):
        """创建配置面板"""
        config_frame = ctk.CTkFrame(self)
        config_frame.grid(row=0, column=0, sticky="ew", padx=10, pady=10)
        config_frame.grid_columnconfigure(1, weight=1)

        # 配置文件选择
        ctk.CTkLabel(config_frame, text="配置文件:").grid(row=0, column=0, padx=5, pady=5, sticky="e")

        self.config_entry = ctk.CTkEntry(config_frame, width=400)
        self.config_entry.grid(row=0, column=1, padx=5, pady=5, sticky="w")

        # 尝试默认配置文件路径
        default_config = self.root_dir / "sjsZp" / "shopConfig.json"
        if default_config.exists():
            self.config_path = str(default_config)
            self.config_entry.insert(0, self.config_path)
            self._load_shops()

        ctk.CTkButton(
            config_frame,
            text="浏览...",
            width=80,
            command=self._browse_config
        ).grid(row=0, column=2, padx=5, pady=5)

        # 颜色配置行
        row = 1

        # 背景颜色
        ctk.CTkLabel(config_frame, text="背景颜色:").grid(row=row, column=0, padx=5, pady=5, sticky="e")
        color_frame = ctk.CTkFrame(config_frame, fg_color="transparent")
        color_frame.grid(row=row, column=1, padx=5, pady=5, sticky="w")

        self.bg_color_btn = ctk.CTkButton(
            color_frame,
            text="",
            width=30,
            height=25,
            fg_color=self.bg_color.get(),
            command=lambda: self._choose_color("bg")
        )
        self.bg_color_btn.grid(row=0, column=0, padx=2)

        self.bg_color_label = ctk.CTkLabel(color_frame, text=self.bg_color.get(), width=100)
        self.bg_color_label.grid(row=0, column=1, padx=5)

        row += 1

        # 文字颜色
        ctk.CTkLabel(config_frame, text="文字颜色:").grid(row=row, column=0, padx=5, pady=5, sticky="e")
        text_color_frame = ctk.CTkFrame(config_frame, fg_color="transparent")
        text_color_frame.grid(row=row, column=1, padx=5, pady=5, sticky="w")

        self.text_color_btn = ctk.CTkButton(
            text_color_frame,
            text="",
            width=30,
            height=25,
            fg_color=self.text_color.get(),
            command=lambda: self._choose_color("text")
        )
        self.text_color_btn.grid(row=0, column=0, padx=2)

        self.text_color_label = ctk.CTkLabel(text_color_frame, text=self.text_color.get(), width=100)
        self.text_color_label.grid(row=0, column=1, padx=5)

        row += 1

        # 围边颜色
        ctk.CTkLabel(config_frame, text="围边颜色:").grid(row=row, column=0, padx=5, pady=5, sticky="e")
        border_color_frame = ctk.CTkFrame(config_frame, fg_color="transparent")
        border_color_frame.grid(row=row, column=1, padx=5, pady=5, sticky="w")

        self.border_color_btn = ctk.CTkButton(
            border_color_frame,
            text="",
            width=30,
            height=25,
            fg_color=self.border_color.get(),
            command=lambda: self._choose_color("border")
        )
        self.border_color_btn.grid(row=0, column=0, padx=2)

        self.border_color_label = ctk.CTkLabel(border_color_frame, text=self.border_color.get(), width=100)
        self.border_color_label.grid(row=0, column=1, padx=5)

        row += 1

        # 围边宽度和字体大小
        ctk.CTkLabel(config_frame, text="围边宽度 (px):").grid(row=row, column=0, padx=5, pady=5, sticky="e")
        self.border_width_slider = ctk.CTkSlider(
            config_frame,
            from_=0,
            to=100,
            number_of_steps=100,
            command=self._on_param_change
        )
        self.border_width_slider.set(self.border_width.get())
        self.border_width_slider.grid(row=row, column=1, padx=5, pady=5, sticky="w")

        self.border_width_value = ctk.CTkLabel(config_frame, text=str(self.border_width.get()), width=40)
        self.border_width_value.grid(row=row, column=2, padx=5, pady=5, sticky="w")

        row += 1

        ctk.CTkLabel(config_frame, text="字体大小 (px):").grid(row=row, column=0, padx=5, pady=5, sticky="e")
        self.font_size_slider = ctk.CTkSlider(
            config_frame,
            from_=12,
            to=120,
            number_of_steps=108,
            command=self._on_param_change
        )
        self.font_size_slider.set(self.font_size.get())
        self.font_size_slider.grid(row=row, column=1, padx=5, pady=5, sticky="w")

        self.font_size_value = ctk.CTkLabel(config_frame, text=str(self.font_size.get()), width=40)
        self.font_size_value.grid(row=row, column=2, padx=5, pady=5, sticky="w")

    def _create_content_area(self):
        """创建内容区（预览 + 店铺列表）"""
        content_frame = ctk.CTkFrame(self)
        content_frame.grid(row=1, column=0, sticky="nsew", padx=10, pady=10)
        content_frame.grid_columnconfigure(0, weight=1)
        content_frame.grid_columnconfigure(1, weight=1)
        content_frame.grid_rowconfigure(0, weight=1)

        # 左侧预览区
        self._create_preview_panel(content_frame)

        # 右侧店铺列表
        self._create_shop_list_panel(content_frame)

    def _create_preview_panel(self, parent):
        """创建预览面板"""
        preview_frame = ctk.CTkFrame(parent)
        preview_frame.grid(row=0, column=0, sticky="nsew", padx=5, pady=5)
        preview_frame.grid_rowconfigure(1, weight=1)
        preview_frame.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            preview_frame,
            text="预览效果",
            font=ctk.CTkFont(size=14, weight="bold")
        ).grid(row=0, column=0, pady=10)

        # 预览图片标签
        self.preview_label = ctk.CTkLabel(preview_frame, text="暂无预览", width=320, height=457)
        self.preview_label.grid(row=1, column=0, pady=10)

        # 刷新预览按钮
        ctk.CTkButton(
            preview_frame,
            text="刷新预览",
            command=self._update_preview
        ).grid(row=2, column=0, pady=10)

    def _create_shop_list_panel(self, parent):
        """创建店铺列表面板"""
        shop_frame = ctk.CTkFrame(parent)
        shop_frame.grid(row=0, column=1, sticky="nsew", padx=5, pady=5)
        shop_frame.grid_rowconfigure(1, weight=1)
        shop_frame.grid_columnconfigure(0, weight=1)

        # 标题和全选
        header_frame = ctk.CTkFrame(shop_frame, fg_color="transparent")
        header_frame.grid(row=0, column=0, pady=10)

        ctk.CTkLabel(
            header_frame,
            text="店铺列表",
            font=ctk.CTkFont(size=14, weight="bold")
        ).pack(side="left", padx=10)

        self.select_all_var = ctk.BooleanVar(value=True)
        self.chk_select_all = ctk.CTkCheckBox(
            header_frame,
            text="全选",
            variable=self.select_all_var,
            command=self._toggle_select_all
        )
        self.chk_select_all.pack(side="right", padx=10)

        # 店铺列表滚动区域
        list_container = ctk.CTkScrollableFrame(shop_frame)
        list_container.grid(row=1, column=0, sticky="nsew", padx=5, pady=5)

        self.shop_checkboxes = []
        self.shop_vars = []

    def _create_status_bar(self):
        """创建状态栏"""
        status_frame = ctk.CTkFrame(self)
        status_frame.grid(row=2, column=0, sticky="ew", padx=10, pady=10)

        # 进度条
        self.progress_bar = ctk.CTkProgressBar(status_frame, mode="determinate")
        self.progress_bar.pack(fill="x", padx=10, pady=5)
        self.progress_bar.set(0)

        # 状态标签
        status_info_frame = ctk.CTkFrame(status_frame, fg_color="transparent")
        status_info_frame.pack(fill="x", padx=10, pady=5)

        self.status_label = ctk.CTkLabel(status_info_frame, text="就绪")
        self.status_label.pack(side="left", padx=10)

        self.count_label = ctk.CTkLabel(status_info_frame, text="共 0 家店铺")
        self.count_label.pack(side="right", padx=10)

        # 生成按钮
        self.generate_btn = ctk.CTkButton(
            status_frame,
            text="🚀 开始批量生成",
            height=40,
            font=ctk.CTkFont(size=16, weight="bold"),
            fg_color="#28a745",
            hover_color="#218838",
            command=self._start_generation
        )
        self.generate_btn.pack(fill="x", padx=20, pady=10)

    def _browse_config(self):
        """浏览配置文件"""
        file_path = filedialog.askopenfilename(
            title="选择 shopConfig.json",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )
        if file_path:
            self.config_path = file_path
            self.config_entry.delete(0, "end")
            self.config_entry.insert(0, file_path)
            self._load_shops()

    def _load_shops(self):
        """加载店铺列表"""
        try:
            self.shops = load_shop_config(self.config_path)

            # 清空现有复选框
            for widget in self.winfo_children():
                if isinstance(widget, ctk.CTkScrollableFrame):
                    for cb in widget.winfo_children():
                        cb.destroy()

            # 重新创建复选框
            list_container = None
            for widget in self.master.winfo_children():
                if isinstance(widget, ctk.CTkFrame):
                    for child in widget.winfo_children():
                        if isinstance(child, ctk.CTkScrollableFrame):
                            list_container = child
                            break

            if list_container is None:
                # 查找店铺列表容器
                for widget in self.winfo_children():
                    if isinstance(widget, ctk.CTkFrame):
                        for child in widget.winfo_children():
                            if isinstance(child, ctk.CTkScrollableFrame):
                                list_container = child
                                break

            # 直接在当前 frame 中查找 scrollable frame
            list_container = None
            for child in self.winfo_children():
                if isinstance(child, ctk.CTkFrame):
                    for grandchild in child.winfo_children():
                        if isinstance(grandchild, ctk.CTkScrollableFrame):
                            list_container = grandchild
                            break

            if list_container is None:
                return

            # 清空
            for widget in list_container.winfo_children():
                widget.destroy()

            self.shop_checkboxes = []
            self.shop_vars = []

            for i, shop in enumerate(self.shops):
                var = ctk.BooleanVar(value=True)
                self.shop_vars.append(var)

                chk = ctk.CTkCheckBox(
                    list_container,
                    text=f"{shop.get('shopName', 'Unknown')} ({shop.get('shopId', '?')})",
                    variable=var
                )
                chk.pack(anchor="w", pady=2)
                self.shop_checkboxes.append(chk)

            self.count_label.configure(text=f"共 {len(self.shops)} 家店铺")
            self.status_label.configure(text="店铺加载成功")
            self._update_preview()

        except Exception as e:
            messagebox.showerror("错误", f"加载配置文件失败:\n{e}")
            self.status_label.configure(text="加载失败")

    def _toggle_select_all(self):
        """全选/取消全选"""
        for var in self.shop_vars:
            var.set(self.select_all_var.get())

    def _choose_color(self, color_type: str):
        """选择颜色"""
        from tkinter import colorchooser

        if color_type == "bg":
            current = self.bg_color.get()
        elif color_type == "text":
            current = self.text_color.get()
        else:
            current = self.border_color.get()

        color = colorchooser.askcolor(color=current)[1]
        if color:
            if color_type == "bg":
                self.bg_color.set(color)
                self.bg_color_btn.configure(fg_color=color)
                self.bg_color_label.configure(text=color)
            elif color_type == "text":
                self.text_color.set(color)
                self.text_color_btn.configure(fg_color=color)
                self.text_color_label.configure(text=color)
            else:
                self.border_color.set(color)
                self.border_color_btn.configure(fg_color=color)
                self.border_color_label.configure(text=color)

            self._update_preview()

    def _on_param_change(self, value):
        """参数变化时更新显示"""
        self.border_width_value.configure(text=str(int(self.border_width_slider.get())))
        self.font_size_value.configure(text=str(int(self.font_size_slider.get())))
        self._update_preview()

    def _update_preview(self):
        """更新预览图片"""
        if not self.shops:
            return

        # 获取第一个选中的店铺
        preview_text = self.shops[0].get("shopName", "预览")
        for i, var in enumerate(self.shop_vars):
            if var.get():
                preview_text = self.shops[i].get("shopName", "预览")
                break

        try:
            # 生成预览图片
            img = generate_preview_image(
                text=preview_text,
                bg_color=self.bg_color.get(),
                text_color=self.text_color.get(),
                border_color=self.border_color.get(),
                border_width=int(self.border_width_slider.get()),
                font_size=int(self.font_size_slider.get())
            )

            # 缩放到适合显示的大小
            img.thumbnail((320, 457))

            # 转换为 tkinter 可用格式
            photo = ImageTk.PhotoImage(img)
            self.preview_image_ref = photo  # 保持引用

            self.preview_label.configure(image=photo, text="")

        except Exception as e:
            self.preview_label.configure(text=f"预览失败:\n{e}")

    def _start_generation(self):
        """开始批量生成"""
        if not self.config_path:
            messagebox.showwarning("警告", "请先选择配置文件")
            return

        # 获取选中的店铺
        selected_shops = [
            self.shops[i] for i, var in enumerate(self.shop_vars) if var.get()
        ]

        if not selected_shops:
            messagebox.showwarning("警告", "请至少选择一个店铺")
            return

        # 确定输出目录
        output_dir = Path(self.config_path).parent / "image"

        # 禁用生成按钮
        self.generate_btn.configure(state="disabled", text="生成中...")

        # 进度回调
        def on_progress(current, total, shop_name, success, message):
            progress = current / total
            self.progress_bar.set(progress)
            if success:
                self.status_label.configure(text=f"已生成：{current}/{total} - {shop_name}")
            else:
                self.status_label.configure(text=f"生成失败：{shop_name} - {message}")
            self.update()

        try:
            # 执行批量生成
            success_count, fail_count, results = generate_batch(
                shop_config=selected_shops,
                output_dir=str(output_dir),
                bg_color=self.bg_color.get(),
                text_color=self.text_color.get(),
                border_color=self.border_color.get(),
                border_width=int(self.border_width_slider.get()),
                font_size=int(self.font_size_slider.get()),
                progress_callback=on_progress
            )

            # 完成提示
            msg = f"生成完成!\n\n成功：{success_count} 张\n失败：{fail_count} 张\n\n输出目录:\n{output_dir}"
            messagebox.showinfo("完成", msg)
            self.status_label.configure(text=f"完成！成功：{success_count}, 失败：{fail_count}")

        except Exception as e:
            messagebox.showerror("错误", f"生成失败:\n{e}")
            self.status_label.configure(text="生成失败")

        finally:
            self.generate_btn.configure(state="normal", text="🚀 开始批量生成")
