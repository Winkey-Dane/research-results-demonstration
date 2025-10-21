import tkinter as tk
from tkinter import ttk, messagebox
from PIL import Image, ImageTk
import os
import glob
import queue
from concurrent.futures import ThreadPoolExecutor
import uuid

from dataset_selector import DatasetSelector


class Dataset01(tk.Frame):
    def __init__(self, parent, switch_dataset, *args, **kwargs):
        super().__init__(parent, *args, **kwargs)
        self.parent = parent
        self.switch_dataset = switch_dataset
        self.dataset_type = "SAR"
        self.image_folder = os.path.abspath("image/model01/SAR/test/images")

        # 核心参数
        self.COLUMNS = 5  # 每行5张
        self.PER_PAGE = 20  # 每页20张
        self.THUMBNAIL_BASE_SIZE = (150, 150)
        self.current_page = 1  # 当前页码（初始为1）
        self.total_pages = 1  # 总页数
        self.active_frame_ids = set()  # 当前页有效组件标识

        # 加载控制与缓存
        self.MAX_WORKERS = 4
        self.executor = ThreadPoolExecutor(max_workers=self.MAX_WORKERS)
        self.queue = queue.Queue()
        self.thumbnail_cache = {}  # 缓存格式: {f"{img_path}_{w}_{h}": PhotoImage}

        # 窗口调整任务ID
        self.resize_after_id = None

        # 数据存储
        self.image_paths = []  # 所有图像路径
        self.placeholders = []  # 当前页占位符信息

        self.init_ui()
        self.parent.bind("<Configure>", self.on_window_resize)
        self.load_image_paths()  # 加载所有图像路径

    def init_ui(self):
        self.config(bg="#f8f9fa", padx=20, pady=10)

        # 1. 顶部数据集切换
        self.selector = DatasetSelector(
            self,
            switch_func=self.switch_dataset,
            current_dataset=self.dataset_type,
            bg="#f8f9fa"
        )
        self.selector.pack(fill=tk.X, pady=(0, 15))

        # 2. 图像展示区域（带滚动条）
        self.scroll_frame = ttk.Frame(self)
        self.scroll_frame.pack(fill=tk.BOTH, expand=True)

        self.scrollbar = ttk.Scrollbar(self.scroll_frame, orient=tk.VERTICAL)
        self.scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.canvas = tk.Canvas(
            self.scroll_frame,
            yscrollcommand=self.scrollbar.set,
            bg="#f8f9fa",
            highlightthickness=0
        )
        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.scrollbar.config(command=self.canvas.yview)

        self.image_container = tk.Frame(self.canvas, bg="#f8f9fa")
        self.canvas_window = self.canvas.create_window(
            (0, 0), window=self.image_container, anchor=tk.NW
        )

        # 滚动相关事件
        self.image_container.bind("<Configure>", self.update_scroll_region)
        self.canvas.bind("<Configure>", self.on_canvas_resize)

        # 3. 分页控制器
        self.pagination_frame = tk.Frame(self, bg="#f8f9fa")
        self.pagination_frame.pack(fill=tk.X, pady=10)

        self.prev_btn = ttk.Button(self.pagination_frame, text="上一页", command=self.prev_page)
        self.prev_btn.pack(side=tk.LEFT, padx=5)

        self.page_label = tk.Label(
            self.pagination_frame,
            text="第 1 页 / 共 1 页",
            bg="#f8f9fa",
            font=("SimHei", 10)
        )
        self.page_label.pack(side=tk.LEFT, padx=10)

        self.next_btn = ttk.Button(self.pagination_frame, text="下一页", command=self.next_page)
        self.next_btn.pack(side=tk.LEFT, padx=5)

        self.page_entry = ttk.Entry(self.pagination_frame, width=5)
        self.page_entry.pack(side=tk.LEFT, padx=5)
        ttk.Button(
            self.pagination_frame,
            text="跳转",
            command=self.jump_page
        ).pack(side=tk.LEFT)

        # 启动队列处理
        self.process_queue()

    def load_image_paths(self):
        """加载所有图像路径并计算总页数"""
        if not os.path.exists(self.image_folder):
            self.show_empty(f"文件夹不存在：\n{self.image_folder}")
            return

        exts = ['*.jpg', '*.jpeg', '*.png', '*.bmp']
        self.image_paths = []
        for ext in exts:
            self.image_paths.extend(glob.glob(os.path.join(self.image_folder, ext)))
        self.image_paths = sorted(self.image_paths)

        # 重新计算总页数（关键：确保总页数正确）
        self.total_pages = max(1, (len(self.image_paths) + self.PER_PAGE - 1) // self.PER_PAGE)
        self.update_page_info()  # 更新页码显示

        if self.image_paths:
            self.load_page_images(1)  # 加载第一页
        else:
            self.show_empty("未找到图像文件")

    def load_page_images(self, page):
        """加载指定页图像（核心：严格根据页码计算图像范围）"""
        # 1. 验证页码有效性
        if page < 1 or page > self.total_pages:
            return

        # 2. 彻底清空当前页内容（关键：避免旧内容残留）
        self.active_frame_ids.clear()
        for widget in self.image_container.winfo_children():
            widget.destroy()  # 销毁所有旧组件
        self.placeholders.clear()
        self.current_page = page  # 更新当前页码

        # 3. 计算当前页的图像路径范围（核心：页码与路径严格对应）
        start_idx = (page - 1) * self.PER_PAGE  # 起始索引
        end_idx = min(start_idx + self.PER_PAGE, len(self.image_paths))  # 结束索引
        current_page_paths = self.image_paths[start_idx:end_idx]  # 当前页图像路径

        # 4. 计算当前窗口下的缩略图尺寸
        self.calc_thumbnail_size()

        # 5. 为当前页创建新的占位符
        for idx_in_page, img_path in enumerate(current_page_paths):
            row = idx_in_page // self.COLUMNS  # 行号 = 页内索引 // 5
            col = idx_in_page % self.COLUMNS  # 列号 = 页内索引 % 5

            # 生成唯一标识
            frame_id = str(uuid.uuid4())
            frame = tk.Frame(
                self.image_container,
                width=self.thumbnail_size[0],
                height=self.thumbnail_size[1] + 30,
                relief=tk.SUNKEN,
                bd=1,
                bg="#f0f0f0"
            )
            frame.grid(
                row=row,
                column=col,
                padx=5,
                pady=5,
                sticky="nsew"
            )
            frame.grid_propagate(False)
            frame.frame_id = frame_id
            self.active_frame_ids.add(frame_id)

            # 显示缓存图像或加载提示
            cache_key = f"{img_path}_{self.thumbnail_size[0]}_{self.thumbnail_size[1]}"
            if cache_key in self.thumbnail_cache:
                # 复用缓存的缩略图
                self._update_image(frame, self.thumbnail_cache[cache_key], img_path)
            else:
                # 显示加载提示
                tk.Label(
                    frame,
                    text="加载中...",
                    bg="#f0f0f0",
                    font=("SimHei", 9)
                ).pack(expand=True)

            self.placeholders.append((frame_id, frame, idx_in_page, img_path))

        # 6. 加载当前页未缓存的图像
        for frame_id, frame, idx_in_page, img_path in self.placeholders:
            cache_key = f"{img_path}_{self.thumbnail_size[0]}_{self.thumbnail_size[1]}"
            if cache_key not in self.thumbnail_cache:
                self.executor.submit(
                    self._load_single_image,
                    page, frame_id, frame, idx_in_page, img_path
                )

        # 7. 重置滚动条位置到顶部（避免停留在上一页的滚动位置）
        self.canvas.yview_moveto(0)

    def calc_thumbnail_size(self):
        """计算缩略图尺寸（自适应窗口）"""
        canvas_width = self.canvas.winfo_width()
        if canvas_width <= 100:
            self.thumbnail_size = self.THUMBNAIL_BASE_SIZE
            return

        available_width = canvas_width - 40  # 减去边距
        per_img_width = (available_width // self.COLUMNS) - 10  # 减去列间距
        per_img_height = int(per_img_width * self.THUMBNAIL_BASE_SIZE[1] / self.THUMBNAIL_BASE_SIZE[0])
        self.thumbnail_size = (per_img_width, per_img_height)

    def _load_single_image(self, page, frame_id, frame, idx_in_page, img_path):
        """加载单张图像并缓存"""
        try:
            with Image.open(img_path).convert("RGB") as img:
                img.thumbnail(self.thumbnail_size, Image.LANCZOS)
                photo = ImageTk.PhotoImage(img)
            # 缓存带尺寸的缩略图
            cache_key = f"{img_path}_{self.thumbnail_size[0]}_{self.thumbnail_size[1]}"
            self.thumbnail_cache[cache_key] = photo
            self.queue.put(("success", page, frame_id, frame, idx_in_page, photo, img_path))
        except Exception as e:
            self.queue.put(("error", page, frame_id, frame, idx_in_page, str(e), img_path))

    def process_queue(self):
        """处理加载结果（仅更新当前页）"""
        while not self.queue.empty():
            item = self.queue.get()
            page = item[1]
            frame_id = item[2]
            frame = item[3]

            # 仅处理当前页的有效组件
            if (page != self.current_page or
                    frame_id not in self.active_frame_ids or
                    not frame.winfo_exists()):
                self.queue.task_done()
                continue

            # 更新UI
            if item[0] == "success":
                _, _, _, _, idx_in_page, photo, img_path = item
                self._update_image(frame, photo, img_path)
            elif item[0] == "error":
                _, _, _, _, idx_in_page, error, img_path = item
                self._update_error(frame, img_path, error)

            self.queue.task_done()

        self.after(50, self.process_queue)

    def _update_image(self, frame, photo, img_path):
        """更新图像显示"""
        if not frame.winfo_exists():
            return

        for w in frame.winfo_children():
            w.destroy()

        img_label = tk.Label(
            frame,
            image=photo,
            bg="#f8f9fa",
            cursor="hand2"
        )
        img_label.image = photo  # 保留引用
        img_label.pack(fill=tk.BOTH, expand=True, pady=(2, 0))
        img_label.bind("<Button-1>", lambda e, p=img_path: self.show_large(p))

        # 显示文件名
        tk.Label(
            frame,
            text=os.path.basename(img_path),
            bg="#f8f9fa",
            font=("SimHei", 9),
            wraplength=self.thumbnail_size[0] - 10
        ).pack(pady=2)

    def _update_error(self, frame, img_path, error):
        """显示加载错误"""
        if not frame.winfo_exists():
            return

        for w in frame.winfo_children():
            w.destroy()

        tk.Label(
            frame,
            text=f"加载失败\n{os.path.basename(img_path)}",
            bg="#f0f0f0",
            fg="#dc3545",
            font=("SimHei", 9),
            wraplength=self.thumbnail_size[0] - 10
        ).pack(expand=True, pady=5)

    # 窗口大小变化处理
    def on_window_resize(self, event):
        """窗口调整后刷新当前页"""
        if hasattr(self, 'current_page') and self.image_paths:
            if self.resize_after_id is not None:
                self.after_cancel(self.resize_after_id)
            self.resize_after_id = self.after(200, self._refresh_current_page)

    def _refresh_current_page(self):
        """刷新当前页（保持页码不变）"""
        self.load_page_images(self.current_page)
        self.resize_after_id = None

    def on_canvas_resize(self, event):
        """调整画布宽度"""
        self.canvas.itemconfig(self.canvas_window, width=event.width)

    def update_scroll_region(self, event):
        """更新滚动区域"""
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))

    # 分页控制（核心修复）
    def prev_page(self):
        """上一页：页码减1并加载新页"""
        if self.current_page > 1:
            new_page = self.current_page - 1
            self.load_page_images(new_page)  # 加载新页码对应的页面
            self.update_page_info()  # 更新页码显示

    def next_page(self):
        """下一页：页码加1并加载新页"""
        if self.current_page < self.total_pages:
            new_page = self.current_page + 1
            self.load_page_images(new_page)  # 加载新页码对应的页面
            self.update_page_info()  # 更新页码显示

    def jump_page(self):
        """跳转指定页"""
        try:
            page = int(self.page_entry.get())
            if 1 <= page <= self.total_pages:
                self.load_page_images(page)  # 加载指定页
                self.update_page_info()  # 更新页码显示
            else:
                messagebox.showwarning("无效页码", f"请输入1-{self.total_pages}之间的页码")
        except ValueError:
            messagebox.showwarning("输入错误", "请输入数字")
        self.page_entry.delete(0, tk.END)

    def update_page_info(self):
        """更新页码显示（确保与当前页一致）"""
        self.page_label.config(text=f"第 {self.current_page} 页 / 共 {self.total_pages} 页")
        # 禁用/启用翻页按钮（根据当前页判断）
        self.prev_btn.config(state=tk.NORMAL if self.current_page > 1 else tk.DISABLED)
        self.next_btn.config(state=tk.NORMAL if self.current_page < self.total_pages else tk.DISABLED)

    def show_empty(self, text):
        """显示空状态"""
        tk.Label(
            self.image_container,
            text=text,
            bg="#f8f9fa",
            font=("SimHei", 12),
            fg="#666"
        ).pack(pady=50)

    def show_large(self, img_path):
        """放大查看图像"""
        top = tk.Toplevel(self.parent)
        top.title(f"预览：{os.path.basename(img_path)}")
        top.geometry("800x600")
        top.transient(self.parent)
        top.grab_set()

        def resize(event):
            if not hasattr(resize, "img"):
                return
            w, h = event.width - 40, event.height - 40
            orig_w, orig_h = resize.img.size
            ratio = min(w / orig_w, h / orig_h)
            new_img = resize.img.resize((int(orig_w * ratio), int(orig_h * ratio)), Image.LANCZOS)
            resize.photo = ImageTk.PhotoImage(new_img)
            canvas.delete("all")
            canvas.create_image(w // 2, h // 2, image=resize.photo, anchor=tk.CENTER)

        canvas = tk.Canvas(top, bg="#000")
        canvas.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        top.bind("<Configure>", resize)

        ttk.Button(top, text="关闭", command=top.destroy).pack(side=tk.BOTTOM, pady=10)

        try:
            with Image.open(img_path).convert("RGB") as img:
                resize.img = img.copy()
            top.after(100, lambda: top.event_generate("<Configure>"))
        except Exception as e:
            messagebox.showerror("错误", f"无法打开图像：{e}")
            top.destroy()

    def destroy(self):
        self.executor.shutdown()
        super().destroy()