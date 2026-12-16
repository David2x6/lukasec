"""Local styles and reusable visual elements for the Wi-Fi report."""
import tkinter as tk
from tkinter import ttk

from gui.design import FONT, PAPER, surface as panel_surface, configure_tabs
from gui.pages.assessment_summary import compact_document


def configure_report_styles(parent):
    s = ttk.Style(parent)
    root = parent.winfo_toplevel()
    if "Report.metric" not in s.element_names():
        root.report_surfaces = [panel_surface("white", "#D5E5F6"), panel_surface("#114994")]
        for name, image in zip(("metric", "network"), root.report_surfaces):
            element = "Report." + name
            s.element_create(element, "image", image, border=11, padding=0, sticky="nswe")
            s.layout(name.title() + ".TFrame", [(element, {"sticky": "nswe"})])
    for name, bg, fg, hover in (("Basis", "#DEEDFF", "#1156A3", "#C9E2FF"),
                                ("Model", "#0868DA", "white", "#0754BD")):
        style = name + ".TButton"
        element = "Report." + name
        if element not in s.element_names():
            images = [panel_surface(color) for color in (bg, hover, "#E2EBF6")]
            root.report_surfaces.extend(images)
            s.element_create(element, "image", images[0], ("disabled", images[2]), ("active", images[1]),
                             border=11, padding=0, sticky="nswe")
            s.layout(style, [(element, {"sticky": "nswe", "children": [
                ("Button.padding", {"sticky": "nswe", "children": [
                    ("Button.focus", {"sticky": "nswe", "children": [
                        ("Button.label", {"sticky": ""})]})]})]})])
        s.configure(style, background=bg, foreground=fg, padding=(13, 8), anchor="center",
                    font=(FONT, 10, "bold"), borderwidth=0)
        s.map(style, background=[("disabled", "#E2EBF6"), ("active", hover)],
              foreground=[("disabled", "#68829E"), ("!disabled", fg)])
    s.configure("ReportStatus.TLabel", background="#114994", foreground="#DAEDFF",
                font=(FONT, 10), justify="right", anchor="e")
    configure_tabs(parent, "Results")


def action(parent, text, callback, *, primary=False):
    button = ttk.Button(parent, text=text, style="Model.TButton" if primary else "Basis.TButton",
                        command=callback, cursor="hand2")
    button.pack(side="right", padx=(7, 0), pady=2)
    return button


class NetworkStrip(ttk.Frame):
    def __init__(self, parent, status_label):
        bg = "#114994"
        super().__init__(parent, style="Network.TFrame", padding=(16, 9))
        self.name = tk.Label(self, text="", bg=bg, fg="white", anchor="w",
                             width=1, font=(FONT, 13, "bold"))
        self.name.pack(side="left", fill="x", expand=True)
        status_label.configure(style="ReportStatus.TLabel")
        status_label.pack(in_=self, side="right", padx=(10, 0))
        self.bind("<Configure>", lambda event: status_label.configure(wraplength=max(245, event.width // 2)))


class Metric(tk.Frame):
    """One text column in the shared summary panel."""
    def __init__(self, parent, title):
        super().__init__(parent, bg="white")
        self.caption = tk.Label(self, text=title, bg="white", fg="#486580", font=(FONT, 10))
        self.caption.pack(anchor="w")
        self.value = tk.Label(self, font=(FONT, 13, "bold"), bg="white", anchor="w", justify="left", width=1)
        self.value.pack(fill="x", pady=(3, 0))
        self.bind("<Configure>", lambda e: self.value.configure(wraplength=max(100, e.width - 6)))

    def resize(self, tier):
        self.caption.configure(font=(FONT, 10 + tier))
        self.value.configure(font=(FONT, 14 + 2 * tier, "bold"))

    def display(self, text="—", color="#536D84"):
        self.value.configure(text=text, fg=color)


def report_dialog(parent, title, sections):
    """Open a read-only reference panel. Render large inputs only on demand."""
    dialog = tk.Toplevel(parent, bg=PAPER)
    dialog.title(title)
    owner = parent.winfo_toplevel()
    dialog.transient(owner)
    width, height = min(920, owner.winfo_screenwidth() - 50), min(625, owner.winfo_screenheight() - 90)
    x = max(0, min(owner.winfo_screenwidth() - width, owner.winfo_rootx() + (owner.winfo_width() - width) // 2))
    y = max(0, min(owner.winfo_screenheight() - height, owner.winfo_rooty() + (owner.winfo_height() - height) // 2))
    dialog.geometry(f"{width}x{height}+{x}+{y}")
    dialog.minsize(min(580, width), min(360, height))
    header = tk.Frame(dialog, bg="#114994", padx=20, pady=13)
    header.pack(fill="x")
    tk.Label(header, text=title, bg="#114994", fg="white", font=(FONT, 14, "bold")).pack(side="left")
    close = tk.Button(header, text="Đóng", command=dialog.destroy, cursor="hand2", relief="flat",
                      borderwidth=0, highlightthickness=0, padx=12, pady=5, font=(FONT, 10, "bold"),
                      bg="#245DA7", fg="white", activebackground="#3171BE", activeforeground="white")
    close.pack(side="right")
    tabs = ttk.Notebook(dialog, style="Results.TNotebook")
    tabs.pack(fill="both", expand=True, padx=14, pady=(10, 14))
    pending = {}
    for name, parts in sections.items():
        view = compact_document(tabs)
        view.text.tag_configure("code", font=("DejaVu Sans Mono", 10), foreground="#144E8B",
                                background="#F1F7FF", spacing1=2, spacing3=2)
        tabs.add(view, text=name)
        pending[str(view)] = (view, parts)

    def load_tab(_event=None):
        entry = pending.pop(tabs.select(), None)
        if entry:
            view, parts = entry
            view.set(parts() if callable(parts) else parts)

    tabs.bind("<<NotebookTabChanged>>", load_tab)
    load_tab()
    dialog.bind("<Escape>", lambda _: dialog.destroy())
    dialog.grab_set()
    tabs.focus_set()
