"""Read-only classroom comparison using an existing verdict or labelled examples."""
from dataclasses import dataclass
import tkinter as tk
from tkinter import ttk

from gui.design import BLUE, FONT, INK, TEAL


@dataclass(frozen=True)
class Example:
    protocol: str
    access: str
    encryption: str
    explanation: str


OPEN = Example("Mạng mở", "Không yêu cầu", "Không có",
               "Ai trong vùng phủ sóng cũng có thể yêu cầu kết nối. Wi-Fi không mã hóa liên kết này.")
PERSONAL = Example("WPA2-Personal", "Có mật khẩu chung", "Có",
                   "Mật khẩu dùng để kiểm soát quyền tham gia mạng. Liên kết Wi-Fi có mã hóa.")
OWE = Example("Mạng mở có mã hóa · OWE", "Không yêu cầu", "Có",
              "OWE mã hóa liên kết mà không cần mật khẩu chung, nhưng không xác thực danh tính hai bên.")
UNKNOWN = Example("Chưa xác định", "Chưa xác định", "Chưa xác định",
                  "Hồ sơ chưa đủ rõ để mô tả cách truy cập. Có thể dùng hai ví dụ mẫu để minh họa.")
DEMO_OPEN = "Ví dụ mẫu · Mạng mở"
DEMO_PERSONAL = "Ví dụ mẫu · Có mật khẩu"
DEMO_OWE = "Ví dụ mẫu · OWE"
CURRENT = "Phiên đang xem"
PINNED = "Phiên đã ghim"
SAMPLES = {DEMO_OPEN: OPEN, DEMO_PERSONAL: PERSONAL, DEMO_OWE: OWE}


def describe(review):
    """Translate an already reviewed profile. Do not inspect radio data or infer a password."""
    if review.missing or not review.profiles:
        return UNKNOWN
    modes = set(review.profiles)
    if modes == {"Mạng mở"}:
        return OPEN
    if modes == {"OWE"}:
        return OWE
    if modes == {"WPA2-Enterprise"}:
        return Example("WPA2-Enterprise", "Xác thực riêng", "Có",
                       "Mạng dùng cơ chế xác thực của tổ chức. Không thể suy ra mật khẩu chung.")
    if modes <= {"WPA2-Personal", "WPA3-Personal", "WPA2/WPA3 chuyển tiếp"}:
        return Example(" · ".join(review.profiles), PERSONAL.access, PERSONAL.encryption,
                       PERSONAL.explanation)
    return Example("Nhiều chế độ", "Chưa xác định", "Chưa xác định",
                   "Phiên có nhiều chế độ. Xem thẻ Tiêu chí để đối chiếu trước khi kết luận.")


class ComparisonCard(tk.Frame):
    def __init__(self, parent, accent, on_change):
        super().__init__(parent, bg="white", highlightbackground="#D9E4EE", highlightthickness=1)
        tk.Frame(self, bg=accent, height=4).pack(fill="x")
        body = tk.Frame(self, bg="white", padx=16, pady=12)
        body.pack(fill="both", expand=True)
        self.selector = ttk.Combobox(body, state="readonly", width=20)
        self.selector.pack(fill="x")
        self.selector.bind("<<ComboboxSelected>>", lambda _: on_change())
        self.source = tk.Label(body, anchor="w", bg="white", fg=accent, font=(FONT, 9, "bold"))
        self.source.pack(fill="x", pady=(14, 1))
        self.title = tk.Label(body, anchor="w", bg="white", fg=INK, font=(FONT, 15, "bold"))
        self.title.pack(fill="x", pady=(0, 9))
        self.diagram = tk.Canvas(body, height=86, width=1, highlightthickness=0, bg="#F2F7FB")
        self.diagram.pack(fill="both", expand=True, pady=(0, 8))
        self.diagram.bind("<Configure>", lambda _: self.draw_link())
        self.values = []
        for label in ("Mật khẩu Wi-Fi", "Mã hóa liên kết"):
            row = tk.Frame(body, bg="white")
            row.pack(fill="x", pady=4)
            tk.Label(row, text=label, bg="white", fg="#526B81", font=(FONT, 10)).pack(side="left")
            value = tk.Label(row, bg="white", fg=INK, font=(FONT, 10, "bold"))
            value.pack(side="right")
            self.values.append(value)
        self.message = tk.Label(body, bg="white", anchor="nw", justify="left", fg="#314F68",
                                font=(FONT, 10), wraplength=280)
        self.message.pack(fill="x", pady=(10, 0))
        body.bind("<Configure>", lambda event: self.message.configure(wraplength=max(180, event.width - 40)))

    def draw_link(self):
        canvas = self.diagram
        canvas.delete("all")
        width, height = canvas.winfo_width(), canvas.winfo_height()
        if width < 170 or height < 60:
            return
        x, y = width // 2, height // 2 - 9
        left, right = int(width * .17), int(width * .83)
        ink = "#355874"
        encrypted = self.example.encryption
        text, color = {"Có": ("Có mã hóa", TEAL), "Không có": ("Không mã hóa", "#955518")}.get(
            encrypted, ("Chưa rõ", "#627387"))
        # Two endpoints and a labelled link. The colours describe encryption only.
        canvas.create_line(left + 27, y, right - 27, y, fill=color, width=2, dash=(4, 4))
        canvas.create_rectangle(left-18, y-13, left+18, y+10, outline=ink, width=2, fill="white")
        canvas.create_line(left-23, y+14, left+23, y+14, fill=ink, width=3, capstyle="round")
        canvas.create_rectangle(right-19, y+4, right+19, y+14, outline=ink, width=2, fill="white")
        for i in range(3):
            dx = right - 14 + i*6
            canvas.create_oval(dx, y+8, dx+2, y+10, fill=TEAL, outline=TEAL)
        for r in (6, 12, 18):
            canvas.create_arc(right-r, y-r, right+r, y+r, start=40, extent=100, style="arc", outline=ink, width=2)
        canvas.create_oval(x-22, y-22, x+22, y+22, outline="", fill="#FFFFFF")
        if encrypted in ("Có", "Không có"):
            shift = 0 if encrypted == "Có" else 9
            canvas.create_arc(x-7+shift, y-14, x+7+shift, y+1, start=0, extent=180,
                              outline=color, width=3, style="arc")
            canvas.create_line(x-7+shift, y-7, x-7+shift, y, fill=color, width=3)
            if not shift:
                canvas.create_line(x+7, y-7, x+7, y, fill=color, width=3)
            canvas.create_rectangle(x-10, y-3, x+10, y+12, fill=color, outline=color)
            canvas.create_line(x, y+2, x, y+7, fill="white", width=3)
        else:
            canvas.create_text(x, y, text="?", font=(FONT, 16, "bold"), fill=color)
        if height >= 82:
            for pos, word, fg in ((left, "Thiết bị", ink), (x, text, color), (right, "Bộ định tuyến", ink)):
                canvas.create_text(pos, y+31, text=word, fill=fg, font=(FONT, 9, "bold"))

    def display(self, options, choice):
        self.selector.configure(values=list(options))
        self.selector.set(choice)
        sample = self.example = options[choice]
        self.draw_link()
        self.source.configure(text="VÍ DỤ MÔ PHỎNG" if choice in SAMPLES else "DỮ LIỆU ĐÃ LƯU")
        self.title.configure(text=sample.protocol)
        self.values[0].configure(text=sample.access)
        self.values[1].configure(text=sample.encryption)
        self.message.configure(text=sample.explanation)


class Classroom(ttk.Frame):
    def __init__(self, parent, history):
        super().__init__(parent, padding=(12, 10))
        self.current = self.pinned = None
        top = ttk.Frame(self)
        top.pack(fill="x", pady=(0, 10))
        ttk.Label(top, text="So sánh hai cấu hình Wi-Fi", style="Section.TLabel").pack(side="left")
        ttk.Button(top, text="Lịch sử", width=0, command=history).pack(side="right")
        self.pin = ttk.Button(top, text="Ghim phiên này", width=0, command=self.toggle_pin)
        self.pin.pack(side="right", padx=5)
        ttk.Button(top, text="Hai ví dụ mẫu", width=0, command=self.samples).pack(side="right")
        pair = ttk.Frame(self)
        pair.pack(fill="both", expand=True)
        pair.columnconfigure((0, 1), weight=1, uniform="card")
        pair.rowconfigure(0, weight=1)
        self.left = ComparisonCard(pair, BLUE, self.compare)
        self.right = ComparisonCard(pair, TEAL, self.compare)
        self.left.grid(row=0, column=0, sticky="nsew", padx=(0, 5))
        self.right.grid(row=0, column=1, sticky="nsew", padx=(5, 0))
        self.lesson = tk.Label(self, bg="#E7F0F9", fg=INK, anchor="w", justify="left", padx=14, pady=10,
                               font=(FONT, 11, "bold"), wraplength=650)
        self.lesson.pack(fill="x", pady=(10, 4))
        self.lesson.bind("<Configure>", lambda e: self.lesson.configure(wraplength=max(240, e.width - 38)))
        ttk.Label(self, style="Hint.TLabel", text="Chỉ so sánh cách truy cập và mã hóa Wi-Fi. Không đánh giá độ mạnh mật khẩu hay toàn bộ mạng.").pack(anchor="w")
        self.load(None)

    def load(self, review):
        self.current = describe(review) if review else None
        other = DEMO_PERSONAL if self.current in (OPEN, OWE) else DEMO_OPEN
        self.show(PINNED if self.pinned else other, CURRENT if self.current else DEMO_PERSONAL)

    def show(self, left, right):
        self.options = dict(SAMPLES)
        if self.current:
            self.options[CURRENT] = self.current
        if self.pinned:
            self.options[PINNED] = self.pinned
        self.left.selector.set(left)
        self.right.selector.set(right)
        self.compare()

    def samples(self):
        self.show(DEMO_OPEN, DEMO_PERSONAL)

    def toggle_pin(self):
        if self.pinned:
            self.pinned = None
            self.pin.configure(text="Ghim phiên này")
            other = DEMO_PERSONAL if self.current in (OPEN, OWE) else DEMO_OPEN
            self.show(other, CURRENT if self.current else DEMO_PERSONAL)
        elif self.current:
            self.pinned = self.current
            self.pin.configure(text="Bỏ ghim")
            self.show(PINNED, DEMO_PERSONAL if self.current in (OPEN, OWE) else DEMO_OPEN)
            self.lesson.configure(text="Đã ghim cấu hình bên trái. Mở Lịch sử và chọn phiên thứ hai để so sánh.")

    def compare(self):
        left, right = self.left.selector.get(), self.right.selector.get()
        allow_pin = self.pinned is not None or (self.current is not None and CURRENT in (left, right))
        self.pin.state(["!disabled" if allow_pin else "disabled"])
        self.left.display(self.options, left)
        self.right.display(self.options, right)
        pair = (self.options[left], self.options[right])
        if any(item.encryption == UNKNOWN.encryption for item in pair):
            text = "Thiếu thông tin để so sánh. Chọn Hai ví dụ mẫu để trình bày mà không cần thay đổi bộ định tuyến."
        elif OWE in pair:
            text = "OWE cho thấy mạng không yêu cầu mật khẩu vẫn có thể mã hóa liên kết Wi-Fi."
        elif pair[0].encryption != pair[1].encryption:
            text = "Mạng mở thông thường không mã hóa liên kết. Cấu hình còn lại có xác thực và mã hóa Wi-Fi."
        else:
            text = "Hai cấu hình có cùng trạng thái mã hóa. Chỉ nhìn vào mật khẩu chưa đủ để đánh giá toàn bộ mạng."
        self.lesson.configure(text=text)
