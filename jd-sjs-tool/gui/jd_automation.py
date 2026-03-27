#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
京东商家自动化 GUI 面板
"""

import customtkinter as ctk
from tkinter import filedialog, messagebox
from pathlib import Path
import json
import threading
from datetime import datetime

from core.jd_bot import JDAutomator


class JDAutomationPanel(ctk.CTkFrame):
    """京东商家自动化面板"""

    def __init__(self, master, root_dir: Path):
        super().__init__(master)

        self.root_dir = root_dir
        self.automator = None
        self.is_running = False
        self.stop_requested = False

        # 配置项
        self.username = ctk.StringVar(value="陆泽科技")
        self.password = ctk.StringVar(value="bA6#aA1$pG2%")
        self.access_key_id = ctk.StringVar(value="DC2A7D48BBAF83143873C80869FDE38B")
        self.access_key_secret = ctk.StringVar(value="02DB4A15CEDF23B8CE32E03EF06E0A73")
        self.operation = ctk.StringVar(value="check_orderId")

        # Edge 浏览器路径
        self.edge_path = ctk.StringVar(value=r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe")

        self._create_widgets()

    def _create_widgets(self):
        """创建界面组件"""
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        # 登录配置区
        self._create_login_panel()

        # 操作选择区
        self._create_operation_panel()

        # 日志输出区
        self._create_log_panel()

        # 底部控制栏
        self._create_control_panel()

    def _create_login_panel(self):
        """创建登录配置面板"""
        login_frame = ctk.CTkFrame(self)
        login_frame.grid(row=0, column=0, sticky="ew", padx=10, pady=10)
        login_frame.grid_columnconfigure(1, weight=1)

        # 标题
        ctk.CTkLabel(
            login_frame,
            text="登录配置",
            font=ctk.CTkFont(size=14, weight="bold")
        ).grid(row=0, column=0, columnspan=3, pady=10)

        # 账号
        ctk.CTkLabel(login_frame, text="账号:").grid(row=1, column=0, padx=10, pady=5, sticky="e")
        ctk.CTkEntry(
            login_frame,
            textvariable=self.username,
            width=300
        ).grid(row=1, column=1, padx=10, pady=5, sticky="w")

        # 密码
        ctk.CTkLabel(login_frame, text="密码:").grid(row=2, column=0, padx=10, pady=5, sticky="e")
        ctk.CTkEntry(
            login_frame,
            textvariable=self.password,
            show="*",
            width=300
        ).grid(row=2, column=1, padx=10, pady=5, sticky="w")

        # AK/SK 折叠区域（简化显示）
        self.show_ak_var = ctk.BooleanVar(value=False)
        self.chk_show_ak = ctk.CTkCheckBox(
            login_frame,
            text="显示 AK/SK 配置",
            variable=self.show_ak_var,
            command=self._toggle_ak_display
        )
        self.chk_show_ak.grid(row=3, column=0, padx=10, pady=5, sticky="e")

        # AK/SK 输入框（默认隐藏）
        self.ak_frame = ctk.CTkFrame(login_frame, fg_color="transparent")
        self.ak_frame.grid(row=4, column=0, columnspan=3, sticky="ew", padx=10, pady=5)
        self.ak_frame.grid_columnconfigure(1, weight=1)
        self.ak_frame.grid_remove()  # 初始隐藏

        ctk.CTkLabel(self.ak_frame, text="Access Key ID:").grid(row=0, column=0, padx=5, pady=2, sticky="e")
        ctk.CTkEntry(
            self.ak_frame,
            textvariable=self.access_key_id,
            width=400
        ).grid(row=0, column=1, padx=5, pady=2, sticky="w")

        ctk.CTkLabel(self.ak_frame, text="Access Key Secret:").grid(row=1, column=0, padx=5, pady=2, sticky="e")
        ctk.CTkEntry(
            self.ak_frame,
            textvariable=self.access_key_secret,
            show="*",
            width=400
        ).grid(row=1, column=1, padx=5, pady=2, sticky="w")

        # Edge 路径
        ctk.CTkLabel(login_frame, text="Edge 路径:").grid(row=5, column=0, padx=10, pady=5, sticky="e")

        edge_frame = ctk.CTkFrame(login_frame, fg_color="transparent")
        edge_frame.grid(row=5, column=1, padx=10, pady=5, sticky="w")
        edge_frame.grid_columnconfigure(0, weight=1)

        ctk.CTkEntry(
            edge_frame,
            textvariable=self.edge_path,
            width=400
        ).grid(row=0, column=0, padx=5, pady=5, sticky="w")

        ctk.CTkButton(
            edge_frame,
            text="浏览...",
            width=60,
            command=self._browse_edge
        ).grid(row=0, column=1, padx=5, pady=5)

        # 记住登录信息
        self.remember_login_var = ctk.BooleanVar(value=True)
        ctk.CTkCheckBox(
            login_frame,
            text="记住登录信息",
            variable=self.remember_login_var
        ).grid(row=6, column=0, columnspan=3, padx=10, pady=10)

    def _create_operation_panel(self):
        """创建操作选择面板"""
        op_frame = ctk.CTkFrame(self)
        op_frame.grid(row=1, column=0, sticky="ew", padx=10, pady=10)

        # 标题
        ctk.CTkLabel(
            op_frame,
            text="操作模式",
            font=ctk.CTkFont(size=14, weight="bold")
        ).pack(pady=5)

        # 操作选项
        operations = [
            ("check_orderId", "店铺订单预审核", "查询店铺订单，获取订单 ID"),
            ("create_module", "新建模板", "为店铺创建新的定制模板"),
            ("new_module", "新建模块", "在模板中添加新模块"),
            ("delete_fail_module", "删除失败模块重新打包", "删除打包失败的模块并重新创建"),
            ("edit_old_module", "编辑旧模块", "更新已有模块的 AK/SK 等信息"),
            ("delete_module", "删除指定模块", "删除指定的模块"),
            ("review_module", "提审模块", "提交模块审核"),
        ]

        for op_id, op_name, op_desc in operations:
            btn = ctk.CTkButton(
                op_frame,
                text=f"{op_name}",
                height=35,
                anchor="w",
                command=lambda oid=op_id: self._select_operation(oid),
                fg_color="#2E2E2E" if self.operation.get() != op_id else "#1E90FF"
            )
            btn.pack(fill="x", padx=10, pady=2)

            # 描述标签
            ctk.CTkLabel(
                op_frame,
                text=f"  → {op_desc}",
                font=ctk.CTkFont(size=11),
                text_color="gray"
            ).pack(anchor="w", padx=28, pady=(0, 5))

    def _create_log_panel(self):
        """创建日志输出面板"""
        log_frame = ctk.CTkFrame(self)
        log_frame.grid(row=2, column=0, sticky="nsew", padx=10, pady=10)
        log_frame.grid_columnconfigure(0, weight=1)
        log_frame.grid_rowconfigure(0, weight=1)

        # 标题
        header_frame = ctk.CTkFrame(log_frame, fg_color="transparent")
        header_frame.grid(row=0, column=0, sticky="ew", pady=5)

        ctk.CTkLabel(
            header_frame,
            text="执行日志",
            font=ctk.CTkFont(size=14, weight="bold")
        ).pack(side="left", padx=10)

        ctk.CTkButton(
            header_frame,
            text="清空日志",
            width=80,
            height=25,
            command=self._clear_log
        ).pack(side="right", padx=10)

        # 日志文本框
        self.log_text = ctk.CTkTextbox(log_frame, wrap="word", state="disabled")
        self.log_text.grid(row=1, column=0, sticky="nsew", padx=5, pady=5)

        # 配置标签颜色
        self.log_text.tag_config("info", foreground="white")
        self.log_text.tag_config("success", foreground="#28a745")
        self.log_text.tag_config("error", foreground="#dc3545")
        self.log_text.tag_config("warning", foreground="#ffc107")

    def _create_control_panel(self):
        """创建底部控制栏"""
        control_frame = ctk.CTkFrame(self)
        control_frame.grid(row=3, column=0, sticky="ew", padx=10, pady=10)

        # 配置文件选择
        config_frame = ctk.CTkFrame(control_frame, fg_color="transparent")
        config_frame.pack(fill="x", padx=10, pady=5)

        ctk.CTkLabel(config_frame, text="配置文件:").pack(side="left", padx=5)

        self.config_path = self.root_dir / "sjsZp" / "shopConfig.json"
        self.config_entry = ctk.CTkEntry(config_frame, width=500)
        self.config_entry.insert(0, str(self.config_path))
        self.config_entry.pack(side="left", padx=5)

        ctk.CTkButton(
            config_frame,
            text="浏览...",
            width=60,
            command=self._browse_config
        ).pack(side="left", padx=5)

        # 控制按钮
        btn_frame = ctk.CTkFrame(control_frame, fg_color="transparent")
        btn_frame.pack(fill="x", padx=10, pady=10)

        self.start_btn = ctk.CTkButton(
            btn_frame,
            text="▶ 开始执行",
            height=40,
            font=ctk.CTkFont(size=16, weight="bold"),
            fg_color="#28a745",
            hover_color="#218838",
            command=self._start_execution
        )
        self.start_btn.pack(side="left", padx=20)

        self.stop_btn = ctk.CTkButton(
            btn_frame,
            text="⏹ 停止",
            height=40,
            font=ctk.CTkFont(size=16, weight="bold"),
            fg_color="#dc3545",
            hover_color="#c82333",
            state="disabled",
            command=self._stop_execution
        )
        self.stop_btn.pack(side="left", padx=20)

        # 状态显示
        self.status_label = ctk.CTkLabel(btn_frame, text="就绪", font=ctk.CTkFont(size=14))
        self.status_label.pack(side="right", padx=20)

    def _toggle_ak_display(self):
        """切换 AK/SK 显示"""
        if self.show_ak_var.get():
            self.ak_frame.grid()
        else:
            self.ak_frame.grid_remove()

    def _browse_edge(self):
        """浏览 Edge 浏览器路径"""
        file_path = filedialog.askopenfilename(
            title="选择 Edge 浏览器",
            filetypes=[("EXE files", "*.exe"), ("All files", "*.*")],
            initialdir=r"C:\Program Files"
        )
        if file_path:
            self.edge_path.set(file_path)

    def _browse_config(self):
        """浏览配置文件"""
        file_path = filedialog.askopenfilename(
            title="选择 shopConfig.json",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )
        if file_path:
            self.config_entry.delete(0, "end")
            self.config_entry.insert(0, file_path)

    def _select_operation(self, op_id: str):
        """选择操作模式"""
        self.operation.set(op_id)
        self.log(f"选择操作模式：{op_id}")

    def _log_message(self, message: str, level: str = "info"):
        """添加日志消息"""
        self.log_text.configure(state="normal")
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.log_text.insert("end", f"[{timestamp}] {message}\n", level)
        self.log_text.see("end")
        self.log_text.configure(state="disabled")

    def log(self, message: str):
        """日志输出（供 JDAutomator 调用）"""
        self.after(0, lambda: self._log_message(message))

    def _clear_log(self):
        """清空日志"""
        self.log_text.configure(state="normal")
        self.log_text.delete("1.0", "end")
        self.log_text.configure(state="disabled")

    def _start_execution(self):
        """开始执行"""
        if self.is_running:
            messagebox.showwarning("警告", "已有任务正在运行")
            return

        # 验证配置
        if not self.username.get() or not self.password.get():
            messagebox.showerror("错误", "请填写账号和密码")
            return

        # 获取配置文件路径
        config_path = self.config_entry.get()
        if not Path(config_path).exists():
            messagebox.showerror("错误", f"配置文件不存在:\n{config_path}")
            return

        # 更新 UI 状态
        self.is_running = True
        self.stop_requested = False
        self.start_btn.configure(state="disabled", text="执行中...")
        self.stop_btn.configure(state="normal")
        self.status_label.configure(text="正在启动浏览器...")

        # 在新线程中执行
        thread = threading.Thread(
            target=self._run_automation,
            args=(config_path,),
            daemon=True
        )
        thread.start()

    def _run_automation(self, config_path: str):
        """运行自动化任务（在后台线程）"""
        try:
            # 创建自动化器
            self.automator = JDAutomator(
                root_dir=str(self.root_dir),
                username=self.username.get(),
                password=self.password.get(),
                access_key_id=self.access_key_id.get(),
                access_key_secret=self.access_key_secret.get(),
                log_callback=self.log,
                edge_path=self.edge_path.get()
            )

            self.log("正在启动浏览器...")
            if not self.automator.start_browser():
                self.after(0, lambda: self._on_execution_complete("浏览器启动失败"))
                return

            self.log("正在登录...")
            if not self.automator.login(timeout=120):
                self.after(0, lambda: self._on_execution_complete("登录失败"))
                return

            self.log(f"开始执行：{self.operation.get()}")
            result = self.automator.execute_operation(self.operation.get(), config_path)

            if result.get("success"):
                self.after(0, lambda: self._on_execution_complete("执行成功", "success"))
            else:
                error_msg = result.get("error", "未知错误")
                self.after(0, lambda: self._on_execution_complete(f"执行失败：{error_msg}", "error"))

        except Exception as e:
            self.log(f"执行异常：{e}")
            self.after(0, lambda: self._on_execution_complete(f"异常：{e}", "error"))

    def _on_execution_complete(self, message: str, level: str = "info"):
        """执行完成回调"""
        self.is_running = False
        self.start_btn.configure(state="normal", text="▶ 开始执行")
        self.stop_btn.configure(state="disabled")
        self.status_label.configure(text=message)

        if level == "success":
            self._log_message(message, "success")
            messagebox.showinfo("完成", message)
        elif level == "error":
            self._log_message(message, "error")
            messagebox.showerror("错误", message)
        else:
            messagebox.showinfo("完成", message)

    def _stop_execution(self):
        """停止执行"""
        if self.automator:
            self.automator.stop()
            self.automator.close_browser()

        self.is_running = False
        self.start_btn.configure(state="normal", text="▶ 开始执行")
        self.stop_btn.configure(state="disabled")
        self.status_label.configure(text="已停止")
        self.log("用户取消执行")
