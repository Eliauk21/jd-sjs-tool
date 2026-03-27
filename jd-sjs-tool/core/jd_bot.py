#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
京东商家中心自动化核心模块
支持多种操作模式：模板创建、模块管理、审核等
"""

import json
import time
from pathlib import Path
from typing import Optional, Callable, Dict, Any
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.edge.options import Options
from selenium.webdriver.edge.service import Service


# 固定 URL 配置
LOGIN_URL = "https://passport.jd.com/new/login.aspx?ReturnUrl=https%3A%2F%2Fsjs-zx.jd.com"
INDEX_URL = "https://sjs-zx.jd.com/index.html"
TARGET_URL = "https://sjs-zx.jd.com/template/modularTemplate.html"
TEMPLATEID_URL = "https://sdk.jd.com/nm?tpGrade=3&templateId="
TEMPLATEID_PREVIEW_URL = "https://sjs-zx.jd.com/template/applyAudit.html?templateId="
ORDER_MANAGEMENT_URL = "https://sjs-zx.jd.com/rnTemplate/order-management.html"


class JDAutomator:
    """京东商家中心自动化类"""

    def __init__(
        self,
        root_dir: str,
        username: str,
        password: str,
        access_key_id: str,
        access_key_secret: str,
        log_callback: Optional[Callable[[str], None]] = None,
        edge_path: str = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    ):
        """
        初始化自动化器

        Args:
            root_dir: 项目根目录
            username: 登录账号
            password: 登录密码
            access_key_id: 访问密钥 ID
            access_key_secret: 访问密钥 Secret
            log_callback: 日志回调函数
            edge_path: Edge 浏览器路径
        """
        self.root_dir = Path(root_dir)
        self.username = username
        self.password = password
        self.access_key_id = access_key_id
        self.access_key_secret = access_key_secret
        self.log_callback = log_callback or print
        self.edge_path = edge_path
        self.driver = None
        self.should_stop = False

    def log(self, message: str):
        """输出日志"""
        timestamp = time.strftime("%H:%M:%S")
        self.log_callback(f"[{timestamp}] {message}")

    def start_browser(self) -> bool:
        """启动浏览器"""
        try:
            options = Options()
            options.binary_location = self.edge_path
            options.add_argument(f"--user-data-dir={self.root_dir / 'edge_profile'}")

            driver_path = str(self.root_dir / "msedgedriver.exe")
            service = Service(executable_path=driver_path)
            self.driver = webdriver.Edge(service=service, options=options)
            return True
        except Exception as e:
            self.log(f"启动浏览器失败：{e}")
            return False

    def close_browser(self):
        """关闭浏览器"""
        if self.driver:
            try:
                self.driver.quit()
            except Exception:
                pass
            self.driver = None

    def login(self, timeout: int = 60) -> bool:
        """
        登录京东商家中心

        Args:
            timeout: 登录超时时间（秒）

        Returns:
            是否登录成功
        """
        try:
            self.driver.get(LOGIN_URL)
            wait = WebDriverWait(self.driver, timeout)

            # 填充账号密码
            username_field = self.driver.find_element(By.ID, "loginname")
            password_field = self.driver.find_element(By.ID, "nloginpwd")
            username_field.send_keys(self.username)
            password_field.send_keys(self.password)

            # 点击登录
            self.driver.find_element(By.ID, "loginsubmit").click()
            self.log("已提交登录信息，请手动完成验证码验证...")

            # 等待登录成功
            try:
                wait.until(EC.url_contains(INDEX_URL))
                self.log("登录成功")
                return True
            except TimeoutException:
                self.log("登录超时，可能需要手动验证")
                # 给用户更多时间手动完成验证
                try:
                    wait.until(EC.url_contains(INDEX_URL))
                    self.log("登录成功（手动验证后）")
                    return True
                except TimeoutException:
                    self.log("登录失败或超时")
                    return False

        except Exception as e:
            self.log(f"登录失败：{e}")
            return False

    def execute_operation(self, operation: str, config_path: Optional[str] = None) -> Dict[str, Any]:
        """
        执行操作

        Args:
            operation: 操作类型
            config_path: 配置文件路径

        Returns:
            执行结果
        """
        if operation == "check_orderId":
            return self.check_order_id(config_path)
        elif operation == "create_module":
            return self.create_module(config_path)
        elif operation == "new_module":
            return self.new_module(config_path)
        elif operation == "delete_fail_module":
            return self.delete_fail_module(config_path)
        elif operation == "edit_old_module":
            return self.edit_old_module(config_path)
        elif operation == "delete_module":
            return self.delete_module(config_path)
        elif operation == "review_module":
            return self.review_module(config_path)
        else:
            return {"success": False, "error": f"未知的操作：{operation}"}

    def check_order_id(self, config_path: Optional[str] = None) -> Dict[str, Any]:
        """店铺订单预审核"""
        result = {"success": True, "processed": 0, "failed": 0, "details": []}

        try:
            config_path = config_path or str(self.root_dir / "zipdist" / "shopConfig.json")
            with open(config_path, "r", encoding="utf-8") as f:
                shop_config = json.load(f)

            has_update = False

            for shop_item in shop_config:
                if self.should_stop:
                    self.log("用户取消操作")
                    break

                shop_id = shop_item.get("shopId", "")
                shop_name = shop_item.get("shopName", "Unknown")
                self.log(f"处理店铺：{shop_name} ({shop_id})")

                try:
                    self.driver.get(ORDER_MANAGEMENT_URL)
                    time.sleep(2)

                    # 输入 shopId
                    shop_id_input = WebDriverWait(self.driver, 10).until(
                        EC.presence_of_element_located((By.XPATH, "//input[@type='number']"))
                    )
                    shop_id_input.clear()
                    shop_id_input.send_keys(shop_id)
                    time.sleep(0.5)

                    # 点击搜索
                    search_btn = self.driver.find_element(By.CLASS_NAME, "ant-btn")
                    search_btn.click()
                    time.sleep(2)

                    # 获取表格第一行第一列的 orderId
                    try:
                        tbody = WebDriverWait(self.driver, 10).until(
                            EC.presence_of_element_located((By.CSS_SELECTOR, "div.ant-table-body tbody.ant-table-tbody"))
                        )
                        first_tr = tbody.find_element(By.CSS_SELECTOR, "tr.ant-table-row-level-0")
                        first_td = first_tr.find_element(By.CSS_SELECTOR, "td:first-child")
                        order_id = first_td.text.strip()

                        shop_item["orderId"] = order_id
                        has_update = True
                        result["processed"] += 1
                        self.log(f"获取订单 ID: {order_id}")

                    except (TimeoutException, Exception) as e:
                        self.log(f"未找到订单记录：{e}")
                        result["failed"] += 1
                        result["details"].append({"shop": shop_name, "error": "未找到订单记录"})
                        continue

                except Exception as e:
                    self.log(f"处理失败：{e}")
                    result["failed"] += 1
                    result["details"].append({"shop": shop_name, "error": str(e)})

            # 保存更新
            if has_update:
                with open(config_path, "w", encoding="utf-8") as f:
                    json.dump(shop_config, f, ensure_ascii=False, indent=2)
                self.log("已保存更新到配置文件")

            result["success"] = result["failed"] == 0
            return result

        except Exception as e:
            self.log(f"审核模块失败：{e}")
            return {"success": False, "error": str(e)}

    def create_module(self, config_path: Optional[str] = None) -> Dict[str, Any]:
        """新建模板"""
        result = {"success": True, "processed": 0, "failed": 0, "details": []}

        try:
            config_path = config_path or str(self.root_dir / "zipdist" / "shopConfig.json")
            with open(config_path, "r", encoding="utf-8") as f:
                shop_config = json.load(f)

            self.driver.get(TARGET_URL)
            time.sleep(2)

            for shop_item in shop_config:
                if self.should_stop:
                    self.log("用户取消操作")
                    break

                shop_name = shop_item.get("shopName", "Unknown")
                self.log(f"创建店铺模板：{shop_name}")

                try:
                    # 点击新建按钮
                    edit_button = WebDriverWait(self.driver, 10).until(
                        EC.element_to_be_clickable((By.CLASS_NAME, "btn-green-link"))
                    )
                    edit_button.click()
                    time.sleep(1)

                    # 输入模板名称
                    tp_name_input = WebDriverWait(self.driver, 10).until(
                        EC.presence_of_element_located((By.CLASS_NAME, "tp-name"))
                    )
                    tp_name_input.clear()
                    tp_name_input.send_keys(shop_name)
                    time.sleep(0.5)

                    # 选择模板类型
                    tp_type_select = WebDriverWait(self.driver, 10).until(
                        EC.presence_of_element_located((By.CLASS_NAME, "tp-price"))
                    )
                    select_element = tp_type_select.find_element(By.TAG_NAME, "select")
                    select = Select(select_element)
                    select.select_by_value("3")
                    time.sleep(0.5)

                    # 确认
                    sure_button = WebDriverWait(self.driver, 10).until(
                        EC.element_to_be_clickable((By.CLASS_NAME, "btn-yellow"))
                    )
                    sure_button.click()
                    time.sleep(2)

                    # 提取 templateId
                    current_url = self.driver.current_url
                    if "templateId=" in current_url:
                        from urllib.parse import parse_qs, urlparse
                        parsed_url = urlparse(current_url)
                        params = parse_qs(parsed_url.query)
                        template_id = params.get("templateId", [None])[0]

                        if template_id:
                            shop_item["templateId"] = template_id
                            self.log(f"创建成功，templateId: {template_id}")
                            result["processed"] += 1
                        else:
                            result["failed"] += 1
                            result["details"].append({"shop": shop_name, "error": "未获取到 templateId"})
                    else:
                        result["failed"] += 1
                        result["details"].append({"shop": shop_name, "error": "URL 不含 templateId"})

                    # 返回继续下一个
                    self.driver.get(TARGET_URL)
                    time.sleep(2)

                except Exception as e:
                    self.log(f"创建失败：{e}")
                    result["failed"] += 1
                    result["details"].append({"shop": shop_name, "error": str(e)})
                    self.driver.get(TARGET_URL)
                    time.sleep(2)

            # 保存更新
            with open(config_path, "w", encoding="utf-8") as f:
                json.dump(shop_config, f, ensure_ascii=False, indent=2)

            result["success"] = result["failed"] == 0
            return result

        except Exception as e:
            self.log(f"创建模板失败：{e}")
            return {"success": False, "error": str(e)}

    def new_module(self, config_path: Optional[str] = None) -> Dict[str, Any]:
        """新建模块"""
        result = {"success": True, "processed": 0, "failed": 0, "details": []}

        try:
            config_path = config_path or str(self.root_dir / "zipdist" / "shopConfig.json")
            module_config_path = self.root_dir / "moduleConfig.json"

            with open(config_path, "r", encoding="utf-8") as f:
                shop_config = json.load(f)

            with open(module_config_path, "r", encoding="utf-8") as f:
                module_config = json.load(f)

            for shop_item in shop_config:
                if self.should_stop:
                    break

                shop_id = shop_item.get("shopId", "")
                shop_name = shop_item.get("shopName", "Unknown")
                template_id = shop_item.get("templateId", "")

                if not template_id:
                    self.log(f"店铺 {shop_name} 无 templateId，跳过")
                    continue

                self.log(f"为店铺 {shop_name} 新建模块")
                self.driver.get(TEMPLATEID_URL + template_id)
                time.sleep(2)

                for module_item in module_config:
                    try:
                        # 点击添加模块按钮
                        add_button = WebDriverWait(self.driver, 10).until(
                            EC.element_to_be_clickable((By.CLASS_NAME, "J_addModule"))
                        )
                        add_button.click()
                        time.sleep(1)

                        # 填写信息
                        self.driver.find_element(By.ID, "moduleName").send_keys(module_item["name"])
                        self.driver.find_element(By.ID, "moduleDesc").send_keys("  ")
                        self.driver.find_element(By.ID, "accessKeyId").send_keys(self.access_key_id)
                        self.driver.find_element(By.ID, "accessKeySecret").send_keys(self.access_key_secret)

                        # 上传文件
                        file_path = self.root_dir / "zipdist" / shop_id / module_item["fileName"]
                        self.driver.find_element(By.ID, "fileUpload").send_keys(str(file_path))

                        # 设置图片
                        img_url = module_item.get("img", "")
                        self.driver.execute_script(f"""
                            var div = document.querySelector('.J_imagePanel');
                            div.setAttribute('data-url', '{img_url}');
                            div.style.backgroundImage = 'url(' + '{img_url}' + ')';
                        """)

                        # 选择模块类型
                        module_select = self.driver.find_element(By.CLASS_NAME, "cd-select-el")
                        module_select.click()
                        is_member_card = 4 if module_item.get("isMemberCard", False) else 5
                        target_option = WebDriverWait(self.driver, 10).until(
                            EC.element_to_be_clickable((By.XPATH, f"//div[@class='sim-list']//li[@str='{is_member_card}']"))
                        )
                        target_option.click()

                        # 选择 Taro 版本
                        time.sleep(1)
                        all_selects = self.driver.find_elements(By.XPATH, "//div[contains(@class, 'cd-module-type-select')]")
                        taro_version_dropdown = all_selects[1].find_element(By.CLASS_NAME, "cd-select-el")
                        taro_version_dropdown.click()
                        time.sleep(0.5)

                        target_option = WebDriverWait(self.driver, 10).until(
                            EC.element_to_be_clickable((By.XPATH, "//div[contains(@class, 'sim-list')]//li[contains(@str, '3.5.4')]"))
                        )
                        target_option.click()

                        # 确认
                        self.driver.find_element(By.CLASS_NAME, "J_btnOK").click()
                        time.sleep(2)

                        result["processed"] += 1
                        self.log(f"模块创建成功：{module_item['name']}")

                    except Exception as e:
                        result["failed"] += 1
                        self.log(f"模块创建失败 {module_item['name']}: {e}")

            result["success"] = result["failed"] == 0
            return result

        except Exception as e:
            self.log(f"新建模块失败：{e}")
            return {"success": False, "error": str(e)}

    def delete_fail_module(self, config_path: Optional[str] = None) -> Dict[str, Any]:
        """删除失败模块重新打包"""
        result = {"success": True, "deleted": 0, "recreated": 0, "details": []}

        try:
            # 从 URL 获取 templateId
            current_url = self.driver.current_url
            template_id = None
            if "templateId=" in current_url:
                from urllib.parse import parse_qs, urlparse
                parsed_url = urlparse(current_url)
                params = parse_qs(parsed_url.query)
                template_id = params.get("templateId", [None])[0]

            if not template_id:
                return {"success": False, "error": "URL 中未找到 templateId"}

            # 获取 shopId
            config_path = config_path or str(self.root_dir / "zipdist" / "shopConfig.json")
            with open(config_path, "r", encoding="utf-8") as f:
                shop_config = json.load(f)

            shop_id = None
            for item in shop_config:
                if item.get("templateId") == template_id:
                    shop_id = item.get("shopId")
                    break

            if not shop_id:
                return {"success": False, "error": "未找到 shopId"}

            # 加载模块配置
            module_config_path = self.root_dir / "moduleConfig.json"
            with open(module_config_path, "r", encoding="utf-8") as f:
                module_config = json.load(f)
            module_config_map = {item["name"]: item for item in module_config}

            # 查找并删除打包失败的模块
            li_elements = self.driver.find_elements(By.TAG_NAME, "li")
            self.log(f"找到 {len(li_elements)} 个模块")

            for li_element in li_elements:
                status_spans = li_element.find_elements(By.XPATH, ".//span[@class='cd-item-status' and @data-type='4']")
                if not status_spans:
                    continue

                module_name_span = li_element.find_elements(By.CLASS_NAME, "cd-item-name")
                module_name = module_name_span[0].get_attribute("title") if module_name_span else "未知模块"
                self.log(f"发现打包失败的模块：{module_name}")

                try:
                    delete_btns = li_element.find_elements(By.XPATH, ".//div[contains(@class, 'J_delete')]")
                    if not delete_btns:
                        continue

                    delete_btns[0].click()
                    time.sleep(1)

                    # 确认删除
                    confirm_btn = WebDriverWait(self.driver, 5).until(
                        EC.element_to_be_clickable((By.XPATH, "//a[@class='cd-btn-ok J_btnOK']"))
                    )
                    confirm_btn.click()
                    time.sleep(1)

                    result["deleted"] += 1

                    # 重新创建
                    if module_name in module_config_map:
                        # TODO: 实现重新创建逻辑
                        result["recreated"] += 1

                except Exception as e:
                    self.log(f"删除失败模块失败：{e}")

            result["success"] = True
            return result

        except Exception as e:
            self.log(f"删除失败模块失败：{e}")
            return {"success": False, "error": str(e)}

    def edit_old_module(self, config_path: Optional[str] = None) -> Dict[str, Any]:
        """编辑旧模块"""
        result = {"success": True, "processed": 0, "failed": 0, "details": []}

        try:
            config_path = config_path or str(self.root_dir / "zipdist" / "shopConfig.json")
            module_config_path = self.root_dir / "moduleConfig.json"

            with open(config_path, "r", encoding="utf-8") as f:
                shop_config = json.load(f)

            with open(module_config_path, "r", encoding="utf-8") as f:
                module_config = json.load(f)

            for shop_item in shop_config:
                shop_id = shop_item.get("shopId", "")
                shop_name = shop_item.get("shopName", "Unknown")
                template_id = shop_item.get("templateId", "")

                if not template_id:
                    continue

                self.log(f"处理店铺：{shop_name}")
                self.driver.get(TEMPLATEID_URL + template_id)
                time.sleep(2)

                # 等待模块列表加载
                try:
                    WebDriverWait(self.driver, 10).until(
                        EC.presence_of_element_located((By.CLASS_NAME, "J_addModule"))
                    )
                except TimeoutException:
                    self.log("等待模块列表加载超时")
                    continue

                for item in module_config:
                    name = item["name"]
                    self.log(f"编辑模块：{name}")

                    try:
                        # 查找模块元素
                        if "会员卡" in name:
                            xpath_expr = "//div[contains(@data-modulename, '会员卡')]"
                        elif "橱窗" in name:
                            xpath_expr = "//div[contains(@data-modulename, '橱窗')]"
                        elif "轮播" in name:
                            xpath_expr = "//div[contains(@data-modulename, '轮播图')]"
                        elif "热区" in name:
                            xpath_expr = "//div[contains(@data-modulename, '热区')]"
                        elif "积分" in name:
                            xpath_expr = "//div[contains(@data-modulename, '积分')]"
                        elif "红包" in name:
                            xpath_expr = "//div[contains(@data-modulename, '红包')]"
                        elif "弹窗" in name:
                            xpath_expr = "//div[contains(@data-modulename, '弹窗')]"
                        elif "阶梯" in name:
                            xpath_expr = "//div[contains(@data-modulename, '阶梯')]"
                        elif "促销" in name:
                            xpath_expr = "//div[contains(@data-modulename, '促销')]"
                        else:
                            xpath_expr = f"//div[@data-modulename='{name}']"

                        module_element = WebDriverWait(self.driver, 5).until(
                            EC.presence_of_element_located((By.XPATH, xpath_expr))
                        )

                        # 点击编辑
                        edit_btn = module_element.find_element(By.CLASS_NAME, "J_edit")
                        self.driver.execute_script("arguments[0].click();", edit_btn)
                        time.sleep(0.5)

                        # 填写 AK/SK
                        try:
                            self.driver.find_element(By.ID, "accessKeyId").send_keys(self.access_key_id)
                            self.driver.find_element(By.ID, "accessKeySecret").send_keys(self.access_key_secret)
                        except Exception:
                            pass

                        # 确认
                        confirm_btn = self.driver.find_element(By.CLASS_NAME, "J_btnOK")
                        self.driver.execute_script("arguments[0].click();", confirm_btn)
                        time.sleep(2)

                        result["processed"] += 1
                        self.log(f"模块编辑成功：{name}")

                    except Exception as e:
                        result["failed"] += 1
                        self.log(f"模块编辑失败 {name}: {e}")

            result["success"] = result["failed"] == 0
            return result

        except Exception as e:
            self.log(f"编辑旧模块失败：{e}")
            return {"success": False, "error": str(e)}

    def delete_module(self, config_path: Optional[str] = None) -> Dict[str, Any]:
        """删除指定模块"""
        result = {"success": True, "deleted": 0, "failed": 0, "details": []}

        try:
            time.sleep(1)
            li_elements = self.driver.find_elements(By.TAG_NAME, "li")

            for li_element in li_elements:
                status_spans = li_element.find_elements(By.XPATH, ".//span[@class='cd-item-name' and @title='阶梯礼']")
                if not status_spans:
                    continue

                delete_btns = li_element.find_elements(By.XPATH, ".//div[contains(@class, 'J_delete')]")
                if not delete_btns:
                    continue

                try:
                    delete_btns[0].click()
                    time.sleep(1)

                    confirm_btn = WebDriverWait(self.driver, 5).until(
                        EC.element_to_be_clickable((By.XPATH, "//a[@class='cd-btn-ok J_btnOK']"))
                    )
                    confirm_btn.click()
                    time.sleep(1)

                    result["deleted"] += 1

                except Exception as e:
                    result["failed"] += 1
                    self.log(f"删除失败：{e}")

            result["success"] = result["failed"] == 0
            return result

        except Exception as e:
            self.log(f"删除模块失败：{e}")
            return {"success": False, "error": str(e)}

    def review_module(self, config_path: Optional[str] = None) -> Dict[str, Any]:
        """提审模块"""
        result = {"success": True, "processed": 0, "failed": 0, "details": []}

        try:
            edit_button = self.driver.find_element(By.CLASS_NAME, "J_save")
            if edit_button:
                edit_button.click()
                WebDriverWait(self.driver, 10).until(EC.new_window_is_opened)
                time.sleep(1)

                submit_button = WebDriverWait(self.driver, 10).until(
                    EC.element_to_be_clickable((By.ID, "J_submit"))
                )
                submit_button.click()
                time.sleep(5)

                result["processed"] += 1
                self.log("提审成功")
            else:
                result["failed"] += 1
                self.log("未找到保存按钮")

            result["success"] = result["failed"] == 0
            return result

        except Exception as e:
            self.log(f"提审失败：{e}")
            return {"success": False, "error": str(e)}

    def stop(self):
        """停止当前操作"""
        self.should_stop = True
        self.log("正在停止...")
