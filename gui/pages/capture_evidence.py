"""Integrated PCAP assessment workflow using the shared application shell."""
from __future__ import annotations

import json
import platform
from uuid import uuid4
import tkinter as tk
from gui.vietnamese import label as vi, knowledge_parts
from tkinter import filedialog, messagebox, ttk
from pathlib import Path

from copy import deepcopy
from ai_core.analyzer import get_analyzer, is_configured, local_qwen_enabled
from ai_core.input import validate_ai_input
from application.wifi_evidence.service import WifiEvidenceService
from application.wifi_evidence.workflow import save_import, analyze_local_result
from collector.pipeline import anonymize
from collector.live import LiveCapture
from gui.components import Page, text_dialog
from gui.design import BLUE, FONT, INK, align_heading, icon, page_layout
from gui.pages.assessment_summary import Facts, key_facts, link_summary, observed_gaps
from processing.scoped_assessment import mechanism_ledger
from processing.validate_ai_output import validate_ai_output


def _display(value):
    return json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True)


class CaptureEvidencePage(Page):
    def __init__(self, parent, app):
        super().__init__(parent, app, None)
        title_bar = ttk.Frame(self)
        title_bar.pack(before=self.bar, fill="x", padx=12)
        self.heading = ttk.Label(title_bar, text="Nhập tệp Wi-Fi", style="Title.TLabel")
        self.heading.pack(side="left", anchor="nw")
        self._page_layout = None
        self.bind("<Configure>", self._align_import, add="+")
        self.service = WifiEvidenceService()
        self.assessment = None
        self.full_evidence = None
        self.compact = None
        self.knowledge = []
        self.built = None
        self.capture_path = None
        self.live = LiveCapture()
        self.quality = None
        self.knowledge_enabled = tk.BooleanVar(value=True)
        self.filename = ttk.Label(self.bar, text="Tệp PCAP hoặc PCAPNG", width=1, style="Section.TLabel", anchor="w")
        self.filename.pack(side="left", fill="x", expand=True, padx=3)
        self.more = ttk.Menubutton(self.bar, text="Tùy chọn", width=11)
        self.more.pack(side="right", padx=3)
        self.menu = tk.Menu(self.more, tearoff=False, postcommand=self._menu_state)
        self.more.configure(menu=self.menu)
        self.menu.add_command(label="Nhập cấu hình từ CSV hoặc JSON", command=lambda: app.show_page("Security Assessment"))
        self.change_file = self.button("Đổi tệp", self.import_capture)
        self.change_file.configure(width=0)
        self.change_file.pack_forget()
        self.cancel = ttk.Button(self, text="Hủy xử lý", command=self.worker.cancel.set)
        self.content = ttk.Frame(self)
        self.content.pack(fill="both", expand=True, padx=12, pady=(0,14))
        if platform.system() == "Linux":
            controls = ttk.LabelFrame(self, text="Thu trực tiếp · Tùy chọn nâng cao", padding=8)
            self.live_controls = controls
            self.menu.add_command(label="Thu trực tiếp bằng USB…", command=self.toggle_live)
            self.live_target = tk.StringVar()
            ttk.Label(controls, textvariable=self.live_target, wraplength=950).pack(anchor="w")
            row = ttk.Frame(controls); row.pack(fill="x")
            ttk.Label(row, text="Thời gian (giây)").pack(side="left")
            self.duration = tk.StringVar(value="60")
            ttk.Spinbox(row, from_=1, to=300, textvariable=self.duration, width=6).pack(side="left", padx=4)
            ttk.Button(row, text="Chọn mạng", command=lambda: app.show_page("Wi-Fi Scanner")).pack(side="left", padx=4)
            ttk.Button(row, text="Thu dữ liệu", command=self.start_live).pack(side="left", padx=4)
            ttk.Button(row, text="Dừng và xử lý", command=self.live.stop.set).pack(side="left", padx=4)
            ttk.Button(row, text="Hủy", command=self.worker.cancel.set).pack(side="left", padx=4)
            ttk.Button(row, text="Ẩn", command=self.toggle_live, width=4).pack(side="right")
        self.menu.add_separator()
        self.selection_actions = []
        for title, command in [
                ("Lưu không phân tích", self.save_assessment),
                ("Xem dữ liệu kỹ thuật", self.show_details),
                ("Xuất hồ sơ ẩn danh", self.export_bundle),
                ("Xuất JSON ẩn danh", self.export_evidence),
                ("Tạo lại dữ liệu", self.build_selected)]:
            self.menu.add_command(label=title, command=command)
            self.selection_actions.append(self.menu.index("end"))
        self.menu.add_checkbutton(label="Tra cứu kiến thức", variable=self.knowledge_enabled,
                                  command=self.build_selected)

        self.empty = tk.Frame(self.content, bg="white", highlightbackground="#D7E5F4", highlightthickness=1)
        self.empty.pack(fill="both", expand=True)
        welcome = tk.Frame(self.empty, bg="white")
        welcome.place(relx=.5, rely=.45, anchor="center")
        self.file_icon = icon("file", BLUE, 54)
        tk.Label(welcome, image=self.file_icon, bg="white").pack(pady=(0, 12))
        tk.Label(welcome, text="Mở bản ghi Wi-Fi", font=(FONT,18,"bold"), fg=INK, bg="white").pack()
        tk.Label(welcome, text="Chọn tệp đã lưu, sau đó chọn mạng cần phân tích.",
                 font=(FONT,11), fg="#506D8C", bg="white").pack(pady=(8,20))
        self.choose = ttk.Button(welcome, text="Chọn tệp", command=self.import_capture, style="Accent.TButton")
        self.choose.pack()
        self.body = ttk.Frame(self.content)
        self.body.columnconfigure(0, weight=3, uniform="panels")
        self.body.columnconfigure(1, weight=2, uniform="panels")
        self.body.rowconfigure(0, weight=1)
        left = ttk.Frame(self.body)
        left.grid(row=0, column=0, sticky="nsew", padx=(0,10))
        right = tk.Frame(self.body, bg="#F1F7FF", highlightbackground="#D7E5F4", highlightthickness=1)
        right.grid(row=0, column=1, sticky="nsew")
        self.count = ttk.Label(left, text="Mạng trong tệp", style="Section.TLabel")
        self.count.pack(anchor="w", pady=(6,10))
        self.networks = ttk.Treeview(left, columns=("bssid", "ssid", "channel"), show="headings", displaycolumns=("ssid","channel","bssid"), height=4,selectmode="browse")
        for name, width in (("bssid", 144), ("ssid", 112), ("channel", 60)):
            self.networks.heading(name, text={"ssid":"Wi-Fi","bssid":"BSSID","channel":"Kênh"}[name])
            self.networks.column(name, width=width, minwidth=55, stretch=name=="ssid")
        scroll = ttk.Scrollbar(left, orient="vertical", command=self.networks.yview)
        self.networks.configure(yscrollcommand=scroll.set)
        self.networks.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")
        self.networks.bind("<<TreeviewSelect>>", lambda event: self.build_selected())

        self.primary = ttk.Button(right, style="Accent.TButton", command=self.primary_action)
        self.primary.pack(side="bottom", fill="x", padx=16, pady=16)
        self.preview = Facts(right)
        self.preview.pack(fill="both", expand=True)
        self.analysis = None
        self._update_primary()
        self.refresh()

    def _align_import(self, event):
        layout = page_layout(event.width, event.height)
        if self._page_layout != layout:
            self._page_layout = layout
            align_heading(self, *layout)

    def toggle_live(self):
        if self.live_controls.winfo_manager():
            self.live_controls.pack_forget()
        else:
            self.live_controls.pack(before=self.content, fill="x", padx=12, pady=(0, 8))

    def _selection_matches(self):
        chosen = self.networks.selection()
        return bool(self.built and self.assessment and chosen and
                    self.assessment.access_points()[int(chosen[0])]["bssid"] == self.full_evidence["target_network"]["bssid"])

    def _menu_state(self):
        state = "normal" if self._selection_matches() else "disabled"
        for index in self.selection_actions:
            self.menu.entryconfigure(index, state=state)

    def _update_primary(self):
        self.primary.configure(text="Phân tích bằng AI" if is_configured() else "Lưu và xem kết quả")
        self.primary.state(["!disabled" if self._selection_matches() and not self.worker.busy else "disabled"])

    def primary_action(self):
        if self.app.job_owner or not self._selection_matches():
            return
        if is_configured():
            self.run_ai()
        else:
            self.save_assessment()

    def run(self, call, done, error=None, stage="Đang xử lý"):
        # A different row cannot replace the evidence during a save or provider request.
        if self.app.job_owner or self.worker.busy:
            return False
        def lock(busy):
            for widget in (self.choose, self.more, self.primary, self.networks):
                widget.state(["disabled" if busy else "!disabled"])
            if busy:
                self.cancel.pack(before=self.content, anchor="e", padx=12, pady=(0,4))
            else:
                self.cancel.pack_forget()
                self._update_primary()
        def completed(value):
            lock(False)
            done(value)
        def failed(exc):
            lock(False)
            if self.assessment and not self.built:
                self.preview.show([], heading="Chưa đọc được cấu hình", note="Chọn mạng khác hoặc thử lại với tệp phù hợp.")
            if error:
                error(exc)
            elif not isinstance(exc, InterruptedError):
                messagebox.showerror("Không thể xử lý tệp", vi(exc)[:530], parent=self)
        started = super().run(call, completed, failed, stage)
        if started:
            lock(True)
        return started

    def refresh(self):
        self._update_primary()
        if self._selection_matches() and not self.worker.busy and self.analysis is None:
            self._preview_selection()
        if not hasattr(self, "live_target"):
            return
        ap, adapter = self.app.selected_ap, self.app.selected_adapter
        self.live_target.set(
            f"Thiết bị · {adapter['id']} | {adapter['description']} | {adapter.get('usb_id') or adapter['bus']} | "
            f"Điểm truy cập · {ap.ssid or 'Mạng ẩn'} | {ap.bssid} | Kênh · {ap.metadata.get('channel')}"
            if ap and adapter else "Để thu và phân tích tự động, hãy chọn mạng trong mục Quét Wi-Fi."
        )

    def start_live(self):
        if not self.editable():
            return
        ap, adapter = self.app.selected_ap, self.app.selected_adapter
        try:
            duration = int(self.duration.get())
            if not 1 <= duration <= 300:
                raise ValueError()
        except ValueError:
            messagebox.showerror("Thời gian", "Nhập thời gian từ 1 đến 300 giây.", parent=self)
            return
        if not ap or not adapter or adapter["bus"] != "USB":
            messagebox.showinfo("Cần thiết bị USB", "Chọn thiết bị USB và điểm truy cập được phép trong mục Quét Wi-Fi.", parent=self)
            return
        if not messagebox.askyesno("Xác nhận quyền thu dữ liệu thụ động",
                                  f"Tôi có quyền đánh giá mạng {ap.ssid or 'Mạng ẩn'} ({ap.bssid}).\n"
                                  f"Dùng USB {adapter['id']} / {adapter['description']} / {adapter.get('usb_id')}\n"
                                  f"ở tần số {ap.metadata.get('frequency_mhz')} MHz trong tối đa {duration} giây?\n"
                                  "Cần ngắt kết nối của USB này. Dùng thiết bị mạng tích hợp để duy trì Internet.", parent=self):
            return
        folder = filedialog.askdirectory(parent=self, title="Chọn thư mục riêng để lưu dữ liệu trên máy")
        if not folder:
            return
        path = Path(folder) / ("capture_" + uuid4().hex + ".pcapng")
        context = {"source": "live_capture", "capture_profile": "advanced_passive", "target_bssid": ap.bssid,
                   "target_channel": ap.metadata.get("channel"), "frequency_mhz": ap.metadata.get("frequency_mhz"),
                   "requested_duration_seconds": duration}
        self._clear_evidence()
        self.capture_path = str(path)
        self.app.capture_status = "PREPARING"
        def collect():
            try:
                self.live.run(adapter, ap, duration, path, self.worker.cancel, self.worker.report)
                if self.worker.cancel.is_set():
                    raise InterruptedError("Đã hủy xử lý dữ liệu")
                result = self.service.inspect_capture(path, cancel=self.worker.cancel, capture_context=context)
                if not any(item["bssid"] == ap.bssid.lower() for item in result[1]):
                    raise ValueError("NO_EVIDENCE: Chưa thấy điểm truy cập đã chọn. Hãy quét lại hoặc kiểm tra thiết bị và kênh.")
                return result
            finally:
                self.worker.report("Đã dừng thu và thử khôi phục thiết bị. Đang kiểm tra dữ liệu…")
        def loaded(result):
            self.app.capture_status = "CAPTURED"
            self._capture_loaded(result)
            for item in self.networks.get_children():
                if self.networks.item(item, "values")[0] == ap.bssid.lower():
                    self.networks.selection_set(item)
                    break
        def failed(exc):
            self.app.capture_status = "CANCELLED" if isinstance(exc, InterruptedError) else "ERROR / NO_EVIDENCE"
            self.status.set(str(exc))
            messagebox.showerror("Đã dừng thu trực tiếp", f"{exc}\nTệp trên máy · {path}\nChưa lưu bằng chứng. Kiểm tra thiết bị nếu không khôi phục được.", parent=self)
        self.run(collect, loaded, error=failed, stage="Đang chuẩn bị thu thụ động bằng USB")

    def _clear_evidence(self):
        self.assessment = self.full_evidence = self.compact = self.quality = None
        self.knowledge = []
        self.built = None
        self.networks.delete(*self.networks.get_children())
        self.analysis = None
        self.primary.state(["disabled"])
        self.body.pack_forget()
        self.empty.pack(fill="both", expand=True)
        self.change_file.pack_forget()
        self.filename.configure(text="Tệp PCAP hoặc PCAPNG")

    def show_details(self):
        if not self._selection_matches():
            return
        parts = []
        if self.analysis:
            parts.extend(["Kết quả AI", _display(self.analysis)])
        parts.extend(["Kiến thức", *(text for text, _ in knowledge_parts(self.knowledge)),
                      "Đầu vào AI", _display(self.compact), "Bằng chứng đầy đủ", _display(self.full_evidence)])
        text_dialog(self, "Dữ liệu kỹ thuật", "\n\n".join(parts))

    def import_capture(self):
        if not self.editable():
            return
        path = filedialog.askopenfilename(
            parent=self, title="Chọn tệp Wi-Fi được phép phân tích",
            filetypes=[("Tệp dữ liệu mạng", "*.pcap *.pcapng"), ("Tất cả tệp", "*.*")],
        )
        if not path:
            return
        self.open_capture(path)

    def open_capture(self, path):
        if self.app.job_owner:
            return
        self.capture_path = path
        self._clear_evidence()
        self.run(lambda: self.service.inspect_capture(path, cancel=self.worker.cancel), self._capture_loaded,
                 stage="Đang đọc dữ liệu Wi-Fi từ tệp…")

    def _capture_loaded(self, result):
        self.assessment, access_points = result
        if not access_points:
            self.status.set("Không tìm thấy mạng Wi-Fi trong tệp. Hãy chọn tệp có bản tin quảng bá.")
            return
        self.empty.pack_forget()
        self.body.pack(fill="both", expand=True)
        if hasattr(self, "live_controls"):
            self.live_controls.pack_forget()
        self.filename.configure(text=Path(self.capture_path).name if self.capture_path else "Bản ghi Wi-Fi")
        self.change_file.pack(side="right", padx=4)
        self.count.configure(text=f"Mạng trong tệp ({len(access_points)})")
        self.preview.show([], heading="Chưa chọn mạng", note="Chọn một dòng để xem thông số bảo mật.")
        for index, ap in enumerate(access_points):
            ssid = ap["ssid"].get("value") or ("Mạng ẩn" if ap["ssid"]["status"] == "hidden" else "Chưa rõ tên Wi-Fi")
            self.networks.insert("", "end", iid=str(index), values=(ap["bssid"], ssid, ap.get("channel") or "Chưa rõ"))
        self.status.set("Chọn mạng cần phân tích trong danh sách.")
        if len(access_points)==1:
            self.networks.selection_set("0")

    def build_selected(self, *, analyze_after=False):
        if not self.assessment or not self.networks.selection():
            return
        if self.app.job_owner:
            return
        selection = self.networks.selection()[0]
        self.built = self.compact = self.full_evidence = self.analysis = None
        self.preview.show([], heading="Đang đọc cấu hình…")
        ap = self.assessment.access_points()[int(selection)]
        knowledge_enabled = self.knowledge_enabled.get()
        def ready(result):
            if self.networks.selection() != (selection,):
                self.build_selected()
                return
            self._evidence_built(result)
            if analyze_after and not self.app.closing and not self.worker.cancel.is_set():
                self.run_ai()
        self.run(
            lambda: self.service.build_evidence(
                self.assessment, ap["bssid"], knowledge_enabled=knowledge_enabled,
                cancel=self.worker.cancel,
            ),
            ready, stage="Đang tạo và kiểm tra dữ liệu đầu vào…",
        )

    def _evidence_built(self, result):
        self.built = result
        self.full_evidence = result["full"]
        self.compact = result["compact"]
        self.knowledge = result["knowledge"]
        self.quality = result["quality"]
        self._preview_selection()
        self._update_primary()

    def _preview_selection(self):
        facts = key_facts(mechanism_ledger(self.compact), self.compact)
        note = ""
        if self.compact.get("conflicting_evidence"):
            note = "Có thông số mâu thuẫn giữa các bản tin."
        elif self.quality["status"] != "EVIDENCE_READY":
            note = "Dữ liệu chưa đầy đủ. AI có thể chưa xếp được mức rủi ro."
        self.preview.show(facts, heading="Thông số đã đọc", note=note)
        if local_qwen_enabled():
            self.status.set("Khi phân tích, Qwen xử lý trên máy và tự lưu kết quả vào Lịch sử.")
        elif is_configured():
            self.status.set("Bạn sẽ được hỏi trước khi gửi dữ liệu đến dịch vụ AI.")
        else:
            self.status.set("AI đang tắt. Bạn có thể lưu hồ sơ hoặc bật Qwen trong Cài đặt.")

    def save_assessment(self, *, analyze=False):
        if not self.built or not self.capture_path:
            messagebox.showinfo("Thiếu dữ liệu", "Chọn một điểm truy cập trong tệp trước.", parent=self)
            return
        selected=self.networks.selection()
        if not selected or self.assessment.access_points()[int(selected[0])]["bssid"] != self.full_evidence["target_network"]["bssid"]:
            self.status.set("Chọn lại mạng và chờ ứng dụng chuẩn bị dữ liệu.")
            self.build_selected()
            return
        data, source = self.built, self.capture_path
        def save():
            saved=save_import(data, source, cancel=self.worker.cancel)
            return analyze_local_result(saved,self.worker.cancel,self.worker.report) if analyze else saved
        def complete(saved):
            self.app.latest_assessment = saved
            self.status.set("Đã lưu phiên đánh giá.")
            if not self.app.closing:
                self.app.show_page("Assessment Results")

        def failed(exc):
            detail = getattr(exc, "assessment_detail", str(exc))
            self.status.set(detail)
            if not self.app.closing and not isinstance(exc, InterruptedError):
                messagebox.showerror("Chưa lưu được phiên đánh giá", detail, parent=self)

        self.run(save, complete, error=failed,
                 stage="Đang lưu phiên đánh giá…")

    def run_ai(self):
        if not self.compact:
            messagebox.showinfo("Thiếu dữ liệu", "Chọn tệp và điểm truy cập trước khi phân tích.", parent=self)
            return

        if self.app.job_owner or not self._selection_matches():
            return
        if is_configured() and not self.knowledge:
            self.knowledge_enabled.set(True)
            self.build_selected(analyze_after=True)
            return
        if local_qwen_enabled():
            return self.save_assessment(analyze=True)
        if is_configured() and not messagebox.askyesno(
                "Xác nhận phân tích", "Gửi thông số Wi-Fi đã chọn đến dịch vụ AI đã cấu hình? Yêu cầu có thể phát sinh chi phí.",
                parent=self):
            return

        def call():
            payload = dict(evidence=deepcopy(self.compact), knowledge=deepcopy(self.knowledge))
            validate_ai_input(payload, require_context=True)
            result = get_analyzer().analyze(**payload)
            validate_ai_output(result, **payload)
            return result

        self.run(call, self._analysis_ready, stage="Đang gửi yêu cầu đến mô hình AI đã chọn…")

    def _analysis_ready(self, result):
        self.analysis = result
        if result["analysis_status"] == "error":
            self.status.set(vi(result["error"]["message"]))
            return
        if result.get("schema_version") == "2.0.0":
            fields = [("Mức bảo vệ Wi-Fi", vi(result["configuration"])),
                      ("Mức rủi ro", vi(result["overall_risk"])),
                      ("Dữ liệu đánh giá", vi(result["coverage"])),
                      ("Bảo mật liên kết", link_summary(result, self.compact))]
            if gaps := observed_gaps(result, self.compact):
                fields.append(("Điểm hạn chế", "\n".join(gaps)))
            self.preview.show(fields, heading="Kết quả phân tích")
        self.status.set("Phân tích đã hoàn tất. Xem bản đầy đủ trong Tùy chọn → Xem dữ liệu kỹ thuật.")

    def export_evidence(self):
        if not self.full_evidence:
            messagebox.showinfo("Cần có bằng chứng", "Hãy tạo dữ liệu cho một điểm truy cập trước.", parent=self)
            return
        path = filedialog.asksaveasfilename(
            parent=self, title="Lưu bằng chứng đầy đủ đã ẩn danh",
            defaultextension=".json", filetypes=[("JSON", "*.json")],
        )
        if not path:
            return
        safe = anonymize(self.full_evidence)
        Path(path).write_text(_display(safe), encoding="utf-8")
        self.status.set("Đã lưu bằng chứng đầy đủ đã ẩn danh.")

    def export_bundle(self):
        if not self.full_evidence or not self.editable():
            return
        folder = filedialog.askdirectory(parent=self, title="Xuất hồ sơ đã ẩn danh")
        if folder:
            full, enabled = deepcopy(self.full_evidence), self.knowledge_enabled.get()
            self.run(lambda: self.service.export_bundle(full, folder, knowledge_enabled=enabled),
                     lambda path: self.status.set(f"Đã lưu hồ sơ đã ẩn danh tại {path}"), stage="Đang xuất hồ sơ…")
