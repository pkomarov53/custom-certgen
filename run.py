import os
import random
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from PIL import Image, ImageDraw, ImageFont, ImageTk

class CertificateApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Генерация сертификатов")

        self.root.geometry("1250x800")
        self.root.minsize(1100, 700)
        
        self.FONT_REGULAR = "templates/Montserrat-SemiBoldItalic.ttf"
        self.FONT_BOLD = "templates/Montserrat-Medium.ttf"
        
        self.labels_map = {
            "name": "ФИО студента",
            "type": "Сопроводительный текст",
            "course": "Название курса",
            "hours": "Объем часов"
        }
        
        # Начальная конфигурация
        self.config = {
            "name": {"text": "Иванов Иван Иванович", "size": 34, "y_pos": 285, "color": "black", "font": self.FONT_REGULAR},
            "type": {"text": "Успешно завершил(а)", "size": 14, "y_pos": 325, "color": "#2b2b2b", "font": self.FONT_REGULAR},
            "course": {"text": "Основы стресс–менеджмента и профилактика выгорания", "size": 28, "y_pos": 360, "color": "black", "font": self.FONT_BOLD},
            "hours": {"text": "в объеме 144 ак. часов", "size": 16, "y_pos": 395, "color": "#2b2b2b", "font": self.FONT_REGULAR}
        }
        
        self.template_path = None
        self.template_image = None
        self.students = []
        
        self.setup_ui()

        def Сopy_text(event):
            try:
                text = event.widget.selection_get()
                self.root.clipboard_clear()
                self.root.clipboard_append(text)
            except tk.TclError:
                pass
            return "break"

        def paste_text(event):
            try:
                text = self.root.clipboard_get()

                if event.widget.selection_present():
                    event.widget.delete(tk.SEL_FIRST, tk.SEL_LAST)
                
                current_pos = event.widget.index(tk.INSERT)
                event.widget.insert(current_pos, text)
                
                for key, entry in self.entries.items():
                    if entry == event.widget:
                        self.update_text(key, entry.get())
                        break
            except tk.TclError:
                pass
            return "break"

        def select_all(event):
            event.widget.select_range(0, tk.END)
            event.widget.icursor(tk.END)
            return "break"

        for widget in (self.root,):
            for modifier in ("Control", "Command"):
                widget.bind_class("Entry", f"<{modifier}-a>", select_all)
                widget.bind_class("Entry", f"<{modifier}-c>", Сopy_text)
                widget.bind_class("Entry", f"<{modifier}-v>", paste_text)
        
    def setup_ui(self):
        # Главный контейнер
        main_frame = ttk.Frame(self.root, padding="15")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Левая колонка для настроек
        left_column = ttk.Frame(main_frame, width=460)
        left_column.pack(side=tk.LEFT, fill=tk.Y, expand=False, padx=(0, 15))
        left_column.pack_propagate(False)
        
        # Правая колонка для превью
        right_column = ttk.LabelFrame(main_frame, text=" Предварительный просмотр ", padding="10")
        right_column.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        # Холст для превью
        self.preview_canvas = tk.Canvas(right_column, bg="#eef2f3", highlightthickness=0)
        self.preview_canvas.pack(fill=tk.BOTH, expand=True)
        self.preview_canvas.bind("<Configure>", lambda event: self.update_preview())
        
        self.btn_run = tk.Button(
            left_column, 
            text="Создать сертификаты", 
            font=("Arial", 11, "bold"), 
            bg="#2ecc71", 
            fg="white", 
            activebackground="#27ae60", 
            activeforeground="white",
            command=self.generate_all
        )
        self.btn_run.pack(side=tk.BOTTOM, fill=tk.X, pady=(10, 0), ipady=12)
        
        scroll_canvas = tk.Canvas(left_column, highlightthickness=0)
        scrollbar = ttk.Scrollbar(left_column, orient="vertical", command=scroll_canvas.yview)
        
        scrollable_frame = ttk.Frame(scroll_canvas)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: scroll_canvas.configure(scrollregion=scroll_canvas.bbox("all"))
        )
        
        canvas_window = scroll_canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        scroll_canvas.bind('<Configure>', lambda e: scroll_canvas.itemconfig(canvas_window, width=e.width))
        
        scroll_canvas.configure(yscrollcommand=scrollbar.set)
        
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        scroll_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        def _on_mousewheel(event):
            scroll_canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")
            
        scroll_canvas.bind_all("<MouseWheel>", _on_mousewheel)
        
        files_frame = ttk.LabelFrame(scrollable_frame, text=" Загрузка шаблона и списка ", padding="10")
        files_frame.pack(side=tk.TOP, fill=tk.X, pady=(0, 10))
        
        self.btn_tpl = ttk.Button(files_frame, text=" Выбрать картинку-шаблон ", command=self.load_template)
        self.btn_tpl.pack(fill=tk.X, pady=3)
        self.lbl_tpl_status = ttk.Label(files_frame, text="❌ Шаблон не выбран", foreground="red")
        self.lbl_tpl_status.pack(anchor=tk.W, pady=(0, 5))
        
        self.btn_std = ttk.Button(files_frame, text=" Загрузить список студентов (.txt) ", command=self.load_students)
        self.btn_std.pack(fill=tk.X, pady=3)
        self.lbl_std_status = ttk.Label(files_frame, text="❌ Список студентов не загружен", foreground="red")
        self.lbl_std_status.pack(anchor=tk.W, pady=(0, 5))
        
        
        
        text_frame = ttk.LabelFrame(scrollable_frame, text=" Изменение текста надписей ", padding="10")
        text_frame.pack(side=tk.TOP, fill=tk.X, pady=(0, 10))
        
        self.entries = {}
        for key in ["type", "course", "hours"]:
            ttk.Label(text_frame, text=f"{self.labels_map[key]}:").pack(anchor=tk.W)
            entry = ttk.Entry(text_frame)
            entry.insert(0, self.config[key]["text"])
            entry.pack(fill=tk.X, pady=(0, 8))
            entry.bind("<KeyRelease>", lambda event, k=key, e=entry: self.update_text(k, e.get()))
            self.entries[key] = entry
            
        style_frame = ttk.LabelFrame(scrollable_frame, text="Положение и размеры ", padding="10")
        style_frame.pack(side=tk.TOP, fill=tk.X, pady=(0, 10))
        
        self.y_sliders = {}
        self.size_sliders = {}
        self.y_val_labels = {}
        self.size_val_labels = {}
        
        for key in ["name", "type", "course", "hours"]:
            group_label = ttk.Label(style_frame, text=self.labels_map[key], font=("Arial", 10, "bold"))
            group_label.pack(anchor=tk.W, pady=(5, 1))
            
            y_row = ttk.Frame(style_frame)
            y_row.pack(fill=tk.X, pady=1)
            ttk.Label(y_row, text="Высота:", width=12).pack(side=tk.LEFT)
            y_slider = ttk.Scale(y_row, from_=10, to_=1000, orient=tk.HORIZONTAL, command=lambda val, k=key: self.update_y_pos(k, val))
            y_slider.set(self.config[key]["y_pos"])
            y_slider.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)
            self.y_sliders[key] = y_slider
            
            y_val = ttk.Label(y_row, text=f"{int(self.config[key]['y_pos'])} px", width=8, anchor=tk.E)
            y_val.pack(side=tk.RIGHT)
            self.y_val_labels[key] = y_val
            
            size_row = ttk.Frame(style_frame)
            size_row.pack(fill=tk.X, pady=(1, 6))
            ttk.Label(size_row, text="Размер:", width=12).pack(side=tk.LEFT)
            size_slider = ttk.Scale(size_row, from_=8, to_=100, orient=tk.HORIZONTAL, command=lambda val, k=key: self.update_font_size(k, val))
            size_slider.set(self.config[key]["size"])
            size_slider.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)
            self.size_sliders[key] = size_slider
            
            size_val = ttk.Label(size_row, text=f"{int(self.config[key]['size'])} pt", width=8, anchor=tk.E)
            size_val.pack(side=tk.RIGHT)
            self.size_val_labels[key] = size_val
        
    def load_template(self):
        filepath = filedialog.askopenfilename(filetypes=[("Изображения шаблонов", "*.png *.jpg *.jpeg")])
        if filepath:
            self.template_path = filepath
            self.template_image = Image.open(filepath)
            
            for slider in self.y_sliders.values():
                slider.config(to=self.template_image.height)
                
            filename = os.path.basename(filepath)
            self.lbl_tpl_status.config(text=f"✅ Загружен: {filename}", foreground="green")
            self.update_preview()
            
    def load_students(self):
        filepath = filedialog.askopenfilename(filetypes=[("Текстовые списки", "*.txt")])
        if filepath:
            try:
                with open(filepath, "r", encoding="utf-8") as file:
                    self.students = [line.strip() for line in file if line.strip()]
                    
                self.lbl_std_status.config(text=f"✅ Строк загружено: {len(self.students)}", foreground="green")
            except Exception as e:
                messagebox.showerror("Ошибка чтения", f"Убедитесь, что кодировка файла — UTF-8.\nОшибка: {e}")

    def update_text(self, key, value):
        self.config[key]["text"] = value
        self.update_preview()
        
    def update_y_pos(self, key, value):
        val_int = int(float(value))
        self.config[key]["y_pos"] = val_int
        if hasattr(self, 'y_val_labels') and key in self.y_val_labels:
            self.y_val_labels[key].config(text=f"{val_int} px")
        self.update_preview()
        
    def update_font_size(self, key, value):
        val_int = int(float(value))
        self.config[key]["size"] = val_int
        if hasattr(self, 'size_val_labels') and key in self.size_val_labels:
            self.size_val_labels[key].config(text=f"{val_int} pt")
        self.update_preview()
        
    def get_font(self, font_path, size):
        try:
            return ImageFont.truetype(font_path, size)
        except OSError:
            return ImageFont.load_default()

    def update_preview(self):
        if not hasattr(self, 'preview_canvas'):
            return
            
        if not self.template_image:
            self.preview_canvas.delete("all")
            canvas_width = self.preview_canvas.winfo_width()
            canvas_height = self.preview_canvas.winfo_height()
            self.preview_canvas.create_text(
                canvas_width // 2,
                canvas_height // 2,
                text="Здесь будет отображаться готовый сертификат\n\nПожалуйста, выберите файл шаблона слева",
                justify=tk.CENTER, font=("Arial", 11), fill="#7f8c8d"
            )
            return
            
        img_copy = self.template_image.copy()
        draw = ImageDraw.Draw(img_copy)
        
        for key, cfg in self.config.items():
            font = self.get_font(cfg["font"], cfg["size"])
            x = img_copy.width // 2
            y = cfg["y_pos"]
            draw.text((x, y), cfg["text"], font=font, fill=cfg["color"], align="center", anchor="mm")
            
        canvas_width = self.preview_canvas.winfo_width()
        canvas_height = self.preview_canvas.winfo_height()
        
        if canvas_width > 20 and canvas_height > 20:
            img_copy.thumbnail((canvas_width, canvas_height), Image.Resampling.LANCZOS)
            
        self.preview_tk = ImageTk.PhotoImage(img_copy)
        self.preview_canvas.delete("all")
        self.preview_canvas.create_image(canvas_width//2, canvas_height//2, image=self.preview_tk, anchor=tk.CENTER)

    def generate_all(self):
        if not self.template_path:
            messagebox.showwarning("Пропущен шаг", "Вы не выбрали фоновое изображение для сертификата.")
            return
        if not self.students:
            messagebox.showwarning("Пропущен шаг", "Список студентов пуст. Пожалуйста, загрузите корректный .txt файл.")
            return
            
        output_dir = "generated_certificates"
        os.makedirs(output_dir, exist_ok=True)
        
        success_count = 0
        original_name = self.config["name"]["text"]
        
        for name in self.students:
            try:
                img = Image.open(self.template_path)
                draw = ImageDraw.Draw(img)
                
                self.config["name"]["text"] = name
                
                for key, cfg in self.config.items():
                    font = self.get_font(cfg["font"], cfg["size"])
                    x = img.width // 2
                    y = cfg["y_pos"]
                    draw.text((x, y), cfg["text"], font=font, fill=cfg["color"], align="center", anchor="mm")
                
                safe_name = name.replace(" ", "_")
                cert_id = random.randint(100000, 999999)
                filepath = os.path.join(output_dir, f"{safe_name}_{cert_id}.png")
                
                img.save(filepath)
                success_count += 1
            except Exception as e:
                print(f"Ошибка при обработке строки {name}: {e}")
                
        self.config["name"]["text"] = original_name
        
        messagebox.showinfo(
            "Успешное завершение", 
            f"Создано документов: {success_count}.\n\nОни сохранены в рабочую папку: {output_dir}"
        )

if __name__ == "__main__":
    root = tk.Tk()
    app = CertificateApp(root)
    root.update()
    app.update_preview()
    root.mainloop()