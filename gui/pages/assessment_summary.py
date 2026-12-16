"""Short Vietnamese reading view of existing evidence. No new risk decisions."""
from tkinter import ttk

from gui.components import DocumentView
from gui.design import FONT, INK
from gui.vietnamese import label as vi, observation
from processing.advertisement_review import LEGACY
from processing.technical_rules import AKMS, selectors
from processing.passphrase_policy import CRITERION, PERSONAL_AKMS


def single_value(rows, name):
    values = {r["observation"] for r in rows if r["criterion"] == name}
    if len(values) > 1 or any(v.startswith("Conflicting observations") for v in values):
        return "Có khác biệt"
    return next(iter(values), "")


def key_facts(ledger, evidence):
    """Collapse repeated observations without merging settings across distinct variants."""
    variants = evidence.get("advertised_security", [])
    if not variants:
        return []
    rows = ledger["criteria"]
    protocol = single_value(rows, "Protocol")
    auth = single_value(rows, "Authentication")
    pmf = single_value(rows, "PMF")
    wps = single_value(rows, "WPS")
    encryption = single_value(rows, "Encryption")
    if protocol == "No reliable profile identification.":
        protocol = "Chưa xác định"
    if auth == "No Wi-Fi access authentication.":
        auth = "Không yêu cầu"
    elif auth.startswith("OWE."):
        auth = "OWE · Không xác thực danh tính"
    if encryption == "No link encryption.":
        encryption = "Không mã hóa"
    elif encryption != "Có khác biệt":
        f = variants[0]["features"]
        separate = selectors(f, ("pairwise_ciphers",))
        group = selectors(f, ("group_cipher",))
        legacy = selectors(f, ("wpa_pairwise_ciphers", "wpa_group_cipher"))
        def fmt(items):
            return ", ".join(vi(v) for v in sorted(items)) or "Chưa rõ"
        if separate == group:
            encryption = fmt(separate)
        else:
            encryption = f"Riêng · {fmt(separate)}\nNhóm · {fmt(group)}"
        if legacy and legacy != separate:
            encryption = (encryption + "\n" if separate or group else "") + "WPA · " + fmt(legacy)
    pmf = {"capable=true, required=true": "Bắt buộc",
           "capable=true, required=false": "Tùy chọn",
           "capable=false, required=false": "Không hỗ trợ",
           "capable=false, required=true": "Thông tin mâu thuẫn",
           "Outside this profile.": "Không áp dụng",
           "Có khác biệt": "Có khác biệt"}.get(pmf, "Chưa xác định")
    if wps != "Có khác biệt":
        wps = "Có quảng bá, chưa rõ PIN" if wps.startswith("WPS advertised.") else "Chưa xác minh"
    return [("Chuẩn bảo mật", observation(protocol)), ("Xác thực", observation(auth)),
            ("Mã hóa", encryption), ("PMF", pmf), ("WPS", wps)]


def link_summary(ledger, evidence):
    """Describe advertised mechanisms. Never infer a negotiated client configuration."""
    rows = ledger["criteria"]
    facts = dict(key_facts(ledger, evidence))
    if not facts:
        return "Chưa thu được bản tin quảng bá về cấu hình bảo mật Wi-Fi."
    protocol = single_value(rows, "Protocol")
    auth = single_value(rows, "Authentication")
    pmf = facts["PMF"]
    if protocol == "Traditional Open":
        return "Mạng mở, không yêu cầu xác thực và không mã hóa dữ liệu trên liên kết Wi-Fi."
    if protocol == "Có khác biệt":
        return "Chưa xác định được một cấu hình bảo mật chung cho các bản tin đã thu."

    lines = []
    if protocol == "WPA2/WPA3 Transition":
        lines.append("Mạng hỗ trợ cả WPA2 và WPA3 ở chế độ chuyển tiếp.")
    elif protocol and protocol != "No reliable profile identification.":
        lines.append("Mạng hỗ trợ " + facts["Chuẩn bảo mật"].replace(", ", " và ") + ".")
    else:
        lines.append("Chưa xác định được chuẩn bảo mật từ các bản tin đã thu.")

    if auth.startswith("OWE."):
        lines.append("Thiết bị không cần mật khẩu để thiết lập liên kết mã hóa.")
    elif auth not in ("", "unknown", "Có khác biệt", "No Wi-Fi access authentication."):
        method = {"PSK": "khóa dùng chung (PSK)", "SAE": "SAE", "PSK, SAE": "PSK hoặc SAE"}.get(auth, observation(auth))
        if protocol == "No reliable profile identification.":
            lines.append(f"Đã ghi nhận phương thức xác thực bằng {method}.")
        elif "WPA1" in protocol and "WPA2" in protocol:
            lines.append(f"Chế độ WPA2 xác thực bằng {method}.")
        elif protocol == "WPA2/WPA3 Transition" and auth == "PSK, SAE":
            lines[-1] = "Mạng hỗ trợ WPA2 với PSK và WPA3 với SAE ở chế độ chuyển tiếp."
        else:
            lines[-1] = lines[-1].removesuffix(".") + f", xác thực bằng {method}."

    if facts["Mã hóa"] != "Có khác biệt":
        features = evidence["advertised_security"][0]["features"]
        pair = selectors(features, ("pairwise_ciphers",))
        group = selectors(features, ("group_cipher",))
        legacy = selectors(features, ("wpa_pairwise_ciphers", "wpa_group_cipher"))

        def names(values):
            return " hoặc ".join(sorted(values))

        if pair and pair == group and "unknown" not in pair:
            lines.append(f"{names(pair)} mã hóa cả dữ liệu riêng và dữ liệu nhóm.")
        else:
            for kind, ciphers in (("riêng", pair), ("nhóm", group)):
                if ciphers and "unknown" not in ciphers:
                    lines.append(f"Dữ liệu {kind} dùng {names(ciphers)}.")
        if legacy and "unknown" not in legacy and (legacy != pair or legacy != group):
            lines.append(f"Bộ mã WPA được quảng bá là {names(legacy)}.")
    if pmf == "Bắt buộc":
        lines.append("Mạng yêu cầu bảo vệ khung quản lý (PMF).")
    elif pmf == "Tùy chọn" and any(r["criterion"] == "PMF" and r["status"] == "GOOD" for r in rows):
        lines.append("PMF là tùy chọn trong chế độ chuyển tiếp.")
    return " ".join(lines)


def observed_gaps(ledger, evidence):
    """Keep each limitation tied to a graded criterion, even for mixed profiles."""
    rows = ledger["criteria"]
    mode = single_value(rows, "Protocol")
    disputed = {name for name in {r["criterion"] for r in rows} if single_value(rows, name) == "Có khác biệt"}
    variants = {v["evidence_id"]: v["features"] for v in evidence.get("advertised_security", [])}
    gaps = []
    if mode == "Traditional Open":
        return ["Wi-Fi không kiểm soát truy cập bằng mật khẩu. Dữ liệu có thể bị lộ nếu ứng dụng không tự mã hóa."]
    for row in rows:
        if row["status"] not in {"NEEDS_IMPROVEMENT", "POOR"}:
            continue
        name, seen = row["criterion"], row["observation"]
        if name in disputed:
            continue
        if name == "PMF":
            if seen == "capable=false, required=false":
                gaps.append("Mạng không hỗ trợ bảo vệ khung quản lý (PMF). Thiết bị không thể dùng PMF để xác minh nguồn gửi yêu cầu ngắt kết nối.")
            elif seen == "capable=true, required=false":
                if "WPA3-Personal" in mode:
                    gaps.append("PMF chỉ ở mức tùy chọn, trong khi WPA3-Personal yêu cầu thiết bị phải dùng PMF.")
                else:
                    gaps.append("PMF là tùy chọn. Thiết bị có thể kết nối mà không bảo vệ các khung quản lý như yêu cầu ngắt kết nối.")
        elif name == "Authentication" and seen.startswith("OWE."):
            gaps.append("OWE không xác thực danh tính điểm truy cập. Mã hóa không giúp thiết bị xác định đúng mạng cần kết nối.")
        elif name == "Legacy compatibility":
            if seen == "PSK and SAE offered together.":
                gaps.append("Mạng vẫn cho phép PSK. Thiết bị chọn WPA2 sẽ không dùng cơ chế xác thực SAE của WPA3.")
            elif "WPA1" in seen:
                gaps.append("Mạng vẫn cho phép WPA1. Thiết bị chọn chuẩn cũ này có thể được bảo vệ kém hơn so với WPA2."
                            if "WPA2" in mode else "WPA1 là chuẩn cũ, không đáp ứng tiêu chí bảo vệ của WPA2 hoặc WPA3.")
        elif name == "Encryption":
            for ref in row["evidence_refs"]:
                features = variants.get(ref, {})
                pair = selectors(features, ("pairwise_ciphers", "wpa_pairwise_ciphers")) & LEGACY
                group = selectors(features, ("group_cipher", "wpa_group_cipher")) & LEGACY
                for kind, ciphers in (("riêng và nhóm", pair & group), ("riêng", pair - group), ("nhóm", group - pair)):
                    if ciphers:
                        cipher = ", ".join(sorted(ciphers))
                        gaps.append(f"Bộ mã {cipher} đã lỗi thời. Dữ liệu {kind} có thể mất tính bảo mật nếu dùng bộ mã này.")
    return list(dict.fromkeys(gaps))


def has_unrecorded_passphrase(ledger, evidence):
    """Show the missing check on old personal sessions without modifying the saved report."""
    if any(row["criterion"] == CRITERION for row in ledger["criteria"]):
        return False
    session = evidence.get("connected") or {}
    link = session.get("connected_security") or {}
    if (session.get("status") != "completed" or session.get("outcome") != "verified"
            or link.get("bssid_verified") is not True or link.get("protocol") == "Open"):
        return False
    if link.get("akm") is not None:
        return link["akm"] in PERSONAL_AKMS
    # Advertising a personal AKM justifies a placeholder, never a password verdict.
    return any(selectors(item["features"], AKMS) & PERSONAL_AKMS
               for item in evidence.get("advertised_security", []))


def short_review(report, ledger, evidence, status, auth_failed=False):
    check = next((row for row in ledger["criteria"] if row["criterion"] == CRITERION), None)
    policy = []
    if check:
        passed = check["status"] == "GOOD"
        policy = [("Mật khẩu Wi-Fi", "heading"),
                  (("Đạt tiêu chí cơ bản. " if passed else "Cần cải thiện. ") + vi(check["observation"]),
                   "body" if passed else "review")]
    elif has_unrecorded_passphrase(ledger, evidence):
        policy = [("Mật khẩu Wi-Fi", "heading"),
                  ("Chưa đánh giá. Phiên này không có kết quả kiểm tra mật khẩu.", "muted")]
    if not evidence.get("advertised_security"):
        return [("Chưa xác định được cấu hình Wi-Fi", "heading"),
                ("Phiên này không có bản tin quảng bá về chuẩn bảo mật, xác thực và mã hóa.", "body"), *policy]
    parts = [("Bảo mật liên kết", "heading"), (link_summary(ledger, evidence), "body")]
    parts.extend(policy)
    if not report:
        parts.append(("Phân tích chưa hoàn tất" if "Lỗi" in status else "Chưa có kết luận của AI", "muted"))
    gaps = observed_gaps(ledger, evidence)
    if gaps:
        parts.append(("Điểm hạn chế", "heading"))
        parts.extend((gap, "review") for gap in gaps)
    conflicts = [vi(row["criterion"]) for row in ledger["criteria"]
                 if row["observation"].startswith("Conflicting observations")]
    if conflicts:
        parts.append(("Các bản tin mâu thuẫn về " + ", ".join(dict.fromkeys(conflicts)) + ".", "review"))
    elif evidence.get("conflicting_evidence"):
        parts.append(("Một số thông số trong các bản tin mâu thuẫn.", "review"))
    if auth_failed:
        parts.append(("Chưa xác minh được phiên kết nối.", "review"))
    if policy:
        parts.append(("Mức rủi ro chỉ xét liên kết Wi-Fi. Chưa kiểm tra việc dùng lại hoặc lộ mật khẩu."
                      if check else "Mức rủi ro chỉ xét liên kết Wi-Fi.", "muted"))
    elif report and report["decision"]["scenario"] == "protected_link":
        parts.append(("Rủi ro thấp nếu khóa đủ mạnh và thiết bị dùng đúng cấu hình quảng bá. Chưa kiểm tra độ mạnh mật khẩu.", "muted"))
    else:
        parts.append(("Kết quả chỉ phản ánh cấu hình Wi-Fi được quảng bá.", "muted"))
    return parts


def compact_document(parent):
    view = DocumentView(parent)
    view.text.configure(width=1, height=1, padx=20, pady=12, spacing1=2, spacing2=3, font=(FONT, 11))
    view.text.tag_configure("heading", font=(FONT, 12, "bold"), spacing1=9, spacing3=8, foreground=INK)
    view.text.tag_configure("muted", font=(FONT, 10), spacing1=8)
    view.text.tag_configure("review", spacing3=6)
    bar = next(child for child in view.winfo_children() if isinstance(child, ttk.Scrollbar))
    bar.pack_forget()
    view.text.pack_forget()
    view.text.grid(row=0, column=0, sticky="nsew")
    bar.grid(row=0, column=1, sticky="ns")
    view.columnconfigure(0, weight=1)
    view.rowconfigure(0, weight=1)
    def scroll(first, last):
        bar.set(first, last)
        if float(first) <= 0 and float(last) >= 1:
            bar.grid_remove()
        else:
            bar.grid()
    view.text.configure(yscrollcommand=scroll)
    return view


class Facts(ttk.Frame):
    """A short list shared by the import preview and the completed report."""
    def __init__(self, parent):
        super().__init__(parent)
        self.view = compact_document(self)
        self.view.pack(fill="both", expand=True)
        self.view.text.configure(background="#F1F7FF", padx=18, pady=12)
        self.view.text.tag_configure("key", font=(FONT, 9), foreground="#506D8C", spacing1=6, spacing3=1)
        self.view.text.tag_configure("value", font=(FONT, 11, "bold"), foreground=INK, spacing3=5)

    def show(self, facts, *, heading="Thông số chính", note=""):
        parts = [(heading, "heading")]
        for name, value in facts:
            parts.extend([(name, "key"), (value, "value")])
        if note:
            parts.append((note, "muted"))
        self.view.set(parts)
