"""Basic provider setup with optional capabilities, secure headers and explicit calls."""
from __future__ import annotations
import json
import time
import tkinter as tk
from dataclasses import asdict
from tkinter import ttk, filedialog, simpledialog, messagebox
from ai_core.analyzer import local_qwen_enabled, configure_analyzer, get_analyzer, is_configured, reset_analyzer
from ai_core.providers.openai_compatible import CaptureOpenAIAnalyzer
from ai_core.providers.local_qwen import LocalQwenAnalyzer
from secure_wave.ai.config_import import read_config, import_provider
from secure_wave.ai.credentials import delete_key, read_key, read_headers, store_key, store_headers
from secure_wave.ai.provider import OpenAICompatible, ProviderSettings, ProviderError, origin, validate_headers
from gui.folders import open_folder
from application.wifi_evidence.storage import prepare_root
from gui.components import Tooltip, detail_dialog, text_dialog, tree
from gui.design import FONT
from gui.pages.workspace_design import WHITE, WorkspacePage, auto_scrollbar, button, line
from secure_wave.infrastructure.processes import dependency_status

PROTOCOLS={"Chat Completions API":"chat_completions","Responses API":"responses"}
HINTS={
 "name":"Tên để bạn nhận biết dịch vụ. Khi lưu, ứng dụng chưa gửi yêu cầu.",
 "api_protocol":"Chọn giao thức mà nhà cung cấp hỗ trợ. Ứng dụng không tự đổi giao thức.",
 "base_url":"Địa chỉ gốc của API, ví dụ https://provider.example/v1. Luôn kiểm tra chứng chỉ TLS.",
 "model":"Nhập mã mô hình hoặc tải danh sách. Có tên trong danh sách chưa bảo đảm bạn có quyền dùng mô hình.",
 "model_catalog_url":"Địa chỉ lấy danh sách mô hình. Nếu khác máy chủ, ứng dụng sẽ xin xác nhận trước khi gửi thông tin xác thực.",
 "timeout":"Thời gian chờ từ 1 đến 180 giây. Yêu cầu quá hạn vẫn có thể bị tính phí.",
 "temperature":"Chỉ gửi khi bạn bật tùy chọn và mô hình hỗ trợ.",
 "max_output_tokens":"Giới hạn số token trả về. Tham số cụ thể phụ thuộc vào giao thức API đã chọn.",
 "token_parameter":"Với Chat Completions, chọn tham số giới hạn token theo tài liệu của nhà cung cấp.",
 "response_format":"Chỉ bật định dạng JSON có ràng buộc nếu mô hình hỗ trợ.",
 "retries":"Chỉ thử lại tối đa một lần khi lấy danh sách. Không tự động gửi lại yêu cầu phân tích.",
 "stream":"Nhận từng phần phản hồi qua SSE nếu dịch vụ hỗ trợ. Mặc định tắt."}


class SettingsPage(WorkspacePage):
    def __init__(self, parent, app):
        super().__init__(parent, app, "Cài đặt", "Chẩn đoán", self.diagnostics)
        self.general = self.tab("AI và lưu trữ")
        self.api = self.tab("API bên ngoài")
        self._setup_general()
        self._setup_api()
        self.tabs.bind("<<NotebookTabChanged>>", self._tab_changed)
        self.bind("<Unmap>", lambda _: self._mask_key(), add="+")
        self.general.bind("<Configure>", self._fit_general)
        self.resize_content(0)
        self.refresh()

    def _setup_general(self):
        self.provider_header = tk.Frame(self.general, bg=WHITE)
        self.provider_header.pack(fill="x")
        ttk.Label(self.provider_header, text="Phân tích bằng AI", style="Title.Panel.TLabel").pack(side="left")
        self.mode_label = tk.Label(self.provider_header, bg="#E7F2FF", fg="#0759B5", padx=13, pady=5)
        self.mode_label.pack(side="right")
        self.capture_ai_status = ttk.Label(self.general, style="Note.Panel.TLabel", justify="left")
        self.capture_ai_status.pack(anchor="w", pady=(8, 0))
        self.provider_actions = tk.Frame(self.general, bg=WHITE)
        self.provider_actions.pack(fill="x")
        self.local_button = button(self.provider_actions, "Bật Qwen trên máy", self.enable_local_qwen, "main")
        self.api_button = button(self.provider_actions, "Dùng API đã lưu", self.enable_capture_ai)
        self.off_button = button(self.provider_actions, "Tắt AI phiên này", self.disable_capture_ai)
        self.divider = line(self.general)
        self.divider.pack(fill="x")
        ttk.Label(self.general, text="Thư mục lưu kết quả", style="Title.Panel.TLabel").pack(anchor="w")
        self.storage_note = ttk.Label(self.general, style="Note.Panel.TLabel", justify="left",
                                      text="Thay đổi này áp dụng cho các phiên mới. Bạn vẫn xem được các phiên cũ trong Lịch sử.")
        self.storage_note.pack(anchor="w", pady=(8, 0))
        self.storage_path = tk.StringVar()
        self.path_entry = ttk.Entry(self.general, textvariable=self.storage_path, state="readonly", style="Panel.TEntry")
        self.path_entry.pack(fill="x")
        self.storage_actions = tk.Frame(self.general, bg=WHITE)
        self.storage_actions.pack(fill="x")
        for title, command, kind in (("Chọn thư mục", self.browse_storage, "main"),
                                      ("Mở thư mục", self.open_storage, "tool"),
                                      ("Khôi phục mặc định", self.restore_storage, "tool")):
            button(self.storage_actions, title, command, kind).pack(side="left", padx=(0, 8))

    def _setup_api(self):
        self.api_footer = tk.Frame(self.api, bg=WHITE)
        self.api_footer.pack(side="bottom", fill="x")
        line(self.api_footer).pack(fill="x", pady=(9, 10))
        button(self.api_footer, "Lưu API", self.save, "main").pack(side="right", padx=(8, 0))
        button(self.api_footer, "Thử kết nối", self.test).pack(side="right")
        button(self.api_footer, "Nhập cấu hình", self.import_config).pack(side="left")

        outer = tk.Frame(self.api, bg=WHITE)
        outer.pack(fill="both", expand=True)
        outer.columnconfigure(0, weight=1)
        outer.rowconfigure(0, weight=1)
        self.canvas = tk.Canvas(outer, highlightthickness=0, bg=WHITE, width=1, height=1)
        self.canvas.grid(row=0, column=0, sticky="nsew")
        scrollbar = ttk.Scrollbar(outer, orient="vertical", command=self.canvas.yview)
        scrollbar.grid(row=0, column=1, sticky="ns")
        self.canvas.configure(yscrollcommand=auto_scrollbar(scrollbar))
        form = self.api_form = tk.Frame(self.canvas, bg=WHITE)
        window = self.canvas.create_window((0, 0), window=form, anchor="nw")
        form.bind("<Configure>", lambda _: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self.canvas.bind("<Configure>", lambda e: self.canvas.itemconfigure(window, width=e.width))
        self.values = {}
        self.controls = {}
        self.headers = read_headers()
        self.headers_changed = False
        existing = asdict(ProviderSettings(**(self.app.service.repository.provider_settings() or {})))
        self.saved_base = existing["base_url"]
        self.api_note = ttk.Label(form, text="Chỉ cần thiết khi dùng dịch vụ bên ngoài. Qwen trên máy không cần khóa API.",
                                  style="Note.Panel.TLabel")
        self.api_note.grid(row=0, column=0, columnspan=2, sticky="w", padx=6, pady=(2, 10))
        for row, (name, label) in enumerate((("name", "Tên dịch vụ"), ("api_protocol", "Giao thức API"),
                                              ("base_url", "Địa chỉ gốc API")), 1):
            self.add_field(form, row, name, label, existing[name], list(PROTOCOLS) if name == "api_protocol" else None)
        self.key = tk.StringVar()
        ttk.Label(form, text="Khóa API", style="Panel.TLabel").grid(row=4, column=0, sticky="w", padx=6, pady=6)
        keyrow = tk.Frame(form, bg=WHITE)
        keyrow.grid(row=4, column=1, sticky="ew", padx=6)
        self.key_entry = ttk.Entry(keyrow, textvariable=self.key, show="*", style="Panel.TEntry")
        self.key_entry.pack(side="left", fill="x", expand=True)
        self.reveal_button = button(keyrow, "Hiện khóa", self._toggle_key)
        self.reveal_button.pack(side="right", padx=(8, 0))
        Tooltip(self.key_entry, "Để trống nếu muốn giữ khóa đã lưu của cùng dịch vụ. Khóa không lưu trong SQLite.")
        modelrow = tk.Frame(form, bg=WHITE)
        modelrow.grid(row=5, column=1, sticky="ew", padx=6)
        ttk.Label(form, text="Mã mô hình", style="Panel.TLabel").grid(row=5, column=0, sticky="w", padx=6)
        self.values["model"] = tk.StringVar(value=existing["model"])
        model = self.controls["model"] = ttk.Combobox(modelrow, textvariable=self.values["model"],
                                                       style="Panel.TCombobox", width=10)
        model.pack(side="left", fill="x", expand=True, pady=6)
        Tooltip(model, HINTS["model"])
        button(modelrow, "Danh sách mô hình", self.fetch).pack(side="right", padx=(8, 0))
        self.persist = tk.BooleanVar(value=False)
        ttk.Checkbutton(form, text="Ghi nhớ khóa API và các trường HTTP tùy chỉnh", style="Panel.TCheckbutton",
                        variable=self.persist).grid(row=6, column=0, columnspan=2, sticky="w", padx=6, pady=7)
        self.key_note = ttk.Label(form, style="Note.Panel.TLabel",
                                  text="Nếu kho thông tin xác thực của Windows không khả dụng, khóa chỉ được giữ trong phiên này.")
        self.key_note.grid(row=7, column=0, columnspan=2, sticky="w", padx=6)
        self.advanced_open = False
        self.toggle = button(form, "Hiện cài đặt nâng cao", self.toggle_advanced)
        self.toggle.grid(row=8, column=0, columnspan=2, sticky="w", padx=6, pady=12)
        self.advanced = tk.Frame(form, bg=WHITE)
        self.advanced.grid(row=9, column=0, columnspan=2, sticky="ew")
        self.advanced.grid_remove()
        advanced = [("model_catalog_url", "Địa chỉ danh sách mô hình", None), ("timeout", "Thời gian chờ (giây)", None),
                    ("temperature", "Nhiệt độ (temperature)", None), ("send_temperature", "Gửi tham số nhiệt độ", ["False", "True"]),
                    ("max_output_tokens", "Số token đầu ra tối đa", None),
                    ("token_parameter", "Tham số giới hạn token", ["omit", "max_completion_tokens", "max_tokens"]),
                    ("response_format", "Định dạng phản hồi", ["prompt-only", "json_object", "json_schema"]),
                    ("stream", "Nhận phản hồi từng phần (SSE)", ["False", "True"]),
                    ("retries", "Số lần thử lại khi tải danh sách", ["0", "1"])]
        for row, (name, label, choices) in enumerate(advanced):
            self.add_field(self.advanced, row, name, label, existing[name], choices)
        button(self.advanced, "Sửa các trường HTTP", self.edit_headers).grid(row=10, column=0, sticky="w", padx=6, pady=8)
        self.header_label = ttk.Label(self.advanced, style="Note.Panel.TLabel", wraplength=330)
        self.header_label.grid(row=10, column=1, sticky="w", padx=6)
        self.header_permission = tk.BooleanVar(value=existing["custom_headers_confirmed"])
        ttk.Checkbutton(self.advanced, text="Dịch vụ cho phép các trường HTTP này. Tôi đồng ý gửi đến địa chỉ đã chọn.",
                        style="Panel.TCheckbutton", variable=self.header_permission).grid(
                            row=11, column=0, columnspan=2, sticky="w", padx=6, pady=5)
        self.header_note = ttk.Label(self.advanced, style="Note.Panel.TLabel",
                                     text="Giá trị các trường được bảo vệ như khóa API. Chỉ dùng trường nhận dạng ứng dụng khi được phép.")
        self.header_note.grid(row=12, column=0, columnspan=2, sticky="w", padx=6, pady=4)
        button(self.advanced, "Xóa cấu hình API đã lưu", self.reset, "delete").grid(
            row=13, column=0, columnspan=2, sticky="w", padx=6, pady=12)
        form.columnconfigure(1, weight=1)
        self.advanced.columnconfigure(1, weight=1)
        self.values["api_protocol"].trace_add("write", lambda *_: self.protocol_changed())
        self.protocol_changed()
        self.header_summary()
        self._bind_scroll(self.canvas)

    def _bind_scroll(self, widget):
        # Bind only this form. Other tabs and open combo lists keep their own scrolling.
        if not isinstance(widget, ttk.Combobox):
            for sequence in ("<MouseWheel>", "<Button-4>", "<Button-5>"):
                widget.bind(sequence, self._wheel, add="+")
        widget.bind("<FocusIn>", self._show_field, add="+")
        for child in widget.winfo_children():
            self._bind_scroll(child)

    def _wheel(self, event):
        if self.canvas.yview() != (0.0, 1.0):
            self.canvas.yview_scroll(-1 if event.num == 4 or event.delta > 0 else 1, "units")
        return "break"

    def _show_field(self, event):
        field = event.widget
        if field is self.canvas:
            return
        top = field.winfo_rooty() - self.canvas.winfo_rooty()
        bottom = top + field.winfo_height()
        limit = self.canvas.winfo_height()
        if top < 0 or bottom > limit:
            delta = top - 6 if top < 0 else bottom - limit + 6
            self.canvas.yview_moveto((self.canvas.canvasy(0) + delta) / max(1, self.api_form.winfo_height()))

    def _toggle_key(self):
        self._mask_key(not bool(self.key_entry.cget("show")))

    def _mask_key(self, hide=True):
        self.key_entry.configure(show="*" if hide else "")
        self.reveal_button.configure(text="Hiện khóa" if hide else "Ẩn khóa")

    def _tab_changed(self, event=None):
        self._mask_key()
        self._fit_general()

    def _fit_general(self, event=None):
        general = self.tabs.select() == str(self.general)
        self.tabs.pack_configure(expand=not general)
        if general:
            self.tabs.configure(height=self.general.winfo_reqheight())

    def resize_content(self, tier):
        gap = 18 + 4 * tier
        self.general.configure(padx=gap + 5, pady=gap + 6)
        self.api.configure(padx=gap, pady=gap)
        self.mode_label.configure(font=(FONT, 10 + tier, "bold"))
        self.provider_actions.pack_configure(pady=(gap, 0))
        self.divider.pack_configure(pady=gap + 6)
        self.path_entry.pack_configure(pady=(gap, gap - 3))
        for field in (self.path_entry, self.key_entry, *self.controls.values()):
            field.configure(font=(FONT, 10 + tier))
        for note in (self.capture_ai_status, self.storage_note, self.api_note, self.key_note, self.header_note):
            note.configure(wraplength=640 + 100 * tier)
        self.header_label.configure(wraplength=330 + tier * 65)
        self._fit_general()

    def refresh(self):
        try:
            self.storage_path.set(str(self.app.assessment_storage.location))
        except (OSError, ValueError) as exc:
            self.storage_path.set(f"Không đọc được cấu hình lưu trữ · {exc}")
        self.capture_ai_label()

    def capture_ai_label(self):
        self.app.update_model_badge()
        local = local_qwen_enabled()
        remote = not local and is_configured()
        mode = f"Qwen3-1.7B  ·  {get_analyzer().device_label}" if local else "API bên ngoài" if remote else "AI đang tắt"
        self.mode_label.configure(text=mode)
        self.capture_ai_status.configure(text=(
            "Qwen tự phân tích trên máy sau khi thu dữ liệu. Không cần khóa API." if local
            else "Bạn cần xác nhận trước mỗi lần gửi dữ liệu đến dịch vụ bên ngoài." if remote
            else "Các phiên đánh giá vẫn được lưu. Bật Qwen để tự động phân tích trên máy."
        ))
        saved = bool(self.app.service.repository.provider_settings())
        self.api_button.configure(text="Dùng API đã lưu" if saved else "Thiết lập API",
                                  command=self.enable_capture_ai if saved else lambda: self.tabs.select(self.api))
        for control, visible in ((self.local_button, not local), (self.api_button, not remote),
                                 (self.off_button, local or remote)):
            control.pack_forget()
            if visible:
                control.pack(side="left", padx=(0, 8))

    def enable_capture_ai(self):
        if not self.editable():
            return
        try:
            saved = self.app.service.repository.provider_settings()
            key = read_key("configured-provider")
            if not saved or not key:
                raise ValueError("Hãy lưu cài đặt dịch vụ và khóa API trước khi bật phân tích AI.")
            config = ProviderSettings(**saved)
            config.validate()
            analyzer = CaptureOpenAIAnalyzer(config, key, custom_headers=read_headers())
            if not text_dialog(self, "Bật phân tích AI",
                               f"Dịch vụ · {config.name}\nMô hình · {config.model}\nĐịa chỉ · {config.endpoint}\n\n"
                               "Sau khi lưu, ứng dụng sẽ gửi phần dữ liệu đã chọn cho dịch vụ này. "
                               "Yêu cầu có thể phát sinh chi phí.", confirm=True):
                return
            configure_analyzer(analyzer)
            self.app.settings_capture_analyzer = analyzer
            self.capture_ai_label()
        except Exception as exc:
            messagebox.showerror("Phân tích AI", str(exc), parent=self)

    def disable_capture_ai(self):
        if self.editable():
            reset_analyzer()
            self.app.settings_capture_analyzer = None
            self.capture_ai_label()

    def enable_local_qwen(self):
        if not self.editable():
            return
        if local_qwen_enabled():
            self.capture_ai_label()
            return
        try:
            analyzer = LocalQwenAnalyzer.from_environment()
            if not text_dialog(self, "Bật Qwen trên máy",
                               f"Mô hình · Qwen3-1.7B + LoRA\nThiết bị · {analyzer.device_label}\n"
                               f"Giới hạn đầu ra · {analyzer.max_new_tokens} token\n\n"
                               "Qwen sẽ tự phân tích dữ liệu quảng bá sau khi lưu. Dữ liệu được xử lý trên máy.",
                               confirm=True):
                return
            configure_analyzer(analyzer)
            self.app.settings_capture_analyzer = analyzer
            self.capture_ai_label()
        except Exception as exc:
            messagebox.showerror("Qwen trên máy", str(exc), parent=self)

    def clear_settings_capture_ai(self):
        if get_analyzer() is getattr(self.app, "settings_capture_analyzer", None):
            self.disable_capture_ai()

    def browse_storage(self):
        if not self.editable():
            return
        folder = filedialog.askdirectory(parent=self, title="Chọn thư mục lưu hồ sơ")
        if folder:
            self.update_storage(lambda: self.app.assessment_storage.select(folder))

    def restore_storage(self):
        if self.editable():
            self.update_storage(self.app.assessment_storage.restore_default)

    def update_storage(self, change):
        try:
            location = change()
            self.storage_path.set(str(location))
            self.status.set("Đã lưu thư mục chứa hồ sơ.")
        except (OSError, ValueError) as exc:
            messagebox.showerror("Lưu trữ hồ sơ", str(exc), parent=self)

    def open_storage(self):
        try:
            open_folder(prepare_root(self.app.assessment_storage.location))
        except (OSError, ValueError) as exc:
            messagebox.showerror("Lưu trữ hồ sơ", str(exc), parent=self)

    def add_field(self,parent,row,name,label,value,choices=None):
        ttk.Label(parent,text=label,style="Panel.TLabel").grid(row=row,column=0,sticky="w",padx=6,pady=5)
        if name=="api_protocol":value=next(k for k,v in PROTOCOLS.items() if v==value)
        var=tk.StringVar(value=str(value));self.values[name]=var
        widget = (ttk.Entry(parent, textvariable=var, style="Panel.TEntry") if choices is None else
                  ttk.Combobox(parent, textvariable=var, values=choices, state="readonly", style="Panel.TCombobox"))
        widget.grid(row=row,column=1,sticky="ew",padx=6,pady=5);self.controls[name]=widget
        Tooltip(widget,HINTS.get(name,"Chỉ bật nếu dịch vụ và mô hình hỗ trợ tham số này."))

    def toggle_advanced(self):
        self.advanced_open=not self.advanced_open
        (self.advanced.grid if self.advanced_open else self.advanced.grid_remove)()
        self.toggle.configure(text="Ẩn cài đặt nâng cao" if self.advanced_open else "Hiện cài đặt nâng cao")
        self.after_idle(self._scroll_to_options)

    def _scroll_to_options(self):
        self.canvas.update_idletasks()
        top = self.toggle.winfo_y() - 8 if self.advanced_open else 0
        self.canvas.yview_moveto(max(0, top) / max(1, self.api_form.winfo_height()))

    def protocol_changed(self):
        responses=self.values["api_protocol"].get()=="Responses API"
        self.controls["token_parameter"].configure(state="disabled" if responses else "readonly")
        if responses:self.values["token_parameter"].set("omit")

    def header_summary(self):
        self.header_label.configure(text=", ".join(name+": ********" for name in self.headers) or "Chưa có trường HTTP tùy chỉnh")

    def config(self,require_model=True):
        values={k:v.get().strip() for k,v in self.values.items()}
        values["api_protocol"]=PROTOCOLS[values["api_protocol"]]
        for key in ("timeout","max_output_tokens","retries"):values[key]=int(values[key])
        values["temperature"]=float(values["temperature"])
        for key in ("stream","send_temperature"):values[key]=values[key]=="True"
        values.update(custom_header_names=list(self.headers),custom_headers_confirmed=self.header_permission.get())
        config=ProviderSettings(**values);config.validate(require_model=require_model)
        if self.headers and not config.custom_headers_confirmed:raise ValueError("Kiểm tra cài đặt nâng cao và xác nhận dịch vụ cho phép dùng các trường HTTP tùy chỉnh.")
        return config

    def client(self,config):
        same_origin=origin(self.saved_base)==origin(config.base_url)
        key=self.key.get() or (read_key("configured-provider") if same_origin else None)
        if not key:raise ValueError("Nhập khóa API cho địa chỉ này. Khóa đã lưu sẽ không được dùng cho máy chủ khác.")
        return OpenAICompatible(config,key,custom_headers=self.headers)

    def save(self):
        if not self.editable():return
        try:
            config=self.config();self.client(config) if self.key.get() or read_key("configured-provider") else None
            if origin(config.base_url)!=origin(self.saved_base):delete_key("configured-provider");delete_key("configured-provider-headers")
            storage="Giữ khóa cũ"
            if self.key.get():storage=store_key("configured-provider",self.key.get(),self.persist.get());self.key.set("")
            header_storage=store_headers(self.headers,self.persist.get())
            self.app.service.repository.save_settings(asdict(config));self.saved_base=config.base_url
            self.clear_settings_capture_ai()
            self.capture_ai_label()
            self._mask_key()
            self.status.set("Đã lưu cài đặt. Khóa · "+storage+". Trường HTTP · "+header_storage+".")
        except Exception as exc:messagebox.showerror("Cài đặt",str(exc),parent=self)

    def request_confirm(self,config,title,endpoint):
        return text_dialog(self,title,f"Dịch vụ · {config.name}\nGiao thức · {self.values['api_protocol'].get()}\nMô hình · {config.model or '(chỉ lấy danh sách)'}\nĐịa chỉ · {endpoint}\nTên trường HTTP tùy chỉnh · {', '.join(self.headers) or 'None'}\nThông tin xác thực được ẩn trong bản xem trước.\n\nDịch vụ có thể tính phí. Ứng dụng không tự gửi lại yêu cầu hoặc chuyển giao thức.",confirm=True)

    def test(self):
        if not self.editable():return
        try:
            config=self.config();client=self.client(config)
            if not self.request_confirm(config,"Xác nhận chạy thử mô hình",config.endpoint):return
            start=time.monotonic()
            def failed(exc):
                data=exc.diagnostics() if isinstance(exc,ProviderError) else {"message":str(exc)}
                data.update(provider=config.name,model=config.model,protocol=config.api_protocol,endpoint=config.endpoint,duration_seconds=round(time.monotonic()-start,3))
                detail_dialog(self,"Kết nối thất bại",[("Kết quả kiểm tra",[(k.replace("_"," ").title(),v) for k,v in data.items()])])
                self.status.set("Kết nối thất bại. Xem chi tiết lỗi và mục cấu hình cần kiểm tra.")
            self.run(client.test_connection,lambda result:self.test_done(result),error=failed,stage="Đang kiểm tra mô hình đã chọn")
        except Exception as exc:messagebox.showerror("Cài đặt kết nối",str(exc),parent=self)

    def test_done(self,result):
        detail_dialog(self,"Kết nối thành công",[("Chạy thử mô hình",[(k.replace("_"," ").title(),v) for k,v in result.items() if k!="usage"]),
            ("Lưu ý",[("Đầu ra có cấu trúc","Cần kiểm tra riêng khả năng trả về JSON đúng cấu trúc khi phân tích.")])])
        self.status.set("Đã kết nối và kiểm tra phản hồi văn bản. Cần kiểm tra riêng khả năng trả về dữ liệu có cấu trúc.")

    def fetch(self):
        if not self.editable():return
        try:
            config=self.config(require_model=False);client=self.client(config);endpoint=config.catalog_endpoint
            if not self.request_confirm(config,"Xác nhận tải danh sách mô hình",endpoint):return
            def done(models):
                self.controls["model"].configure(values=models)
                self.status.set(f"Đã tải {len(models)} mô hình. Bạn có thể chọn hoặc nhập mã mô hình. Chưa xác nhận quyền sử dụng.")
            self.run(lambda:client.fetch_models(endpoint),done,stage="Đang tải danh sách mô hình")
        except Exception as exc:messagebox.showerror("Danh sách mô hình",str(exc),parent=self)

    def edit_headers(self):
        if not self.editable():return
        dialog=tk.Toplevel(self);dialog.title("Trường HTTP tùy chỉnh được dịch vụ cho phép");dialog.geometry("650x430")
        table=tree(dialog,["Tên trường","Giá trị đã ẩn"]);working=dict(self.headers)
        def render():
            table.delete(*table.get_children())
            for name in working:table.insert("","end",iid=name,values=(name,"********"))
        def add():
            name=simpledialog.askstring("Tên trường","Tên trường được dịch vụ cho phép",parent=dialog)
            if not name:return
            value=simpledialog.askstring("Giá trị được bảo vệ","Giá trị được lưu như khóa API",show="*",parent=dialog)
            if not value:return
            try:validate_headers({**working,name:value});working[name]=value;render()
            except ValueError as exc:messagebox.showerror("Header",str(exc),parent=dialog)
        def remove():
            for name in table.selection():working.pop(name,None)
            render()
        def save():
            self.headers=working;self.headers_changed=True;self.header_permission.set(False);self.header_summary();dialog.destroy()
        bar=ttk.Frame(dialog);bar.pack(fill="x",padx=12,pady=10)
        for label,command in (("Thêm hoặc thay thế",add),("Xóa",remove),("Dùng các trường này",save)):ttk.Button(bar,text=label,command=command).pack(side="left",padx=4)
        render();dialog.transient(self.winfo_toplevel());dialog.grab_set()

    def import_config(self):
        if not self.editable():return
        path=filedialog.askopenfilename(parent=self,title="Chọn tệp TOML",filetypes=[("Cấu hình TOML","*.toml")])
        if not path:return
        try:
            config=read_config(path);ids=list(config["providers"])
            dialog=tk.Toplevel(self);dialog.title("Chọn dịch vụ cần nhập");dialog.geometry("520x150")
            selection=tk.StringVar(value=config["selected"] if config["selected"] in ids else ids[0])
            ttk.Combobox(dialog,textvariable=selection,values=ids,state="readonly",width=48).pack(padx=12,pady=12)
            def choose():
                try:
                    imported=import_provider(config,selection.get())
                    preview="\n".join(f"{k}: {v}" for k,v in imported["preview"].items())
                    if text_dialog(dialog,"Xem trước cấu hình đã ẩn thông tin nhạy cảm",preview,confirm=True):
                        for k,var in self.values.items():
                            value=imported["settings"][k]
                            var.set(next(label for label,p in PROTOCOLS.items() if p==value) if k=="api_protocol" else str(value))
                        self._mask_key()
                        self.key.set(imported["key"]);self.headers=imported["headers"];self.header_permission.set(False);self.header_summary()
                        self.status.set("Đã điền cấu hình vào biểu mẫu. Kiểm tra các trường HTTP rồi lưu và xác nhận chạy thử. Tệp gốc vẫn giữ nguyên.");dialog.destroy()
                except Exception:messagebox.showerror("Nhập cấu hình","Cấu hình dịch vụ không hợp lệ. Kiểm tra lại các trường đã nhập. Chưa gửi yêu cầu nào.",parent=dialog)
            ttk.Button(dialog,text="Xem trước dịch vụ đã chọn",command=choose).pack(pady=8)
            dialog.transient(self.winfo_toplevel());dialog.grab_set()
        except Exception as exc:messagebox.showerror("Nhập cấu hình",str(exc),parent=self)

    def reset(self):
        if self.editable() and messagebox.askyesno("Đặt lại","Xóa cài đặt dịch vụ và thông tin xác thực đã lưu hoặc đang dùng trong phiên này?",parent=self):
            self.clear_settings_capture_ai()
            delete_key("configured-provider");delete_key("configured-provider-headers");self.app.service.repository.reset_provider_settings()
            defaults=asdict(ProviderSettings())
            for k,var in self.values.items():var.set("Chat Completions API" if k=="api_protocol" else str(defaults[k]))
            self.capture_ai_label()
            self._mask_key()
            self.key.set("");self.headers={};self.header_permission.set(False);self.header_summary();self.status.set("Đã xóa cài đặt và thông tin xác thực.")

    def diagnostics(self):
        detail_dialog(self,"Trạng thái ứng dụng",[("Chức năng khả dụng",[(k,"Có sẵn" if v else "Chưa cài hoặc không khả dụng") for k,v in dependency_status().items()]),
            ("Lưu trữ",[("Cơ sở dữ liệu",str(self.app.service.repository.path)),("Công cụ tùy chọn","Ứng dụng không tự cài các công cụ này. Chỉ chức năng liên quan bị ảnh hưởng nếu thiếu công cụ.")])])
