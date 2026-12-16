"""Vietnamese presentation of validated observations and saved radio measurements."""
import tkinter as tk
from tkinter import ttk

from gui.design import FONT, INK, TEAL
from gui.vietnamese import label as vi, observation
from gui.pages.assessment_summary import has_unrecorded_passphrase
from processing.passphrase_policy import CRITERION

# The final column always uses the ledger status. These descriptions explain the
# existing assessment policy without assigning a new grade or counting passes.
REQUIREMENTS = {
    "Protocol": "Dùng WPA2, WPA3 hoặc OWE. Không dùng WPA1 hay WEP.",
    "Encryption": "Mã hóa cả dữ liệu riêng và nhóm bằng CCMP hoặc GCMP.",
    "Authentication": "Có xác thực truy cập bằng PSK, SAE hoặc 802.1X.",
    "PMF": "Đối chiếu khả năng hỗ trợ và yêu cầu PMF với chuẩn bảo mật.",
    "WPS": "Xác minh riêng trạng thái đăng ký bằng mã PIN.",
    "Legacy compatibility": "Không quảng bá WPA1, WEP hoặc TKIP.",
    "Wi-Fi passphrase": "Từ 12 ký tự và không lặp nguyên một mẫu. Chưa kiểm tra việc dùng lại hay rò rỉ.",
    "Connected security": "Xác minh cơ chế thực tế của phiên kết nối, tách biệt với quảng bá.",
    "Consistency": "Các bản tin của cùng mạng có thông số nhất quán.",
}
STATES = {"GOOD": ("Đạt", TEAL), "NEEDS_IMPROVEMENT": ("Cần cải thiện", "#925000"),
          "POOR": ("Không đạt", "#AD303D"), "UNKNOWN": ("Chưa xác định", "#526981"),
          "NOT_APPLICABLE": ("Không áp dụng", "#526981")}


def criterion_rows(ledger, evidence=None):
    rows = []
    profiles = {}
    checked = any(item["criterion"] == CRITERION for item in ledger["criteria"])
    unrecorded = has_unrecorded_passphrase(ledger, evidence or {})
    for item in ledger["criteria"]:
        if item["criterion"] == "Protocol":
            for ref in item["evidence_refs"]:
                profiles[ref] = item["observation"]
    for item in ledger["criteria"]:
        name, seen, state = item["criterion"], item["observation"], item["status"]
        mode = profiles.get(next(iter(item["evidence_refs"]), ""), "")
        rule = REQUIREMENTS.get(name, "Đối chiếu với dữ liệu đã xác minh.")
        value = observation(seen)
        if seen.startswith("Conflicting observations"):
            value = "Các bản tin mâu thuẫn."
        elif seen == "No advertisement evidence.":
            value = "Thiếu bản tin quảng bá."
        elif name == "PMF":
            value = {"capable=true, required=true": "Bắt buộc",
                     "capable=true, required=false": "Tùy chọn",
                     "capable=false, required=false": "Không hỗ trợ",
                     "capable=false, required=true": "Thông số mâu thuẫn"}.get(seen, value)
            if "Transition" in mode:
                rule = "Chế độ chuyển tiếp cần hỗ trợ PMF, không bắt buộc cho mọi thiết bị."
            elif "WPA3-Personal" in mode or mode == "OWE":
                rule = "Thiết bị phải dùng PMF."
            elif "WPA2" in mode:
                rule = "Với WPA2, nên yêu cầu PMF nếu thiết bị hỗ trợ."
        elif name == "WPS":
            value = "Có quảng bá WPS" if seen.startswith("WPS advertised.") else "Chưa xác minh trạng thái WPS."
        elif name == "Protocol" and "Transition" in mode and state == "NEEDS_IMPROVEMENT":
            rule = "Ưu tiên WPA3 khi mọi thiết bị đều hỗ trợ."
        elif name == "Legacy compatibility" and "Transition" in mode and state == "NEEDS_IMPROVEMENT":
            rule = "Ưu tiên SAE khi không còn thiết bị cần PSK."
        elif name == "Authentication" and (checked or unrecorded) and ("PSK" in seen or "SAE" in seen):
            rule = "Xác thực truy cập bằng PSK hoặc SAE. Mật khẩu có tiêu chí riêng."
        elif name == "Authentication" and "PSK" in seen:
            rule = "Có xác thực truy cập. Chưa kiểm tra độ mạnh mật khẩu."
        elif name == "Authentication" and "OWE" in seen:
            rule = "OWE có mã hóa nhưng không đáp ứng yêu cầu xác thực danh tính."
        elif name == "Connected security" and seen.startswith("Verified session."):
            rule = "Thông số của phiên này chưa đủ để xếp loại bảo mật của mạng."
        if seen == "Outside the selected acquisition profile.":
            value = "Không kiểm tra kết nối."
        elif seen == "No legacy option identified in this sample.":
            value = "Chưa thấy cơ chế cũ."
        elif seen == "Pairwise: unknown. Group: unknown.":
            value = "Chưa rõ bộ mã riêng và nhóm."
        elif seen.startswith("Pairwise: ") and ". Group: " in seen and " WPA data suites:" not in seen:
            pair, group = seen.removeprefix("Pairwise: ").removesuffix(".").split(". Group: ")
            if pair == group:
                value = f"{pair} (riêng và nhóm)"
        if state == "NOT_APPLICABLE":
            rule = "Ngoài phạm vi của phiên này."
        rows.append((vi(name), value, rule, state))
    # Keep the optional session check visible next to authentication on small screens.
    if checked or unrecorded:
        policy = (rows.pop(next(i for i, row in enumerate(rows) if row[0] == vi(CRITERION))) if checked else
                  (vi(CRITERION), "Phiên này chưa ghi nhận kết quả kiểm tra.", REQUIREMENTS[CRITERION], "UNKNOWN"))
        position = next((i + 1 for i, row in enumerate(rows) if row[0] == vi("Authentication")), len(rows))
        rows.insert(position, policy)
    return list(dict.fromkeys(rows))


class CriteriaTable(ttk.Frame):
    """Wrapped cells with a shared scroll area, including on small displays."""
    weights = (21, 28, 33, 18)

    def __init__(self, parent):
        super().__init__(parent)
        self.canvas = tk.Canvas(self, bg="white", highlightthickness=0, width=1, height=1)
        self.scroll = ttk.Scrollbar(self, command=self.canvas.yview)
        self.canvas.configure(yscrollcommand=self.scroll.set, yscrollincrement=1)
        self.scroll.pack(side="right", fill="y")
        self.canvas.pack(fill="both", expand=True)
        self.body = tk.Frame(self.canvas, bg="#DBE8F6")
        self.slot = self.canvas.create_window(0, 0, anchor="nw", window=self.body)
        for i, weight in enumerate(self.weights):
            self.body.columnconfigure(i, weight=weight, uniform="criteria")
        self.body.bind("<Configure>", lambda _: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self.canvas.bind("<Configure>", self.resize)
        self.bind_wheel(self.canvas)

    def bind_wheel(self, widget):
        def wheel(event):
            step = -1 if event.num == 4 or event.delta > 0 else 1
            self.canvas.yview_scroll(step * 48, "units")
        for event in ("<MouseWheel>", "<Button-4>", "<Button-5>"):
            widget.bind(event, wheel)

    def resize(self, event=None):
        width = max(600, self.canvas.winfo_width())
        self.canvas.itemconfigure(self.slot, width=width)
        for cell in self.body.winfo_children():
            column = int(cell.grid_info()["column"])
            height = self.canvas.winfo_height()
            scale = min(4, max(0, (width - 930) // 170), max(0, (height - 410) // 85))
            bold = not int(cell.grid_info()["row"]) or column in (0, 3)
            cell.configure(wraplength=int(width * self.weights[column] / 100) - 32 - scale * 5,
                           padx=12 + scale * 2, font=(FONT, 10 + scale, "bold" if bold else "normal"),
                           pady=4 if height < 390 else 9 + scale * 3)

    def set(self, rows):
        self.rows = rows
        for child in self.body.winfo_children():
            child.destroy()
        header = ("Tiêu chí", "Dữ liệu thu được", "Điều kiện đánh giá", "Kết quả")
        for i, row in enumerate([header, *rows]):
            bg = "#EAF4FF" if not i else "#FFFFFF" if i % 2 else "#F8FBFF"
            for j, text in enumerate(row):
                fg = INK
                if i and j == 3:
                    text, fg = STATES[text]
                cell = tk.Label(self.body, text=text, bg=bg, fg=fg, anchor="w", justify="left",
                                font=(FONT, 10, "bold" if not i or j in (0, 3) else "normal"),
                                width=1, padx=12, pady=7)
                cell.grid(row=i, column=j, sticky="nsew", pady=(0, 1))
                self.bind_wheel(cell)
        self.resize()
        self.canvas.yview_moveto(0)
