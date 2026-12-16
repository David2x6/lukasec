"""Visual controls for the Wi-Fi list. No hardware or analysis work is done here."""
from pathlib import Path
import tkinter as tk
from tkinter import ttk
from PIL import Image, ImageTk

from gui.design import BLUE, FONT, INK, PAPER, icon, surface

MUTED = "#506D8C"
BORDER = "#D9E6F4"
WHITE = "#FFFFFF"


def configure_styles(page):
    style = ttk.Style(page)
    root = page.winfo_toplevel()
    if "Scan.panel" in style.element_names():
        return
    root.scan_surfaces = [surface(WHITE, BORDER)]
    style.element_create("Scan.panel", "image", root.scan_surfaces[0], border=11, padding=0, sticky="nsew")
    style.layout("Scan.TFrame", [("Scan.panel", {"sticky": "nsew"})])
    for name, bg, hover, fg, muted in (
        ("ScanPrimary", BLUE, "#0055BD", WHITE, "#A7C6EA"),
        ("ScanTool", "#EAF3FF", "#DBEBFF", "#125AAB", "#F1F6FC"),
        ("ScanStop", "#FFF0F0", "#FCE0E0", "#AF364C", "#F1F6FC"),
    ):
        images = [surface(color, canvas=WHITE) for color in (bg, hover, muted)]
        root.scan_surfaces.extend(images)
        element = name + ".button"
        style.element_create(element, "image", images[0], ("disabled", images[2]), ("active", images[1]),
                             border=11, padding=0, sticky="nswe")
        style.layout(name + ".TButton", [(element, {"sticky": "nswe", "children": [
            ("Button.padding", {"sticky": "nswe", "children": [
                ("Button.focus", {"sticky": "nswe", "children": [
                    ("Button.label", {"sticky": ""})]})]})]})])
        style.configure(name + ".TButton", anchor="center", foreground=fg, background=bg)
        style.map(name + ".TButton", foreground=[("disabled", WHITE if fg == WHITE else "#7592AF"),
                                                 ("!disabled", fg)])
    style.configure("Scan.TCombobox", arrowsize=15, arrowcolor=BLUE, borderwidth=1,
                    bordercolor="#C9DCEE", lightcolor=WHITE, darkcolor=WHITE)
    style.map("Scan.TCombobox", fieldbackground=[("readonly", "#F8FBFF")],
              selectbackground=[("readonly", "#F8FBFF")], selectforeground=[("readonly", INK)])
    style.configure("Scan.Treeview", borderwidth=0, relief="flat", background=WHITE, fieldbackground=WHITE)
    style.layout("Scan.Treeview", [("Treeview.treearea", {"sticky": "nswe"})])
    style.configure("Scan.Treeview.Heading", background="#EEF6FF", foreground="#33587F",
                    borderwidth=0, relief="flat", anchor="w")


class StepStrip(tk.Canvas):
    """A compact progress indicator which stays in the title row on a wide screen."""
    titles = ("Chọn mạng", "Thu dữ liệu", "Phân tích AI", "Kết quả")

    def __init__(self, parent):
        super().__init__(parent, background=PAPER, highlightthickness=0, bd=0, width=520, height=38)
        self.current = 0
        self.tier = 0
        self.bind("<Configure>", self.draw)

    def select(self, index):
        if self.current != index:
            self.current = index
            self.draw()

    def draw(self, event=None):
        self.delete("all")
        radius = 12 + self.tier
        y = self.winfo_height() / 2
        span = (self.winfo_width() - 98 - self.tier * 8) / 3
        if span <= 0:
            return
        for i, text in enumerate(self.titles):
            x = 2 + radius + i * span
            active = i == self.current
            done = i < self.current
            if i and x - radius - last > 22:
                self.create_line(last + 10, y, x - radius - 10, y, width=2,
                                 fill="#98C7FA" if done or active else "#CCDDEF")
            self.create_oval(x-radius, y-radius, x+radius, y+radius,
                             fill=BLUE if active else "#E0EEFE" if done else WHITE,
                             outline=BLUE if active else "#C8DCEF", width=1)
            self.create_text(x, y, text="✓" if done else str(i+1), font=(FONT, 9+self.tier, "bold"),
                             fill=WHITE if active else BLUE if done else MUTED)
            title = self.create_text(x+radius+7, y, text=text, anchor="w",
                                     font=(FONT, 10+self.tier, "bold" if active else "normal"),
                                     fill=BLUE if active else MUTED)
            last = self.bbox(title)[2]


class EmptyNetworks(tk.Frame):
    """An empty list and a filtered list have different explanations."""
    def __init__(self, parent):
        super().__init__(parent, background=WHITE)
        self.center = tk.Frame(self, background=WHITE)
        self.center.place(relx=.5, rely=.47, anchor="center")
        self.art = Image.open(Path(__file__).parents[1] / "wifi-start.png").convert("RGBA")
        self.picture = tk.Label(self.center, background=WHITE, bd=0)
        self.picture.pack()
        self.title = tk.Label(self.center, background=WHITE, fg=INK)
        self.title.pack(pady=(10, 3))
        self.hint = tk.Label(self.center, background=WHITE, fg=MUTED, justify="center")
        self.hint.pack()
        self.last_size = None
        self.bind("<Configure>", self.resize)

    def resize(self, event=None):
        w, h = self.winfo_width(), self.winfo_height()
        tier = min(5, max(0, (h - 310) // 80), max(0, (w - 700) // 135))
        width = min(660, round(w * .60), max(0, round((h - 96) * 1.22)))
        key = (tier, width)
        if self.last_size == key:
            return
        self.last_size = key
        self.title.configure(font=(FONT, 15 + tier, "bold"))
        self.hint.configure(font=(FONT, 10 + tier), wraplength=max(260, w - 36))
        if width < 120:
            self.picture.pack_forget()
        else:
            size = (width, round(width * self.art.height / self.art.width))
            self.picture.image = ImageTk.PhotoImage(self.art.resize(size, Image.Resampling.LANCZOS))
            self.picture.configure(image=self.picture.image)
            if not self.picture.winfo_manager():
                self.picture.pack(before=self.title)

    def show(self, title, hint):
        self.title.configure(text=title)
        self.hint.configure(text=hint)


def build_list(parent, sort):
    columns = ("Network Name", "Security", "Signal Strength", "Band", "Channel", "BSSID")
    table = ttk.Treeview(parent, columns=columns, show="headings", selectmode="browse",
                         height=1, style="Scan.Treeview")
    titles = ("Tên Wi-Fi", "Bảo mật", "Tín hiệu", "Băng tần", "Kênh", "BSSID")
    for column, label in zip(columns, titles):
        table.heading(column, text=label, anchor="w", command=lambda c=column: sort(c))
        table.column(column, width=80, minwidth=52, anchor="w", stretch=False)
    vertical = ttk.Scrollbar(parent, orient="vertical", command=table.yview)
    horizontal = ttk.Scrollbar(parent, orient="horizontal", command=table.xview)
    vertical.grid(row=0, column=1, sticky="ns")
    horizontal.grid(row=1, column=0, sticky="ew")
    parent.rowconfigure(0, weight=1)
    parent.columnconfigure(0, weight=1)

    def scrollbar(bar, first, last):
        bar.set(first, last)
        if float(first) <= 0 and float(last) >= 1:
            bar.grid_remove()
        else:
            bar.grid()

    def resize(event):
        width = event.width
        # Give long names and BSSIDs more space than short channel numbers.
        widths = [max(minimum, int(width * fraction)) for minimum, fraction in
                  zip((128, 114, 85, 78, 54, 145), (.255, .20, .135, .12, .08, .21))]
        widths[0] += max(0, width - sum(widths) - 1)
        for column, size in zip(columns, widths):
            table.column(column, width=size)

    table.grid(row=0, column=0, sticky="nsew")
    table.bind("<Configure>", resize)
    table.configure(yscrollcommand=lambda a, b: scrollbar(vertical, a, b),
                    xscrollcommand=lambda a, b: scrollbar(horizontal, a, b))
    table.tag_configure("alternate", background="#F7FBFF")
    return table


def text_icon(widget, kind, color, size):
    widget.image = icon(kind, color, size)
    # Explicit disabled images avoid Tk's default stippled square around transparent icons.
    image = (widget.image, "disabled", widget.image) if isinstance(widget, ttk.Button) else widget.image
    widget.configure(image=image, compound="left")
