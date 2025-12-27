import tkinter as tk
from tkinter import ttk
import ttkbootstrap as ttkb
if True:
        import tkinter as tk
        from tkinter import ttk
        import ttkbootstrap as ttkb
        from ttkbootstrap.constants import *
        import platform
        try:
            import winreg
        except ImportError:
            winreg = None
        from PIL import Image, ImageTk
        import os
        import sys
        import concurrent.futures

        def resource_path(relative_path):
            try:
                base_path = sys._MEIPASS  # PyInstaller 临时目录
            except Exception:
                try:
                    base_path = os.path.dirname(os.path.abspath(__file__))
                except Exception:
                    base_path = os.getcwd()
            return os.path.join(base_path, relative_path)


        def get_system_theme():
            default_light = "minty"
            default_dark = "darkly"
            try:
                if platform.system() == "Windows" and winreg is not None:
                    key = winreg.OpenKey(winreg.HKEY_CURRENT_USER,
                                         r"Software\Microsoft\Windows\CurrentVersion\Themes\Personalize")
                    value, _ = winreg.QueryValueEx(key, "AppsUseLightTheme")
                    winreg.CloseKey(key)
                    return default_light if int(value) == 1 else default_dark
            except Exception:
                pass
            return default_light


        class BatchFormatTool:
            def __init__(self, root, theme_name=None):
                self.root = root
                self.root.title("批量图片格式与尺寸修改工具")
                # 应用图标（标题栏与任务栏）
                try:
                    icon_file = resource_path("logo.ico")
                    if os.path.exists(icon_file):
                        self.root.iconbitmap(icon_file)
                except Exception:
                    pass

                # 初始窗口大小与最大化
                sw = self.root.winfo_screenwidth()
                sh = self.root.winfo_screenheight()
                # 默认窗口：宽度60%，高度70%，不全屏
                self.root.geometry(f"{int(sw*0.6)}x{int(sh*0.7)}")

                # 主题与样式
                theme_name = theme_name or get_system_theme()
                self.style = ttkb.Style(theme=theme_name)
                self.style.configure(".", font=(".Segoe UI", 10))
                self.style.configure("TLabelframe.Label", font=(".Segoe UI", 11, "bold"))
                self.style.configure("Treeview", rowheight=28)

                # 主框架与顶部栏
                self.main_frame = ttk.Frame(self.root, padding=(6, 4))
                self.main_frame.pack(fill=BOTH, expand=YES)
                self.top_bar = ttk.Frame(self.main_frame, padding=(6, 4))
                self.top_bar.pack(fill=X, padx=4, pady=3, anchor=N)

                # 左侧按钮
                self.left_btns = ttk.Frame(self.top_bar)
                self.left_btns.pack(side=LEFT, padx=4, pady=3)
                ttk.Button(self.left_btns, text="选择图片", bootstyle=PRIMARY, command=self.select_images).pack(side=LEFT, padx=4, pady=3)
                ttk.Button(self.left_btns, text="选择文件夹", bootstyle=SECONDARY, command=self.select_folder).pack(side=LEFT, padx=4, pady=3)
                ttk.Button(self.left_btns, text="全选", bootstyle=SECONDARY, command=self.select_all).pack(side=LEFT, padx=4, pady=3)
                ttk.Button(self.left_btns, text="取消全选", bootstyle=SECONDARY, command=self.deselect_all).pack(side=LEFT, padx=4, pady=3)
                ttk.Button(self.left_btns, text="删除选中", bootstyle=DANGER, command=self.delete_selected).pack(side=LEFT, padx=4, pady=3)

                # 右侧统计 + 线程设置
                self.right_info = ttk.Frame(self.top_bar)
                self.right_info.pack(side=RIGHT, padx=4, pady=3)
                cpu_threads = max(1, os.cpu_count() or 4)
                self.thread_count_var = tk.IntVar(value=min(4, cpu_threads))
                ttk.Label(self.right_info, text="线程数:").pack(side=LEFT, padx=(4, 2))
                ttk.Spinbox(self.right_info, from_=1, to=cpu_threads, width=4, textvariable=self.thread_count_var).pack(side=LEFT, padx=(0, 8))
                self.count_label = ttk.Label(self.right_info, text="0张图片")
                self.count_label.pack(side=LEFT, padx=4, pady=3)

                # 表格区
                self.table_section = ttk.LabelFrame(self.main_frame,
                                                    text="按Ctrl+单击或Shift+单击可多选；以表格设置为目标导出",
                                                    padding=(6, 4))
                self.table_section.pack(fill=BOTH, expand=YES, padx=4, pady=3, anchor=N)

                self.table_inner = ttk.Frame(self.table_section)
                self.table_inner.pack(fill=BOTH, expand=YES)

                self.columns = ["文件名", "原格式", "原尺寸", "原比例", "原大小",
                                "目标格式", "目标尺寸", "压缩质量", "模式", "图片输出", "预估目标大小"]
                self.tree = ttk.Treeview(self.table_inner, columns=self.columns, show="headings", height=15, selectmode="extended")
                for col in self.columns:
                    self.tree.heading(col, text=col)
                self.tree.column("文件名", anchor=W, minwidth=120, stretch=YES)
                self.tree.column("原格式", anchor=CENTER, width=80, minwidth=60, stretch=YES)
                self.tree.column("原尺寸", anchor=CENTER, width=100, minwidth=80, stretch=YES)
                self.tree.column("原比例", anchor=CENTER, width=100, minwidth=80, stretch=YES)
                self.tree.column("原大小", anchor=CENTER, width=90, minwidth=70, stretch=YES)
                self.tree.column("目标格式", anchor=CENTER, width=90, minwidth=70, stretch=YES)
                self.tree.column("目标尺寸", anchor=CENTER, width=120, minwidth=90, stretch=YES)
                self.tree.column("压缩质量", anchor=CENTER, width=90, minwidth=70, stretch=YES)
                self.tree.column("模式", anchor=CENTER, width=90, minwidth=60, stretch=YES)
                self.tree.column("图片输出", anchor=CENTER, width=90, minwidth=70, stretch=YES)
                self.tree.column("预估目标大小", anchor=CENTER, width=120, minwidth=90, stretch=YES)

                self.vscrollbar = ttk.Scrollbar(self.table_inner, orient=VERTICAL, command=self.tree.yview)
                self.tree.configure(yscroll=self.vscrollbar.set)
                self.tree.pack(side=LEFT, fill=BOTH, expand=YES, padx=4, pady=3)
                self.vscrollbar.pack(side=RIGHT, fill=Y, padx=(0, 4), pady=3)

                def fit_columns_to_view():
                    self.tree.update_idletasks()
                    total_width = max(1, self.tree.winfo_width() - 8)
                    weights = {
                        "文件名": 2.2, "原格式": 1.0, "原尺寸": 1.2, "原比例": 1.0,
                        "原大小": 1.0, "目标格式": 1.0, "目标尺寸": 1.4, "压缩质量": 1.0,
                        "模式": 0.8, "图片输出": 0.8, "预估目标大小": 1.4,
                    }
                    sw_sum = sum(weights.get(c, 1.0) for c in self.columns)
                    for c in self.columns:
                        w = weights.get(c, 1.0)
                        cw = int(total_width * (w / sw_sum))
                        min_w = int(self.tree.column(c, "minwidth") or 60)
                        self.tree.column(c, width=max(min_w, cw), stretch=YES)

                self.tree.bind("<<TreeviewSelect>>", self.on_tree_select)
                self.root.after(200, fit_columns_to_view)
                self.tree.bind("<Configure>", lambda e: fit_columns_to_view())

                # 右键菜单
                self.tree_menu = tk.Menu(self.root, tearoff=0)
                self.tree_menu.add_command(label="删除选中项", command=self.delete_selected)
                def show_tree_menu(event):
                    if self.tree.selection():
                        self.tree_menu.post(event.x_root, event.y_root)
                self.tree.bind("<Button-3>", show_tree_menu)

                # 悬停预览
                self.preview_win = None
                self.preview_cache = {}
                self.last_hover_item = None
                self.tree.bind("<Motion>", self.on_tree_motion)
                self.tree.bind("<Leave>", self.on_tree_leave)

                # 编辑面板
                self.edit_panel = ttk.LabelFrame(self.main_frame, text="当前选中项编辑", padding=(6, 4))
                self.edit_panel.pack(fill=X, padx=4, pady=3)
                self.edit_grid = ttk.Frame(self.edit_panel)
                self.edit_grid.pack(fill=X, padx=4, pady=3)

                ttk.Label(self.edit_grid, text="目标格式:").grid(row=0, column=0, sticky=E, padx=2, pady=2)
                self.format_options = [
                    "jpg", "jpeg", "png", "gif", "webp", "bmp", "tiff", "tif",
                    "ico", "pcx", "ppm", "pgm", "pbm", "pnm", "webp", "svg",
                    "eps", "ps", "pdf", "djvu", "wmf", "emf", "xbm", "xpm"
                ]
                self.edit_format_combo = ttk.Combobox(self.edit_grid, values=self.format_options, state="readonly", width=8)
                self.edit_format_combo.grid(row=0, column=1, padx=2, pady=2)
                self.edit_format_combo.set("")

                ttk.Label(self.edit_grid, text="目标尺寸:").grid(row=0, column=2, sticky=E, padx=2, pady=2)
                self.edit_size_entry = ttk.Entry(self.edit_grid, width=12)
                self.edit_size_entry.grid(row=0, column=3, padx=2, pady=2)
                self.edit_size_entry.bind("<FocusOut>", self.on_size_change)
                self.edit_size_entry.bind("<Return>", self.on_size_change)

                ttk.Label(self.edit_grid, text="目标质量:").grid(row=0, column=4, sticky=E, padx=2, pady=2)
                self.quality_options = [f"{i}%" for i in range(10, 110, 10)]
                self.edit_quality_combo = ttk.Combobox(self.edit_grid, values=self.quality_options, state="readonly", width=8)
                self.edit_quality_combo.grid(row=0, column=5, padx=2, pady=2)
                self.edit_quality_combo.set("")

                ttk.Label(self.edit_grid, text="模式:").grid(row=0, column=6, sticky=E, padx=2, pady=2)
                self.mode_options = ["裁剪", "拉伸"]
                self.edit_mode_combo = ttk.Combobox(self.edit_grid, values=self.mode_options, state="readonly", width=6)
                self.edit_mode_combo.grid(row=0, column=7, padx=2, pady=2)
                self.edit_mode_combo.set("")

                ttk.Label(self.edit_grid, text="图片输出:").grid(row=0, column=8, sticky=E, padx=2, pady=2)
                self.output_options = ["覆盖", "另存"]
                self.edit_output_combo = ttk.Combobox(self.edit_grid, values=self.output_options, state="readonly", width=6)
                self.edit_output_combo.grid(row=0, column=9, padx=2, pady=2)
                self.edit_output_combo.set("")

                self.apply_edit_btn = ttk.Button(self.edit_grid, text="应用修改", bootstyle=PRIMARY, width=8, command=self.apply_edit)
                self.apply_edit_btn.grid(row=0, column=10, padx=2, pady=2)
                self.execute_btn = ttk.Button(self.edit_grid, text="导出", bootstyle=PRIMARY, width=6, command=self.execute_batch)
                self.execute_btn.grid(row=0, column=11, padx=2, pady=2)

                self.disable_edit_panel()

            def calculate_ratio(self, size):
                if "×" in size:
                    width, height = map(int, size.split("×"))
                elif "*" in size:
                    width, height = map(int, size.split("*"))
                else:
                    return "0.00:1.00"
                if height == 0:
                    return "0.00:1.00"
                if width > height:
                    ratio_width = width / height
                    ratio_height = 1.0
                else:
                    ratio_width = 1.0
                    ratio_height = height / width
                return f"{ratio_width:.2f}:{ratio_height:.2f}"

            def disable_edit_panel(self):
                self.edit_format_combo.config(state="disabled")
                self.edit_size_entry.config(state="disabled")
                self.edit_quality_combo.config(state="disabled")
                self.edit_mode_combo.config(state="disabled")
                self.edit_output_combo.config(state="disabled")
                self.apply_edit_btn.config(state="disabled")
                self.edit_format_combo.set("")
                self.edit_size_entry.delete(0, tk.END)
                self.edit_quality_combo.set("")
                self.edit_mode_combo.set("")
                self.edit_output_combo.set("")

            def enable_edit_panel(self):
                self.edit_format_combo.config(state="readonly")
                self.edit_size_entry.config(state="normal")
                self.edit_quality_combo.config(state="readonly")
                self.edit_mode_combo.config(state="readonly")
                self.edit_output_combo.config(state="readonly")
                self.apply_edit_btn.config(state="normal")

            def on_tree_select(self, event):
                selected_items = self.tree.selection()
                if not selected_items:
                    self.disable_edit_panel()
                    return
                self.enable_edit_panel()
                self.current_selected_item = selected_items[0]

            def select_images(self):
                from tkinter import filedialog
                image_extensions = [
                    'png', 'jpg', 'jpeg', 'gif', 'webp', 'bmp', 'tiff', 'tif',
                    'ico', 'pcx', 'ppm', 'pgm', 'pbm', 'pnm', 'svg', 'eps',
                    'ps', 'pdf', 'djvu', 'wmf', 'emf', 'xbm', 'xpm'
                ]
                filetypes = [("Image files", ';*.' + ';*.'.join(image_extensions)), ("All files", "*.*")]
                files = filedialog.askopenfilenames(title="选择图片", filetypes=filetypes)
                if files:
                    self.load_images(files)

            def select_folder(self):
                from tkinter import filedialog
                folder = filedialog.askdirectory(title="选择文件夹")
                if folder:
                    image_extensions = [
                        '.png', '.jpg', '.jpeg', '.gif', '.webp', '.bmp', '.tiff', '.tif',
                        '.ico', '.pcx', '.ppm', '.pgm', '.pbm', '.pnm', '.svg', '.eps',
                        '.ps', '.pdf', '.djvu', '.wmf', '.emf', '.xbm', '.xpm'
                    ]
                    image_files = []
                    for root_dir, dirs, files in os.walk(folder):
                        for file in files:
                            if os.path.splitext(file)[1].lower() in image_extensions:
                                image_files.append(os.path.join(root_dir, file))
                    if image_files:
                        self.load_images(image_files)

            def calculate_estimated_size(self, original_size_kb, original_format, target_format, original_dimensions, target_dimensions, quality):
                if "×" in original_dimensions:
                    orig_width, orig_height = map(int, original_dimensions.split("×"))
                else:
                    orig_width, orig_height = map(int, original_dimensions.split("*"))
                if "×" in target_dimensions:
                    target_width, target_height = map(int, target_dimensions.split("×"))
                else:
                    target_width, target_height = map(int, target_dimensions.split("*"))
                area_ratio = (target_width * target_height) / (orig_width * orig_height)
                format_compression = {"PNG": 1.0, "JPG": 0.6, "JPEG": 0.6, "WEBP": 0.4, "BMP": 1.5, "GIF": 0.8}
                orig_coeff = format_compression.get(original_format.upper(), 1.0)
                target_coeff = format_compression.get(target_format.upper(), 1.0)
                format_ratio = target_coeff / orig_coeff
                if isinstance(quality, str) and "%" in quality:
                    quality_percent = int(quality.rstrip('%'))
                    quality_ratio = (quality_percent / 100) ** 0.5
                else:
                    quality_ratio = (int(quality) / 10) ** 0.5
                estimated_size_kb = original_size_kb * area_ratio * format_ratio * quality_ratio
                estimated_size_kb = max(1.0, estimated_size_kb)
                return f"{round(estimated_size_kb, 2)} KB"

            def load_images(self, files):
                for item in self.tree.get_children():
                    self.tree.delete(item)
                image_count = 0
                for file_path in files:
                    try:
                        with Image.open(file_path) as img:
                            width, height = img.size
                            size = f"{width}×{height}"
                            ratio = self.calculate_ratio(size)
                        filename = os.path.basename(file_path)
                        file_ext = os.path.splitext(filename)[1][1:].upper()
                        file_size_kb = round(os.path.getsize(file_path) / 1024, 2)
                        default_quality_num = "10"
                        default_quality_display = f"{int(default_quality_num) * 10}%"
                        estimated_size = self.calculate_estimated_size(
                            file_size_kb, file_ext, file_ext, size, size, default_quality_num
                        )
                        item_id = self.tree.insert("", END, values=(
                            filename, file_ext, size, ratio, f"{file_size_kb} KB",
                            file_ext, size, default_quality_display, "拉伸", "另存", estimated_size
                        ))
                        self.tree.item(item_id, tags=(file_path,))
                        image_count += 1
                    except Exception:
                        pass
                self.count_label.config(text=f"{image_count}张图片")

            def select_all(self):
                for item in self.tree.get_children():
                    self.tree.selection_add(item)

            def deselect_all(self):
                self.tree.selection_remove(self.tree.selection())

            def delete_selected(self):
                selected_items = self.tree.selection()
                for item in selected_items:
                    self.tree.delete(item)
                remaining_items = self.tree.get_children()
                self.count_label.config(text=f"{len(remaining_items)}张图片")
                if not remaining_items:
                    self.disable_edit_panel()

            def on_size_change(self, event):
                size = self.edit_size_entry.get()
                # 移除目标比例编辑框后的回调无需更新比例
                return

            def on_ratio_change(self, event):
                ratio_str = self.edit_ratio_entry.get()
                if ratio_str and ":" in ratio_str:
                    current_size = self.edit_size_entry.get()
                    if current_size:
                        if "×" in current_size:
                            current_width, current_height = map(int, current_size.split("×"))
                        elif "*" in current_size:
                            current_width, current_height = map(int, current_size.split("*"))
                        else:
                            return
                        ratio_width, ratio_height = map(float, ratio_str.split(":"))
                        if ratio_height != 0:
                            new_height = int(current_width * ratio_height / ratio_width)
                            new_size = f"{current_width}*{new_height}"
                            self.edit_size_entry.delete(0, tk.END)
                            self.edit_size_entry.insert(0, new_size)

            def apply_edit(self):
                selected_items = self.tree.selection()
                if not selected_items:
                    return
                new_format = self.edit_format_combo.get()
                new_size = self.edit_size_entry.get()
                new_quality = self.edit_quality_combo.get()
                new_mode = self.edit_mode_combo.get()
                new_output = self.edit_output_combo.get()
                for item in selected_items:
                    current_values = list(self.tree.item(item, "values"))
                    original_format = current_values[1]
                    original_size_kb = float(current_values[4].split(" ")[0])
                    original_dimensions = current_values[2]
                    if new_format:
                        current_values[5] = new_format
                    if new_size.strip():
                        current_values[6] = new_size
                    if new_quality:
                        current_values[7] = new_quality
                    if new_mode:
                        current_values[8] = new_mode
                    if new_output:
                        current_values[9] = new_output
                    estimated_size = self.calculate_estimated_size(
                        original_size_kb, original_format, current_values[5], original_dimensions, current_values[6], current_values[7]
                    )
                    current_values[10] = estimated_size
                    self.tree.item(item, values=current_values)

            def show_preview(self, image_path, x_root, y_root):
                if not image_path or not os.path.exists(image_path):
                    self.hide_preview()
                    return
                try:
                    thumb = self.preview_cache.get(image_path)
                    if thumb is None:
                        with Image.open(image_path) as img:
                            img_copy = img.copy()
                        img_copy.thumbnail((320, 320), Image.Resampling.LANCZOS)
                        thumb = ImageTk.PhotoImage(img_copy)
                        self.preview_cache[image_path] = thumb
                    if self.preview_win is None:
                        self.preview_win = tk.Toplevel(self.root)
                        self.preview_win.overrideredirect(True)
                        self.preview_label = ttk.Label(self.preview_win)
                        self.preview_label.pack()
                    self.preview_label.configure(image=thumb)
                    self.preview_label.image = thumb
                    sw = self.root.winfo_screenwidth()
                    sh = self.root.winfo_screenheight()
                    px = min(sw - 340, x_root + 20)
                    py = min(sh - 340, y_root + 20)
                    self.preview_win.geometry(f"+{px}+{py}")
                    self.preview_win.deiconify()
                except Exception:
                    self.hide_preview()

            def hide_preview(self):
                if self.preview_win is not None:
                    self.preview_win.withdraw()

            def on_tree_motion(self, event):
                row_id = self.tree.identify_row(event.y)
                if not row_id:
                    self.hide_preview()
                    self.last_hover_item = None
                    return
                if row_id == self.last_hover_item:
                    if self.preview_win is not None:
                        self.preview_win.geometry(f"+{event.x_root + 20}+{event.y_root + 20}")
                    return
                self.last_hover_item = row_id
                tags = self.tree.item(row_id, "tags")
                image_path = tags[0] if tags else None
                self.show_preview(image_path, event.x_root, event.y_root)

            def on_tree_leave(self, event):
                self.last_hover_item = None
                self.hide_preview()

            def execute_batch(self):
                from tkinter import filedialog, messagebox
                items = self.tree.get_children()
                if not items:
                    messagebox.showinfo("提示", "没有图片需要处理")
                    return
                total = len(items)
                success_count = 0
                failed_count = 0
                # 是否存在需要另存的项
                need_save_as = any(self.tree.item(i, "values")[9] == "另存" for i in items)
                export_dir = None
                if need_save_as:
                    export_dir = filedialog.askdirectory(title="选择导出目录")
                    if not export_dir:
                        messagebox.showinfo("提示", "未选择导出目录，操作取消")
                        return

                def prepare_image_for_format(img, fmt):
                    fmt_lower = fmt.lower()
                    if fmt_lower in ("jpg", "jpeg", "bmp"):
                        if img.mode in ("RGBA", "LA"):
                            background = Image.new("RGB", img.size, (255, 255, 255))
                            alpha = img.convert("RGBA")
                            background.paste(alpha, mask=alpha.split()[3])
                            return background
                        elif img.mode != "RGB":
                            return img.convert("RGB")
                        return img
                    elif fmt_lower == "gif":
                        return img.convert("P", palette=Image.ADAPTIVE)
                    elif fmt_lower == "png":
                        if img.mode in ("P", "LA"):
                            return img.convert("RGBA")
                        return img
                    elif fmt_lower == "ico":
                        # ICO 推荐使用 RGBA 以支持透明
                        if img.mode != "RGBA":
                            return img.convert("RGBA")
                        return img
                    elif fmt_lower in ("tiff", "tif"):
                        if img.mode in ("RGBA", "LA"):
                            return img.convert("RGBA")
                        elif img.mode not in ("RGB", "RGBA"):
                            return img.convert("RGB")
                        return img
                    return img

                def pillow_format(fmt_lower):
                    return {
                        'jpg': 'JPEG', 'jpeg': 'JPEG', 'png': 'PNG', 'webp': 'WEBP',
                        'gif': 'GIF', 'bmp': 'BMP', 'tiff': 'TIFF', 'tif': 'TIFF', 'ico': 'ICO',
                    }.get(fmt_lower)

                def process_item(item):
                    try:
                        values = self.tree.item(item, "values")
                        tags = self.tree.item(item, "tags")
                        original_path = tags[0] if tags else ""
                        if not original_path or not os.path.exists(original_path):
                            return False
                        filename = values[0]
                        original_format = values[1]
                        original_size = values[2]
                        target_format = values[5] or original_format
                        target_lower = target_format.lower()
                        fmt_name = pillow_format(target_lower) or 'PNG'
                        if fmt_name == 'PNG':
                            target_lower = 'png'
                        target_size = values[6]
                        output_mode = values[9] or "另存"
                        if "×" in original_size:
                            orig_width, orig_height = map(int, original_size.split("×"))
                        else:
                            orig_width, orig_height = map(int, original_size.split("*"))
                        if not target_size:
                            width, height = orig_width, orig_height
                            resize_needed = False
                        else:
                            if "×" in target_size:
                                width, height = map(int, target_size.split("×"))
                            elif "*" in target_size:
                                width, height = map(int, target_size.split("*"))
                            else:
                                width, height = orig_width, orig_height
                                resize_needed = False
                            resize_needed = not (width == orig_width and height == orig_height)
                        quality_str = values[7]
                        quality_num = int(quality_str.rstrip('%'))
                        mode = values[8] or "拉伸"
                        base_name = os.path.splitext(filename)[0]
                        # 输出路径根据“图片输出”列选择
                        if output_mode == "覆盖":
                            out_dir = os.path.dirname(original_path)
                            # 如果目标格式与原格式一致，直接覆盖原文件路径
                            if target_lower.lower() == original_format.lower():
                                output_path = original_path
                            else:
                                output_path = os.path.join(out_dir, f"{base_name}.{target_lower}")
                        else:
                            # 另存：保存到用户选择的导出目录
                            out_dir = export_dir or os.path.dirname(original_path)
                            output_path = os.path.join(out_dir, f"{base_name}.{target_lower}")
                        with Image.open(original_path) as img:
                            if resize_needed:
                                if mode == "拉伸":
                                    processed_img = img.resize((width, height), resample=Image.Resampling.LANCZOS)
                                else:
                                    img_width, img_height = img.size
                                    aspect_ratio = width / height
                                    current_ratio = img_width / img_height
                                    if current_ratio > aspect_ratio:
                                        new_width = int(img_height * aspect_ratio)
                                        left = (img_width - new_width) // 2
                                        right = left + new_width
                                        top = 0
                                        bottom = img_height
                                    else:
                                        new_height = int(img_width / aspect_ratio)
                                        top = (img_height - new_height) // 2
                                        bottom = top + new_height
                                        left = 0
                                        right = img_width
                                    cropped_img = img.crop((left, top, right, bottom))
                                    processed_img = cropped_img.resize((width, height), resample=Image.Resampling.LANCZOS)
                            else:
                                processed_img = img.copy()
                        processed_img = prepare_image_for_format(processed_img, target_lower)
                        orig_size_bytes = os.path.getsize(original_path)
                        try:
                            if fmt_name == 'JPEG':
                                jpeg_quality = max(10, min(95, int(quality_num * 0.95)))
                                subsampling = 2
                                while True:
                                    try:
                                        processed_img.save(output_path, format='JPEG', quality=jpeg_quality, optimize=True, subsampling=subsampling)
                                    except Exception:
                                        processed_img.save(output_path, format='JPEG', quality=jpeg_quality, subsampling=subsampling)
                                    out_bytes = os.path.getsize(output_path)
                                    if out_bytes <= orig_size_bytes * 1.05 or jpeg_quality <= 40:
                                        break
                                    jpeg_quality = max(40, jpeg_quality - 5)
                            elif fmt_name == 'PNG':
                                png_compress = max(0, min(9, int(quality_num * 0.09)))
                                processed_img.save(output_path, format='PNG', compress_level=png_compress)
                            elif fmt_name == 'WEBP':
                                webp_quality = max(10, min(100, quality_num))
                                while True:
                                    processed_img.save(output_path, format='WEBP', quality=webp_quality, method=6)
                                    out_bytes = os.path.getsize(output_path)
                                    if out_bytes <= orig_size_bytes * 1.05 or webp_quality <= 40:
                                        break
                                    webp_quality = max(40, webp_quality - 5)
                            elif fmt_name == 'GIF':
                                processed_img.save(output_path, format='GIF', optimize=True)
                            elif fmt_name == 'BMP':
                                processed_img.save(output_path, format='BMP')
                            elif fmt_name == 'TIFF':
                                processed_img.save(output_path, format='TIFF', compression='tiff_deflate')
                            elif fmt_name == 'ICO':
                                # 生成多尺寸 ICO，最大 256x256；保持居中与透明
                                base = processed_img.convert('RGBA')
                                w, h = base.size
                                side = max(w, h)
                                if w != h:
                                    canvas = Image.new('RGBA', (side, side), (0, 0, 0, 0))
                                    canvas.paste(base, ((side - w) // 2, (side - h) // 2))
                                else:
                                    canvas = base
                                # 统一生成 256 基准，Pillow 将按 sizes 重采样
                                canvas256 = canvas.resize((256, 256), resample=Image.Resampling.LANCZOS)
                                sizes = [(16, 16), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)]
                                canvas256.save(output_path, format='ICO', sizes=sizes)
                            else:
                                processed_img.save(output_path)
                        except Exception:
                            # 回退为 PNG，仍按输出模式选择保存位置
                            if output_mode == "覆盖":
                                out_dir = os.path.dirname(original_path)
                                output_path = os.path.join(out_dir, f"{base_name}.png")
                            else:
                                out_dir = export_dir or os.path.dirname(original_path)
                                output_path = os.path.join(out_dir, f"{base_name}.png")
                            processed_img.save(output_path, format='PNG')
                        # 若选择覆盖且目标扩展不同于原扩展，可选地移除旧文件
                        try:
                            if output_mode == "覆盖":
                                orig_ext = os.path.splitext(original_path)[1].lower().lstrip('.')
                                if orig_ext != target_lower and os.path.exists(original_path):
                                    try:
                                        os.remove(original_path)
                                    except Exception:
                                        pass
                        except Exception:
                            pass
                        return True
                    except Exception:
                        return False

                import threading
                # 禁用导出按钮，防止重复触发
                try:
                    self.execute_btn.config(state="disabled")
                except Exception:
                    pass

                def on_finish(succ, fail):
                    try:
                        messagebox.showinfo("批量处理完成", f"处理完成！成功: {succ}, 失败: {fail}, 总计: {total}")
                    finally:
                        try:
                            self.execute_btn.config(state="normal")
                        except Exception:
                            pass

                def run_batch():
                    local_success = 0
                    local_failed = 0
                    thread_count = max(1, int(self.thread_count_var.get()))
                    os.makedirs(export_dir, exist_ok=True)
                    if thread_count == 1:
                        for item in items:
                            ok = process_item(item)
                            local_success += 1 if ok else 0
                            local_failed += 0 if ok else 1
                    else:
                        with concurrent.futures.ThreadPoolExecutor(max_workers=thread_count) as ex:
                            futures = [ex.submit(process_item, item) for item in items]
                            for fut in concurrent.futures.as_completed(futures):
                                ok = fut.result()
                                local_success += 1 if ok else 0
                                local_failed += 0 if ok else 1
                    # 在主线程显示结果并恢复按钮
                    self.root.after(0, lambda: on_finish(local_success, local_failed))

                threading.Thread(target=run_batch, daemon=True).start()


if __name__ == "__main__":
    theme = get_system_theme()
    root = ttkb.Window(themename=theme)
    app = BatchFormatTool(root, theme_name=theme)
    root.mainloop()