"""Responsive text controls shared by History and Settings."""
import tkinter as tk
from tkinter import ttk

from gui.components import Page
from gui.design import BLUE, FONT, INK, PAPER, align_heading, configure_tabs, page_layout, surface

WHITE = "#FFFFFF"
MUTED = "#506D8C"
LINE = "#DCE8F6"


def line(parent):
    return tk.Frame(parent, height=1, bg=LINE)


def configure_buttons(page):
    style = ttk.Style(page)
    root = page.winfo_toplevel()
    if "Panel.main" in style.element_names():
        return
    root.panel_buttons = []
    for kind, bg, hover, text, canvas in (
        ("main", BLUE, "#0754BD", WHITE, WHITE),
        ("tool", "#E8F2FF", "#D8EAFE", "#125AAB", WHITE),
        ("delete", "#FFF1F1", "#FFE0E2", "#A82E3B", WHITE),
        ("header", "#DEEDFF", "#CFE5FF", "#1156A3", PAPER),
    ):
        images = [surface(color, canvas=canvas) for color in (bg, hover, "#EFF4FA")]
        root.panel_buttons.extend(images)
        element = "Panel." + kind
        style.element_create(element, "image", images[0], ("disabled", images[2]), ("active", images[1]),
                             border=11, padding=0, sticky="nswe")
        name = kind + ".Panel.TButton"
        style.layout(name, [(element, {"sticky": "nswe", "children": [
            ("Button.padding", {"sticky": "nswe", "children": [
                ("Button.focus", {"sticky": "nswe", "children": [
                    ("Button.label", {"sticky": ""})]})]})]})])
        style.configure(name, anchor="center", width=0)
        style.map(name, foreground=[("disabled", "#758BA5"), ("!disabled", text)])
    for name in ("Panel.TFrame", "Panel.TLabel", "Panel.TCheckbutton"):
        style.configure(name, background=WHITE, foreground=INK)
    style.configure("Note.Panel.TLabel", foreground=MUTED)
    style.configure("Panel.TCombobox", bordercolor="#CCDFF2", darkcolor=WHITE, lightcolor=WHITE, arrowcolor=BLUE)
    style.map("Panel.TCombobox", fieldbackground=[("readonly", "#F7FBFF")],
              selectbackground=[("readonly", "#F7FBFF")], selectforeground=[("readonly", INK)])
    style.configure("Panel.TEntry", bordercolor="#CCDFF2", darkcolor=WHITE, lightcolor=WHITE)
    style.map("Panel.TEntry", fieldbackground=[("readonly", "#F5F9FF")])


def button(parent, text, command, kind="tool"):
    return ttk.Button(parent, text=text, command=command, cursor="hand2", style=kind + ".Panel.TButton")


class WorkspacePage(Page):
    """A common page title, optional feedback, and an underlined tab bar."""
    def __init__(self, parent, app, title, action, command):
        super().__init__(parent, app, None)
        self.tab_style = type(self).__name__
        configure_tabs(self, self.tab_style)
        configure_buttons(self)
        self.heading = ttk.Label(self.bar, text=title, style="Title.TLabel")
        self.heading.pack(side="left", anchor="nw")
        button(self.bar, action, command, "header").pack(side="right")
        self.status_label.pack_forget()
        self.status.trace_add("write", self._feedback)
        self.tabs = ttk.Notebook(self, style=self.tab_style + ".TNotebook")
        self.tabs.pack(fill="both", expand=True, padx=12, pady=(0, 12))
        self._layout = None
        self.bind("<Configure>", self._resize_workspace, add="+")

    def _feedback(self, *_):
        if self.status.get():
            self.status_label.pack(after=self.bar, anchor="w", padx=13, pady=(0, 10))
        else:
            self.status_label.pack_forget()

    def tab(self, title):
        panel = tk.Frame(self.tabs, bg=WHITE)
        self.tabs.add(panel, text=title)
        return panel

    def _resize_workspace(self, event):
        if event.widget is not self:
            return
        tier, pad = page_layout(event.width, event.height)
        if self._layout == (tier, pad):
            return
        self._layout = (tier, pad)
        align_heading(self, tier, pad)
        self.status_label.configure(font=(FONT, 10 + tier))
        style = ttk.Style(self)
        inset = (20 + 3 * tier, 8 + 2 * tier)
        style.configure(self.tab_style + ".TNotebook.Tab", font=(FONT, 10 + tier, "bold"), padding=inset)
        style.map(self.tab_style + ".TNotebook.Tab", padding=[("selected", inset)])
        style.configure("Panel.TButton", font=(FONT, 10 + tier, "bold"), padding=(13 + tier * 2, 9 + tier))
        for suffix in ("TLabel", "TCheckbutton"):
            style.configure("Panel." + suffix, font=(FONT, 10 + tier))
        style.configure("Title.Panel.TLabel", font=(FONT, 14 + tier, "bold"), foreground=INK)
        style.configure("Note.Panel.TLabel", font=(FONT, 10 + tier))
        for suffix in ("TEntry", "TCombobox"):
            style.configure("Panel." + suffix, padding=(9 + tier, 8 + tier))
        self.resize_content(tier)


def auto_scrollbar(bar):
    def update(first, last):
        bar.set(first, last)
        if float(first) <= 0 and float(last) >= 1:
            bar.grid_remove()
        else:
            bar.grid()
    return update


def history_table(parent, columns, widths, *, display=None, multiple=False):
    """Scale only visible columns, retaining scrolling when the minimum widths cannot fit."""
    frame = tk.Frame(parent, bg=WHITE)
    frame.pack(fill="both", expand=True)
    frame.columnconfigure(0, weight=1)
    frame.rowconfigure(0, weight=1)
    visible = display or columns
    table = ttk.Treeview(frame, columns=columns, displaycolumns=visible, show="headings",
                         height=2, selectmode="extended" if multiple else "browse", style="History.Treeview")
    for col in columns:
        table.heading(col, text=col, anchor="w")
        table.column(col, width=80, stretch=False, minwidth=42)
    table.grid(row=0, column=0, sticky="nsew")
    vertical = ttk.Scrollbar(frame, orient="vertical", command=table.yview)
    horizontal = ttk.Scrollbar(frame, orient="horizontal", command=table.xview)
    vertical.grid(row=0, column=1, sticky="ns")
    horizontal.grid(row=1, column=0, sticky="ew")
    table.configure(yscrollcommand=auto_scrollbar(vertical), xscrollcommand=auto_scrollbar(horizontal))
    table.tag_configure("stripe", background="#F6FAFF")
    table.empty = ttk.Label(frame, style="Note.Panel.TLabel", anchor="center", justify="center")

    def resize(event):
        available = max(sum(widths), event.width - 1)
        sizes = [int(available * width / sum(widths)) for width in widths]
        sizes[0] += available - sum(sizes)
        for col, size in zip(visible, sizes):
            table.column(col, width=size)

    table.bind("<Configure>", resize)
    return table


def empty_message(table, text):
    if table.get_children():
        table.empty.place_forget()
    else:
        table.empty.configure(text=text)
        table.empty.place(x=0, y=0, relwidth=1, relheight=1)
        table.empty.lift()
