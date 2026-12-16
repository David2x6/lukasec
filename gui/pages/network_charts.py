"""Draw only measured values from a saved Wi-Fi assessment."""
import math
import tkinter as tk
from tkinter import ttk

from PIL import Image, ImageDraw, ImageTk

from gui.design import BLUE, FONT, INK, PAPER

MUTED = "#516C87"
RULE = "#DCE9F6"
MISSING = "Chưa ghi nhận"
PALETTE = (BLUE, "#35B8E8", "#E5A043")


def frame_groups(stats):
    """A partial or inconsistent breakdown must not turn into invented counts."""
    total = stats.get("total_frames")
    types = stats.get("subtypes")
    if not types or type(total) is not int or total <= 0:
        return None
    if any(type(v) is not int or v < 0 for v in types.values()) or sum(types.values()) != total:
        return None
    beacon = types.get("Beacon", 0)
    probe = types.get("Probe Response", 0)
    return (beacon, probe, total - beacon - probe)


def rssi_bounds(signal):
    low, high = signal.get("min"), signal.get("max")
    if not all(type(v) in (int, float) and math.isfinite(v) for v in (low, high)) or low > high:
        return None
    return low, high


def ring_chart(size, counts):
    """Supersample the arcs so the circular chart stays smooth on the projector."""
    side = size * 3
    image = Image.new("RGBA", (side, side))
    pen = ImageDraw.Draw(image)
    frame = (3, 3, side - 4, side - 4)
    thickness = round(side * .105)
    pen.ellipse(frame, outline=RULE, width=thickness)
    if counts and sum(counts):
        angle = -90
        for value, color in zip(counts, PALETTE):
            if value:
                end = angle + value * 360 / sum(counts)
                pen.arc(frame, angle, end, fill=color, width=thickness)
                angle = end
    return ImageTk.PhotoImage(image.resize((size, size), Image.Resampling.LANCZOS))


class NetworkFigures(ttk.Frame):
    """Two aligned charts, with exact values also printed as text."""
    def __init__(self, parent):
        super().__init__(parent)
        self.canvas = tk.Canvas(self, bg=PAPER, bd=0, highlightthickness=0, width=1, height=1)
        self.canvas.pack(fill="both", expand=True)
        self.canvas.bind("<Configure>", self._schedule)
        self.compact = None
        self._pending = None
        self._ring_key = None

    def _schedule(self, event=None):
        if self._pending is None:
            self._pending = self.after_idle(self._draw)

    def set(self, compact):
        self.compact = compact
        self.canvas.delete("all")
        self._schedule()

    def _text(self, x, y, text, font_size, color=INK, bold=False, anchor="w"):
        self.canvas.create_text(round(x), round(y), text=str(text), fill=color, anchor=anchor,
                                font=(FONT, font_size, "bold" if bold else "normal"))

    def _draw(self):
        self._pending = None
        c = self.canvas
        c.delete("all")
        w, h = c.winfo_width(), c.winfo_height()
        if not self.compact or w < 500 or h < 170:
            return
        scale = min(1.48, max(.83, min(w / 1030, h / 478)))
        self.small = max(9, round(10 * scale))
        self.base = round(11 * scale)
        self.head = round(13 * scale)
        pad, gap = round(25 * scale), round(15 * scale)
        top = gap
        bottom = min(h - round(40 * scale), top + round(468 * scale))
        width = (w - gap) / 2
        for i, label in enumerate(("Tín hiệu Wi-Fi", "Khung tin thu được")):
            left = i * (width + gap)
            right = left + width
            r = 11 * scale
            a, b = left + 1, right - 1
            c.create_polygon(a + r, top, b - r, top, b, top, b, top + r,
                             b, bottom - r, b, bottom, b - r, bottom, a + r, bottom,
                             a, bottom, a, bottom - r, a, top + r, a, top,
                             fill="white", outline=RULE, smooth=True, splinesteps=16)
            x, end = left + pad, right - pad
            title_y = top + round(27 * scale)
            self._text(x, title_y, label, self.head, bold=True)
            y0 = title_y + round(25 * scale)
            c.create_line(x, y0, end, y0, fill=RULE)
            y1 = bottom - gap
            if i == 0:
                self._radio(x, end, y0, y1, scale)
            else:
                self._frames(x, end, y0, y1, scale)
        self._text(4, bottom + round(20 * scale), "Tín hiệu và số khung tin chỉ mô tả phiên thu, không dùng để xếp mức rủi ro.",
                   self.small, MUTED)

    def _rows(self, x, end, y, bottom, rows):
        step = (bottom - y) / len(rows)
        for i, (label, value) in enumerate(rows):
            top = round(y + i * step)
            self.canvas.create_line(x, top, end, top, fill=RULE)
            self._text(x, top + step / 2, label, self.base, MUTED)
            self._text(end, top + step / 2, value, self.base, INK, True, "e")

    def _radio(self, x, end, y, bottom, scale):
        target = self.compact.get("target") or {}
        strength = (self.compact.get("radio_environment") or {}).get("rssi_dbm") or {}
        bounds = rssi_bounds(strength)
        details = y + (bottom - y) * .51
        step = details - y
        self._text(x, y + step * .18, "Cường độ tín hiệu (RSSI)", self.small, MUTED)
        if bounds:
            low, high = bounds
            value = f"{low} đến {high} dBm" if low != high else f"{low} dBm"
            self._text(x, y + step * .41, value, round(18 * scale), BLUE, True)
            a, b = min(-100, math.floor(low / 20) * 20), max(0, math.ceil(high / 20) * 20)
            line_y = round(y + step * .68)
            start, stop = x + scale * 14, end - scale * 10
            def point(value):
                return start + (value - a) / (b - a) * (stop - start)
            c = self.canvas
            c.create_line(start, line_y, stop, line_y, fill="#DFEDFC", width=8 * scale, capstyle="round")
            for i in range(6):
                v = a + (b - a) * i / 5
                self._text(point(v), y + step * .86, f"{v:g}", self.small, MUTED, anchor="center")
            c.create_line(point(low), line_y, point(high), line_y, fill=BLUE, width=8 * scale, capstyle="round")
            for v in set(bounds):
                cx, r = point(v), 6 * scale
                c.create_oval(cx-r, line_y-r, cx+r, line_y+r, fill="white", outline=BLUE, width=3 * scale)
        else:
            self._text(x, y + step * .53, MISSING, self.head, MUTED, True)
        def fmt(k, unit=""):
            v = target.get(k)
            return MISSING if v in ("", None, "unknown") else f"{v}{unit}"
        self._rows(x, end, details, bottom, [
            ("Băng tần", fmt("band")), ("Kênh", fmt("channel")),
            ("Tần số", fmt("frequency_mhz", " MHz")),
            ("Số mẫu tín hiệu", strength.get("samples") if strength.get("samples") is not None else MISSING)])

    def _frames(self, x, end, y, bottom, scale):
        stats = self.compact["observations"]["frame_statistics"]
        total, counts = stats.get("total_frames"), frame_groups(stats)
        details = y + (bottom - y) * .635
        span = details - y
        size = round(min((end - x) * .39, span * .81, scale * 175))
        key = (size, counts)
        if key != self._ring_key:
            self.ring = ring_chart(size, counts)
            self._ring_key = key
        cx, cy = x + size / 2, y + span / 2
        self.canvas.create_image(cx, cy, image=self.ring)
        total_text = str(total) if total is not None else "—"
        number_size = min(round(20 * scale), max(9, int(size * .73 / len(total_text))))
        self._text(cx, cy - size * .06, total_text, number_size, INK, True, "center")
        self._text(cx, cy + size * .12, "khung tin", self.small, MUTED, anchor="center")
        lx = x + size + (end - x - size) * .12
        if counts:
            for i, (label, value, color) in enumerate(zip(("Quảng bá", "Phản hồi thăm dò", "Khác"), counts, PALETTE)):
                yy = cy + (i - 1) * span * .235
                r = scale * 4
                self.canvas.create_oval(lx-r, yy-r, lx+r, yy+r, fill=color, outline="")
                self._text(lx + scale * 13, yy, label, self.small, MUTED)
                self._text(end, yy, value, self.base, INK, True, "e")
        else:
            self._text(lx, cy, "Chưa có khung tin" if total == 0 else "Chưa rõ từng loại", self.small, MUTED)
        duration = (self.compact.get("capture") or {}).get("duration_seconds")
        seconds = f"{duration:.2f}".replace(".", ",") + " giây" if duration is not None else MISSING
        variants = self.compact.get("advertised_security") or []
        self._rows(x, end, details, bottom, [("Thời gian thu", seconds),
                                             ("Số cấu hình quảng bá", len(variants)),
                                             ("Số loại khung tin", sum(v > 0 for v in stats["subtypes"].values()) if counts else MISSING)])
