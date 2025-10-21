import tkinter as tk
from tkinter import ttk, messagebox
from PIL import Image, ImageTk
import os
import glob
import queue
from concurrent.futures import ThreadPoolExecutor
import uuid

from dataset_selector import DatasetSelector


class Dataset02(tk.Frame):
    """Visible数据集展示界面（修复ttk.Frame背景色问题）"""

    def __init__(self, parent, switch_dataset, *args, **kwargs):
        super().__init__(parent, *args, **kwargs)
        self.parent = parent
        self.switch_dataset = switch_dataset
        self.dataset_type = "Visible"
        self.image_folder = os.path.abspath("image/model01/Visible/train/images")

        # 核心参数
        self.COLUMNS = 5  # 每行6张
        self.PER_PAGE = 20  # 每页30张
        self.THUMBNAIL_BASE_SIZE = (150, 150)
        self.current_page = 1
        self.total_pages = 1

        # 加载控制与缓存
        self.MAX_WORKERS = 4
        self.executor = ThreadPoolExecutor(max_workers=self.MAX_WORKERS)
        self.queue = queue.Queue()
        self.thumbnail_cache = {}

        # 组件状态管理
        self.active_frame_ids = set()
        self.resize_after_id = None

        # 数据存储
        self.image_paths = []
        self.placeholders = []

        # 初始化ttk样式（关键：解决背景色问题）
        self.init_styles()
        self.init_ui()
        self.parent.bind("<Configure>", self.on_window_resize)
        self.load_image_paths()

    def init_styles(self):
        """初始化ttk样式，设置背景色"""
        self.style = ttk.Style()
        # 配置内容容器样式（背景色）
        self.style.configure(
            "Content.TFrame",
            background="#f8f9fa"  # 与整体背景一致
        )
        # 配置占位符框架样式
        self.style.configure(
            "Placeholder.TFrame",
            background="#f0f0f0",
            borderwidth=1
        )
        # 配置标签样式
        self.style.configure(
            "Content.TLabel",
            background="#f8f9fa",
            font=("SimHei", 9)
        )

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

        # 2. 图像展示区域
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

        # 关键修复：使用ttk样式设置背景色，而非bg选项
        self.content_container = ttk.Frame(
            self.canvas,
            style="Content.TFrame"  # 应用自定义样式
        )
        self.canvas_frame_id = self.canvas.create_window(
            (0, 0), window=self.content_container, anchor=tk.NW
        )

        # 绑定事件
        self.content_container.bind("<Configure>", self.update_scroll_region)
        self.canvas.bind("<Configure>", self.on_canvas_resize)
        self.canvas.bind("<MouseWheel>", self.on_scroll)
        self.canvas.bind("<Button-4>", self.on_scroll)
        self.canvas.bind("<Button-5>", self.on_scroll)

        # 3. 分页控制器
        self.pagination_frame = tk.Frame(self, bg="#f8f9fa")
        self.pagination_frame.pack(fill=tk.X, pady=10)

        self.prev_btn = ttk.Button(
            self.pagination_frame,
            text="上一页",
            command=self.prev_page
        )
        self.prev_btn.pack(side=tk.LEFT, padx=5)

        self.page_label = tk.Label(
            self.pagination_frame,
            text="第 1 页 / 共 1 页",
            bg="#f8f9fa",
            font=("SimHei", 10)
        )
        self.page_label.pack(side=tk.LEFT, padx=10)

        self.next_btn = ttk.Button(
            self.pagination_frame,
            text="下一页",
            command=self.next_page
        )
        self.next_btn.pack(side=tk.LEFT, padx=5)

        self.page_entry = ttk.Entry(self.pagination_frame, width=5)
        self.page_entry.pack(side=tk.LEFT, padx=5)
        ttk.Button(
            self.pagination_frame,
            text="跳转",
            command=self.jump_page
        ).pack(side=tk.LEFT)

        self.process_queue()

    def load_image_paths(self):
        if not os.path.exists(self.image_folder):
            self.show_empty_state(f"文件夹不存在: {self.image_folder}")
            return

        extensions = ['*.jpg', '*.jpeg', '*.png', '*.bmp', '*.webp']
        self.image_paths = []
        for ext in extensions:
            self.image_paths.extend(glob.glob(os.path.join(self.image_folder, ext)))
        self.image_paths = sorted(self.image_paths)

        self.total_pages = max(1, (len(self.image_paths) + self.PER_PAGE - 1) // self.PER_PAGE)
        self.update_page_info()

        if self.image_paths:
            self.load_page_images(1)
        else:
            self.show_empty_state("未找到Visible图片")

    def load_page_images(self, page):
        if page < 1 or page > self.total_pages:
            return

        self.active_frame_ids.clear()
        for widget in self.content_container.winfo_children():
            widget.destroy()
        self.placeholders.clear()
        self.current_page = page

        start_idx = (page - 1) * self.PER_PAGE
        end_idx = min(start_idx + self.PER_PAGE, len(self.image_paths))
        current_page_paths = self.image_paths[start_idx:end_idx]

        self.calc_thumbnail_size()

        for idx_in_page, img_path in enumerate(current_page_paths):
            row = idx_in_page // self.COLUMNS
            col = idx_in_page % self.COLUMNS

            frame_id = str(uuid.uuid4())
            # 使用占位符样式
            frame = ttk.Frame(
                self.content_container,
                width=self.thumbnail_size[0],
                height=self.thumbnail_size[1] + 40,
                style="Placeholder.TFrame"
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

            ttk.Label(
                frame,
                text="加载中...",
                style="Content.TLabel"
            ).pack(expand=True)

            self.placeholders.append((frame_id, frame, idx_in_page, img_path))

        for frame_id, frame, idx_in_page, img_path in self.placeholders:
            cache_key = f"{img_path}_{self.thumbnail_size[0]}_{self.thumbnail_size[1]}"
            if cache_key not in self.thumbnail_cache:
                self.executor.submit(
                    self._load_single_image,
                    page, frame_id, frame, img_path
                )
            else:
                self._update_image(
                    frame,
                    self.thumbnail_cache[cache_key],
                    img_path
                )

        self.canvas.yview_moveto(0)

    def calc_thumbnail_size(self):
        canvas_width = self.canvas.winfo_width()
        if canvas_width <= 100:
            self.thumbnail_size = self.THUMBNAIL_BASE_SIZE
            return

        available_width = canvas_width - 40
        per_img_width = (available_width // self.COLUMNS) - 10
        per_img_height = int(per_img_width * self.THUMBNAIL_BASE_SIZE[1] / self.THUMBNAIL_BASE_SIZE[0])
        self.thumbnail_size = (per_img_width, per_img_height)

    def _load_single_image(self, page, frame_id, frame, img_path):
        try:
            with Image.open(img_path).convert("RGB") as img:
                img.thumbnail(self.thumbnail_size, Image.LANCZOS)
                thumb = Image.new('RGB', self.thumbnail_size, "#f0f0f0")
                x = (self.thumbnail_size[0] - img.size[0]) // 2
                y = (self.thumbnail_size[1] - img.size[1]) // 2
                thumb.paste(img, (x, y))
                photo = ImageTk.PhotoImage(thumb)

            cache_key = f"{img_path}_{self.thumbnail_size[0]}_{self.thumbnail_size[1]}"
            self.thumbnail_cache[cache_key] = photo
            self.queue.put(("success", page, frame_id, frame, img_path, photo))
        except Exception as e:
            self.queue.put(("error", page, frame_id, frame, img_path, str(e)))

    def process_queue(self):
        while not self.queue.empty():
            item = self.queue.get()
            page = item[1]
            frame_id = item[2]
            frame = item[3]

            if (page != self.current_page or
                    frame_id not in self.active_frame_ids or
                    not frame.winfo_exists()):
                self.queue.task_done()
                continue

            if item[0] == "success":
                _, _, _, _, img_path, photo = item
                self._update_image(frame, photo, img_path)
            elif item[0] == "error":
                _, _, _, _, img_path, error = item
                self._show_error(frame, img_path, error)

            self.queue.task_done()

        self.after(50, self.process_queue)

    def _update_image(self, frame, photo, img_path):
        if not frame.winfo_exists():
            return

        for widget in frame.winfo_children():
            widget.destroy()

        # 用tk.Label显示图像（支持bg）
        img_label = tk.Label(
            frame,
            image=photo,
            bg="#f8f9fa",
            cursor="hand2"
        )
        img_label.image = photo
        img_label.pack(fill=tk.BOTH, expand=True, pady=(5, 0))
        img_label.bind("<Button-1>", lambda e, p=img_path: self.show_large(p))

        ttk.Label(
            frame,
            text=os.path.basename(img_path),
            wraplength=self.thumbnail_size[0],
            style="Content.TLabel"
        ).pack(pady=5)

    def _show_error(self, frame, img_path, error):
        if not frame.winfo_exists():
            return

        for widget in frame.winfo_children():
            widget.destroy()

        ttk.Label(
            frame,
            text=f"加载失败\n{os.path.basename(img_path)}",
            wraplength=self.thumbnail_size[0],
            style="Content.TLabel",
            foreground="#dc3545"
        ).pack(expand=True, pady=10)

    def on_window_resize(self, event):
        if hasattr(self, 'current_page') and self.image_paths:
            if self.resize_after_id is not None:
                self.after_cancel(self.resize_after_id)
            self.resize_after_id = self.after(200, self._refresh_current_page)

    def _refresh_current_page(self):
        self.load_page_images(self.current_page)
        self.resize_after_id = None

    def update_scroll_region(self, event=None):
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))

    def on_canvas_resize(self, event):
        self.canvas.itemconfig(self.canvas_frame_id, width=event.width)

    def on_scroll(self, event):
        if event.delta:
            self.canvas.yview_scroll(-int(event.delta / 120), "units")
        else:
            if event.num == 4:
                self.canvas.yview_scroll(-1, "units")
            elif event.num == 5:
                self.canvas.yview_scroll(1, "units")

    def prev_page(self):
        if self.current_page > 1:
            self.load_page_images(self.current_page - 1)
            self.update_page_info()

    def next_page(self):
        if self.current_page < self.total_pages:
            self.load_page_images(self.current_page + 1)
            self.update_page_info()

    def jump_page(self):
        try:
            page = int(self.page_entry.get())
            if 1 <= page <= self.total_pages:
                self.load_page_images(page)
                self.update_page_info()
            else:
                messagebox.showwarning("无效页码", f"请输入1-{self.total_pages}之间的页码")
        except ValueError:
            messagebox.showwarning("输入错误", "请输入数字")
        self.page_entry.delete(0, tk.END)

    def update_page_info(self):
        self.page_label.config(text=f"第 {self.current_page} 页 / 共 {self.total_pages} 页")
        self.prev_btn.config(state=tk.NORMAL if self.current_page > 1 else tk.DISABLED)
        self.next_btn.config(state=tk.NORMAL if self.current_page < self.total_pages else tk.DISABLED)

    def show_empty_state(self, text):
        ttk.Label(
            self.content_container,
            text=text,
            style="Content.TLabel",
            foreground="#999"
        ).pack(pady=50)
        self.update_scroll_region()

    def show_large(self, img_path):
        top = tk.Toplevel(self.parent)
        top.title(f"预览 - {os.path.basename(img_path)}")
        top.geometry("800x600")
        top.transient(self.parent)
        top.grab_set()

        ref = {}

        def resize(event):
            if "orig" not in ref:
                return
            w, h = event.width - 40, event.height - 60
            if w <= 0 or h <= 0:
                return

            orig_w, orig_h = ref["orig"].size
            ratio = min(w / orig_w, h / orig_h)
            new_size = (int(orig_w * ratio), int(orig_h * ratio))

            scaled_img = ref["orig"].resize(new_size, Image.LANCZOS)
            ref["photo"] = ImageTk.PhotoImage(scaled_img)
            canvas.delete("all")
            canvas.create_image(w // 2, h // 2, image=ref["photo"], anchor=tk.CENTER)

        canvas = tk.Canvas(top, bg="#000")
        canvas.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        top.bind("<Configure>", resize)

        ttk.Button(top, text="关闭", command=top.destroy).pack(side=tk.BOTTOM, pady=10)

        try:
            with Image.open(img_path).convert("RGB") as img:
                ref["orig"] = img.copy()
            top.after(100, lambda: top.event_generate("<Configure>"))
        except Exception as e:
            messagebox.showerror("错误", f"无法打开图片: {e}")
            top.destroy()

    def destroy(self):
        self.executor.shutdown()
        super().destroy()