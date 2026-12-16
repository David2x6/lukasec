"""Actual Tk widgets/queues plus synthetic HTTP. No user database or real calls."""
import dataclasses
import io
import json
import time
from unittest.mock import Mock

import pytest

from secure_wave.ai.provider import OpenAICompatible, ProviderSettings
from secure_wave.ai.prompt import ARRAY_KEYS
from secure_wave.application.presentation import comparison, overview, overall_result
from secure_wave.domain.models import AccessPoint
from secure_wave.normalization.evidence import snapshot_for
from tests.test_rules_v02 import evaluate


@pytest.fixture(scope="module")
def shared_window(tmp_path_factory):
    import tkinter as tk
    import gui.main_window as main
    original=tk.Tk.__init__
    def hidden(self,*a,**kw):original(self,*a,**kw);self.withdraw()
    # One Tcl interpreter per module avoids repeated Windows Tk library discovery.
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(tk.Tk,"__init__",hidden)
        patch.setattr(main,"settings",dataclasses.replace(main.settings,db_path=tmp_path_factory.mktemp("ui-root")/"ui.db"))
        try:w=main.MainWindow()
        except tk.TclError as exc:pytest.skip("Tk display unavailable: "+str(exc))
    yield w
    w.destroy()


@pytest.fixture
def window(shared_window,tmp_path,monkeypatch):
    from secure_wave.application.service import AnalyzerService
    from database.edition_repository import EditionRepository
    w=shared_window
    for widget in list(w._pages.values()):widget.destroy()
    w._pages={};w._current_page=None;w.job_owner=None
    w.service=AnalyzerService(EditionRepository(tmp_path/"ui.db"))
    w.snapshot=w.result=w.ai_analysis=w.scan_result=w.latest_assessment=None
    from application.wifi_evidence.storage import AssessmentStorage
    from application.wifi_evidence.library import AssessmentLibrary
    w.assessment_storage = AssessmentStorage(tmp_path/"config.json", default=tmp_path/"default",
                                             legacy=tmp_path/"legacy")
    w.assessment_library = AssessmentLibrary(w.assessment_storage)
    monkeypatch.setattr("secure_wave.ai.credentials.read_key",lambda slot:None)
    monkeypatch.setattr("gui.pages.settings.read_key",lambda slot:None)
    monkeypatch.setattr("gui.pages.settings.read_headers",lambda:{})
    monkeypatch.setattr("secure_wave.application.service.read_key",lambda slot:"synthetic-not-real")
    monkeypatch.setattr("secure_wave.application.service.read_headers",lambda:{})
    monkeypatch.setattr("tkinter.messagebox.showerror",lambda *a,**kw:None)
    monkeypatch.setattr("tkinter.messagebox.showwarning",lambda *a,**kw:None)
    monkeypatch.setattr("tkinter.messagebox.showinfo",lambda *a,**kw:None)
    yield w
    # Tk variables must be finalized on the Tk/main thread between isolated roots.
    import gc
    gc.collect()


def pump(window,predicate):
    deadline=time.monotonic()+8
    while time.monotonic()<deadline:
        window.update()
        if predicate():return
        time.sleep(.01)
    raise AssertionError("GUI worker did not finish")


def page(window):
    window.snapshot=snapshot_for(AccessPoint("SYNTHETIC Demo","00:11:22:33:44:55","test","Synthetic fixture",security={"protocol":"Open","cipher_summary":"NONE"}))
    window.snapshot["synthetic"]=True
    window.show_page("Security Assessment")
    return window._pages["Security Assessment"]


@pytest.mark.parametrize("ai_mode",["disabled","unconfigured","cancelled","success","error"])
def test_unified_analyze_saves_once_and_no_unwanted_calls(window,monkeypatch,ai_mode):
    p=page(window);transport=Mock()
    if ai_mode not in {"unconfigured","disabled"}:
        window.service.repository.save_settings(dataclasses.asdict(ProviderSettings(model="synthetic",api_protocol="responses")))
    p.include_ai.set(ai_mode!="disabled")
    monkeypatch.setattr(p,"confirm_ai_request",lambda payload,settings:ai_mode!="cancelled")
    def reply(request,**kwargs):
        if ai_mode=="error":raise TimeoutError()
        body=json.loads(request.data);payload=json.loads(body["input"][0]["content"][0]["text"])
        explanation={"summary":"Synthetic HTTP explanation, not a live provider result.",**{k:[] for k in ARRAY_KEYS},"rule_confirmations":[{"rule_id":r["rule_id"],"status":r["status"]} for r in payload["rules"]]}
        return io.BytesIO(json.dumps({"status":"completed","output":[{"type":"reasoning"},{"type":"message","role":"assistant","content":[{"type":"output_text","text":json.dumps(explanation)}]}]}).encode())
    transport.side_effect=reply
    monkeypatch.setattr("secure_wave.application.service.OpenAICompatible",lambda config,key,custom_headers:OpenAICompatible(config,key,transport,custom_headers))
    p.analyze();p.analyze()  # A double click while running must not create a second job.
    pump(window,lambda:not p.analysis_in_progress and not p.worker.busy)
    assert len(window.service.repository.assessments())==1
    assert transport.call_count==(1 if ai_mode in {"success","error"} else 0)
    assert window.result["configuration_risk"]=="HIGH"
    bundle=window.service.repository.assessment(window.result["assessment_id"])
    assert bundle["ai_analyses"][-1]["status"]=={"success":"validated_structure","error":"failed","unconfigured":"unavailable","cancelled":"skipped","disabled":"skipped"}[ai_mode]
    visible=p.overview.text.get("1.0","end")
    assert "WIFI-OPEN-001" not in visible and "Rủi ro cao" in visible
    assert p.tabs.index(p.tabs.select())==0 and len(p.table.get_children())==18
    if ai_mode=="error":
        transport.side_effect=reply
        # Retry again fails in this fixture, but must retain the original assessment ID.
        original=window.result["assessment_id"];p.retry_ai();pump(window,lambda:not p.analysis_in_progress and not p.worker.busy)
        assert window.result["assessment_id"]==original and len(window.service.repository.assessments())==1 and transport.call_count==2


def test_pages_and_settings_basics(window):
    from gui.main_window import NAV_ITEMS
    assert "Dashboard" not in window._nav_buttons
    assert NAV_ITEMS == ["Wi-Fi Scanner", "Import & Capture",
                         "Assessment Results", "Assessment History", "Settings"]
    for name in NAV_ITEMS:window.show_page(name);window.update()
    settings=window._pages["Settings"]
    assert not settings.advanced_open
    settings.values["api_protocol"].set("Responses API");window.update()
    assert str(settings.controls["token_parameter"].cget("state"))=="disabled"


def test_results_and_sidebar_use_text_controls(window):
    window.show_page("Assessment Results")
    page = window._pages["Assessment Results"]
    for widget in (*window._nav_buttons.values(), page.ai_button, page.basis_button, page.network):
        assert not widget.cget("image")
    assert [card.caption.cget("text") for card in page.cards] == [
        "Mức bảo vệ Wi-Fi", "Mức rủi ro", "Dữ liệu đánh giá"]
    assert all(not label.cget("image") for card in page.cards for label in card.winfo_children())


def test_navigation_labels_and_page_heading_alignment(window):
    from gui.main_window import NAV_ITEMS
    from gui.design import INK
    from tkinter import font

    buttons = list(window._nav_buttons.values())
    assert window._nav_buttons["Assessment Results"].cget("text") == "Kết quả"
    from tkinter import ttk
    style = ttk.Style(window)
    assert {str(b.cget("style")) for b in buttons} == {"Nav.TButton"}
    assert style.lookup("Nav.TButton", "anchor") == "w"
    assert len({(str(b.pack_info()["padx"]), str(b.pack_info()["pady"])) for b in buttons}) == 1
    headings = [w for w in buttons[0].master.winfo_children()
                if w.winfo_class() == "Label" and w.cget("text") in ("ĐÁNH GIÁ", "HỆ THỐNG")]
    assert len(headings) == 2
    for heading in headings:
        assert heading.cget("fg") == INK
        assert font.Font(root=window, font=heading.cget("font")).actual("weight") == "bold"
    for width, height in ((788, 635), (2213, 1371)):
        positions = set()
        for name in NAV_ITEMS:
            window.show_page(name)
            assert [key for key, b in window._nav_buttons.items() if b.instate(["selected"])] == [name]
            page = window._pages[name]
            page.event_generate("<Configure>", width=width, height=height)
            bar = page.heading.master.pack_info()
            positions.add((str(page.cget("padding")), str(bar["padx"]), str(bar["pady"][0]),
                           str(page.heading.cget("font")), page.heading.pack_info()["anchor"]))
        assert len(positions) == 1
    assert window._pages["Assessment Results"].heading.cget("text") == "Kết quả phân tích"


def test_sidebar_spacing_and_model_card(window):
    from tkinter import ttk
    controls = list(window._nav_buttons.values())
    rail = controls[0].master
    captions = [w for w in rail.pack_slaves() if w.winfo_class() == "Label"]
    note = window.model_badge.master
    assert rail.pack_slaves()[-1] == note and note.pack_info()["side"] == "bottom"
    for width, height in ((1000, 635), (1540, 850), (2494, 1371)):
        window.event_generate("<Configure>", width=width, height=height)
        window.update_idletasks()
        inset = int(captions[0].pack_info()["padx"])
        assert all(int(w.pack_info()["padx"]) == inset for w in captions)
        margin = int(controls[0].pack_info()["padx"])
        assert margin == int(note.pack_info()["padx"])
        assert margin + int(str(note.cget("padding")[0])) == inset
        assert "Button.focus" not in str(ttk.Style(window).layout("Nav.TButton"))
        padding = ttk.Style(window).lookup("Nav.TButton", "padding")
        assert margin + int(str(window.tk.splitlist(padding)[0])) == inset
        assert len({c.winfo_reqheight() for c in controls}) == 1


def test_history_actions_follow_filtered_selection(window, monkeypatch, tmp_path):
    from application.wifi_evidence.library import AssessmentRecord

    record = AssessmentRecord(tmp_path / "one", "demo_one", "Mẫu một", "2026-12-01T13:01:02Z",
                              "WPA2-Personal", "synthetic", 14, "EVIDENCE_READY",
                              "AI analysis completed", "LOW", headline="Low")
    pending = dataclasses.replace(record, folder=tmp_path / "two", name="Mẫu hai", identity="demo_two",
                                  ai_status="AI Input Ready", risk="", headline="Not assessed")
    monkeypatch.setattr(window.assessment_library, "records", lambda: ([record, pending], []))
    window.show_page("Assessment History")
    page = window._pages["Assessment History"]
    assert page.view_action.instate(["disabled"]) and page.record_count.cget("text") == "2 phiên"
    page.capture_table.selection_set(str(record.folder))
    window.update()
    assert page.view_action.instate(["!disabled"]) and not page.analyze_action.winfo_manager()
    page.capture_table.selection_set(str(pending.folder))
    window.update()
    assert page.analyze_action.winfo_manager()
    page.capture_query.set("demo_two")
    assert page.record_count.cget("text") == "1 / 2 phiên"
    assert page.capture_table.selection() == (str(pending.folder),)
    page.capture_query.set("missing")
    assert page.capture_table.empty.winfo_manager() and not page.analyze_action.winfo_manager()
    assert all(b.instate(["disabled"]) for b in (page.view_action, page.open_action, page.export_action))
    page.capture_query.set("")
    assert not page.capture_table.empty.winfo_manager()
    assert not page.capture_table.selection()


def test_settings_tabs_and_key_visibility(window, monkeypatch):
    monkeypatch.setattr("gui.pages.settings.local_qwen_enabled", lambda: False)
    monkeypatch.setattr("gui.pages.settings.is_configured", lambda: False)
    window.show_page("Settings")
    settings = window._pages["Settings"]
    window.update()
    assert settings.tabs.select() == str(settings.general)
    assert settings.local_button.winfo_manager() and not settings.off_button.winfo_manager()
    assert settings.mode_label.cget("text") == "AI đang tắt"
    settings.api_button.invoke()
    window.update()
    assert settings.tabs.select() == str(settings.api)
    settings.key.set("synthetic-only")
    settings.reveal_button.invoke()
    assert not settings.key_entry.cget("show")
    settings.toggle.invoke()
    window.update()
    assert settings.advanced_open and settings.advanced.winfo_manager()
    settings.tabs.select(settings.general)
    window.update()
    assert settings.key_entry.cget("show") == "*" and settings.key.get() == "synthetic-only"
    settings.toggle.invoke()
    window.update()
    assert not settings.advanced.winfo_manager()


def test_history_export_uses_its_selected_record(window,monkeypatch,tmp_path):
    first_s,first_r=evaluate("WEP",cipher_summary="WEP")
    second_s,second_r=evaluate("OWE")
    repo=window.service.repository;repo.save_assessment(first_s,first_r);repo.save_assessment(second_s,second_r)
    window.result=second_r;window.snapshot=second_s
    window.show_page("Assessment History");history=window._pages["Assessment History"]
    history.table.selection_set(first_r["assessment_id"])
    out=tmp_path/"selected.json"
    monkeypatch.setattr("gui.pages.history.filedialog.asksaveasfilename",lambda **kw:str(out))
    history.export();pump(window,lambda:not history.worker.busy)
    assert json.loads(out.read_text())["result"]["assessment_id"]==first_r["assessment_id"]


def test_quick_advanced_compare_marks_scope_not_risk_change():
    a,ra=evaluate("WPA2-Personal")
    b,rb=evaluate("WPA2-Personal",mode="advanced")
    data=comparison({"snapshot":a,"result":ra},{"snapshot":b,"result":rb})
    assert not data["compatible_risk_summary"]
    assert any(row["change"]=="Scope Change" for row in data["rows"])
    assert not any(row["change"].startswith("Newly Detected Risks") for row in data["rows"])


def test_presentation_hardening_wps_and_incomplete_are_not_false_security():
    s,r=evaluate("WPA2-Personal",pmf_capable=False,pmf_required=False,wps_advertised=True)
    o=overview({"snapshot":s,"result":r,"ai_analyses":[]})
    assert not o["risks"] and o["improvements"] and o["observations"]
    assert o["result"]=="No Risk Findings Detected in Available Data"
    assert not any("WPS" in item["title"] for item in o["strengths"])
    s,r=evaluate()
    assert overall_result(r)=="Insufficient Evidence"


def test_comparison_shows_configuration_changes_even_with_same_status():
    a,ra=evaluate("WPA2-Personal",mode="advanced",password_min_length=12)
    b,rb=evaluate("WPA2-Personal",mode="advanced",password_min_length=16)
    data=comparison({"snapshot":a,"result":ra},{"snapshot":b,"result":rb})
    assert any(row["check"]=="Declared minimum passphrase length" and row["change"]=="Configuration Changes" for row in data["rows"])


def test_scanner_device_controls_empty_states_and_filter(window, monkeypatch):
    """Drive the display with synthetic records, without calling a collector."""
    from secure_wave.domain.models import ScanResult

    monkeypatch.setattr("gui.pages.scanner.platform.system", lambda: "Linux")
    monkeypatch.setattr(window, "linux_adapters", [])
    window.show_page("Wi-Fi Scanner")
    page = window._pages["Wi-Fi Scanner"]
    assert page.empty.winfo_manager() and not page.table_box.winfo_manager()
    assert not page.selection_box.winfo_manager()
    assert page.info_button.master is page.reload_button.master is page.scan_button.master
    assert page.scan_button.instate(["disabled"]) and page.info_button.instate(["disabled"])
    assert page.reload_button.cget("style") == "ScanPrimary.TButton"

    adapter = {"id": "demo", "bus": "USB", "description": "USB mô phỏng"}
    window.linux_adapters = [adapter]
    page.interfaces.configure(values=["demo | USB | USB mô phỏng"])
    page.interfaces.current(0)
    assert page.scan_button.instate(["!disabled"]) and page.info_button.instate(["!disabled"])
    assert page.reload_button.cget("style") == "ScanTool.TButton"
    networks = [AccessPoint(f"Mẫu {i}", f"02:00:00:00:00:0{i}", "demo", "synthetic") for i in (1, 2)]
    page.scanned(ScanResult(networks, interfaces=[adapter]))
    assert page.table_box.winfo_manager() and page.selection_box.winfo_manager()
    assert not page.empty.winfo_manager() and page.start_button.instate(["disabled"])
    page.table.selection_set("1")
    window.update()
    assert page.start_button.instate(["!disabled"])
    page.query.set("MẪU 2")
    assert page.selected() == networks[1] and page.count.cget("text") == "1 / 2"
    page.query.set("không khớp")
    assert page.empty.winfo_manager() and not page.selection_box.winfo_manager()
    assert page.count.cget("text") == "0 / 2" and page.start_button.instate(["disabled"])
    assert "Không có mạng" in page.empty.title.cget("text")
    page.query.set("00:01")
    assert page.table.get_children() == ("0",)
    page.reset_scan()
    assert not page.query.get() and not page.table_box.winfo_manager()
    assert "Sẵn sàng" in page.empty.title.cget("text")


def test_scanner_active_job_swaps_scan_for_stop(window, monkeypatch):
    monkeypatch.setattr("gui.pages.scanner.platform.system", lambda: "Linux")
    window.show_page("Wi-Fi Scanner")
    page = window._pages["Wi-Fi Scanner"]
    window.job_owner = page
    try:
        pump(window, lambda: page.cancel_button.winfo_manager() == "grid")
        assert not page.scan_button.winfo_manager() and page.reload_button.instate(["disabled"])
        assert page.empty.title.cget("text") == "Đang xử lý"
        page.status.set("Đang phân tích AI")
        assert page.steps.current == 2
    finally:
        window.job_owner = None
    pump(window, lambda: page.scan_button.winfo_manager() == "grid")
    assert not page.cancel_button.winfo_manager() and page.reload_button.instate(["!disabled"])


def test_linux_scanner_capture_evidence_export_flow(window, monkeypatch, tmp_path):
    from types import SimpleNamespace
    from collector.linux import parse_scan
    from application.wifi_evidence.service import WifiEvidenceService
    from tests.test_linux_collector import SCAN
    from tests.wifi_evidence.fixtures import synthetic_row
    monkeypatch.setattr("gui.pages.scanner.platform.system", lambda: "Linux")
    adapter = {"id": "wlx123", "bus": "USB", "description": "Synthetic USB", "usb_id": "2357:010c"}
    monkeypatch.setattr("collector.linux.discover_adapters", lambda cancel=None: [adapter])
    result = parse_scan(SCAN, "wlx123"); result.interfaces = [adapter]
    monkeypatch.setattr("collector.linux.scan", lambda ident, cancel: result)
    window.selected_ap = window.selected_adapter = None
    window.show_page("Wi-Fi Scanner")
    scanner = window._pages["Wi-Fi Scanner"]
    scanner.load_adapters(); pump(window, lambda: not scanner.worker.busy)
    assert scanner.interface.get() == "wlx123 | USB | Synthetic USB"
    assert window.selected_adapter == adapter and window.scan_result == result
    scanner.scan(); pump(window, lambda: not scanner.worker.busy)
    scanner.query.set("Mạng"); window.update()
    assert len(scanner.table.get_children()) == 1
    scanner.sort("Channel")
    scanner.table.selection_set(scanner.table.get_children()[0]); scanner.choose()
    capture = window._pages["Import & Capture"]
    assert "2357:010c" in capture.live_target.get()
    row = synthetic_row(); row["wlan.fixed.beacon"] = ["100"]
    reader = SimpleNamespace(read=lambda *args, **kwargs: [row], version="synthetic", unsupported=[])
    capture.service = WifiEvidenceService(reader)
    def collect(adapter, target, duration, path, cancel, report):
        path.write_bytes(b"synthetic test only")
    monkeypatch.setattr(capture.live, "run", collect)
    monkeypatch.setattr("gui.pages.capture_evidence.messagebox.askyesno", lambda *a, **kw: True)
    monkeypatch.setattr("gui.pages.capture_evidence.filedialog.askdirectory", lambda **kw: str(tmp_path))
    capture.start_live()
    pump(window, lambda: capture.compact is not None and not capture.worker.busy)
    assert capture.quality["status"] == "EVIDENCE_READY"
    assert capture.full_evidence["extensions"]["collection"]["source"] == "live_capture"
    capture.run_ai(); pump(window, lambda: not capture.worker.busy)
    assert capture.analysis["error"]["code"] == "AI_NOT_CONFIGURED"
    assert "Chưa bật AI" in capture.status.get()
    capture.export_bundle(); pump(window, lambda: not capture.worker.busy)
    assert (tmp_path / capture.full_evidence["assessment_id"] / "manifest.json").exists()


def test_close_waits_for_worker_cleanup(window, monkeypatch):
    owner = Mock(); window.job_owner = owner; window.closing = False
    monkeypatch.setattr("tkinter.messagebox.askyesno", lambda *args, **kwargs: True)
    scheduled, destroyed = [], []
    monkeypatch.setattr(window, "after", lambda delay, call: scheduled.append(call))
    monkeypatch.setattr(window, "destroy", lambda: destroyed.append(True))
    window._close()
    owner.worker.cancel.set.assert_called_once()
    assert scheduled and not destroyed
    window.job_owner = None
    scheduled.pop()()
    assert destroyed
    window.closing = False

def test_saved_history_and_storage_controls(window, monkeypatch, tmp_path):
    from application.wifi_evidence.service import WifiEvidenceService
    from application.wifi_evidence.workflow import persist_assessment
    from tests.wifi_evidence.fixtures import BSSID, synthetic_assessment

    window.show_page("Settings")
    page = window._pages["Settings"]
    destination = tmp_path / "new location"
    monkeypatch.setattr("gui.pages.settings.filedialog.askdirectory", lambda **kwargs: str(destination))
    page.browse_storage()
    assert page.storage_path.get() == str(destination)
    page.restore_storage()
    assert destination in window.assessment_storage.roots()

    archive = destination / "TestAP__2026-12-15_20-45-01__b1c2d3"
    archive.mkdir()
    data = WifiEvidenceService().build_evidence(synthetic_assessment(), BSSID)
    persist_assessment(data, archive, "capture.pcapng", lambda stage: None)
    window.show_page("Assessment History")
    history = window._pages["Assessment History"]
    assert history.capture_table.get_children() == (str(archive),)
    history.capture_query.set("no matching target")
    assert not history.capture_table.get_children()
    history.capture_query.set("test")
    history.capture_filter.set("NO_EVIDENCE")
    history.render_captures()
    assert not history.capture_table.get_children()
    history.capture_filter.set("Tất cả trạng thái")
    history.sort_captures(4)
    history.capture_table.selection_set(str(archive))
    history.view_capture()
    assert window._current_page == "Assessment Results"
    results = window._pages["Assessment Results"]
    assert [results.tabs.tab(tab, "text") for tab in results.tabs.tabs()] == [
        "Kết luận", "Tiêu chí", "Số liệu mạng"]
    assert list(results.details) == ["Căn cứ đánh giá", "Dữ liệu Wi-Fi", "Nguồn tham khảo"]
    assert results.views["criteria"].rows
    results.tabs.select(results.views["figures"])
    window.update()
    assert results.views["figures"].compact["observations"] == data["compact"]["observations"]
    assert window.title().startswith("LukaSec")
    assert window.winfo_class().casefold() == "lukasec"
    rail = window._nav_buttons["Settings"].master
    assert any(child.winfo_class() == "Label" and child.cget("text") == "LukaSec"
               for child in rail.winfo_children())
    results.tabs.select(results.views["ai"])
    assert "Chưa có kết luận" in results.views["ai"].text.get("1.0", "end")
    import tkinter as tk
    from tkinter import ttk

    assert not any(isinstance(w, ttk.Menubutton) for w in results.bar.winfo_children())
    assert {w.cget("text") for w in results.bar.pack_slaves() if isinstance(w, ttk.Button)} == {
        "Căn cứ đánh giá", "Đầu vào AI"}
    for button, expected in ((results.basis_button, list(results.details)), (results.ai_button, ["Đầu vào"])):
        button.invoke()
        window.update()
        dialog = next(w for w in results.winfo_children() if isinstance(w, tk.Toplevel))
        tabs = next(w for w in dialog.winfo_children() if isinstance(w, ttk.Notebook))
        assert [tabs.tab(t, "text") for t in tabs.tabs()] == expected
        for tab in tabs.tabs():
            tabs.select(tab)
            window.update()
            content = dialog.nametowidget(tab).text.get("1.0", "end")
            assert content.strip()
            assert "Ghi chú cấu hình" not in content and "Đã nhập 0/3" not in content
            if button is results.ai_button:
                assert "Đầu vào được dựng lại" in content and "risk_policy" in content
                assert "TestAP" not in content and BSSID not in content
        dialog.destroy()
    assert not (archive / "ai_output.json").exists()
    assert results.values[1].cget("text") == "Chưa đánh giá"
    assert window.assessment_library.records()[0][0].risk == "INSUFFICIENT_EVIDENCE"
    history.refresh()
    history.capture_filter.set("Chưa đủ bằng chứng")
    history.render_captures()
    assert not history.capture_table.get_children()
    history.capture_filter.set("Chưa đánh giá")
    history.render_captures()
    assert history.capture_table.item(str(archive), "values")[-1] == "Chưa đánh giá"
    history.capture_filter.set("Đã xếp mức")
    history.render_captures()
    assert not history.capture_table.get_children()


def test_results_without_session_do_not_show_example_data(window):
    window.show_page("Assessment Results")
    results = window._pages["Assessment Results"]
    assert results.tabs.select() == str(results.views["ai"])
    assert not results.views["criteria"].rows
    assert results.basis_button.instate(["disabled"]) and results.ai_button.instate(["disabled"])
    for tab in ("criteria", "figures"):
        assert results.tabs.tab(results.views[tab], "state") == "disabled"
    assert "Chưa có phiên đánh giá" in results.views["ai"].text.get("1.0", "end")


def test_network_chart_values_and_missing_data():
    from gui.pages.network_charts import frame_groups, rssi_bounds
    assert frame_groups({"total_frames": 8, "subtypes": {"Beacon": 5, "Probe Response": 2, "Other": 1}}) == (5, 2, 1)
    assert frame_groups({"total_frames": 4, "subtypes": {"Beacon": 4}}) == (4, 0, 0)
    for total, types in [(0, {}), (5, {}), (5, {"Beacon": 4}), (2, {"Beacon": 3}), (None, {})]:
        assert frame_groups({"total_frames": total, "subtypes": types}) is None
    assert rssi_bounds({"min": -62, "max": -37}) == (-62, -37)
    assert rssi_bounds({"min": -41, "max": -41}) == (-41, -41)
    for signal in [{}, {"min": -40}, {"min": -30, "max": -40}, {"min": None, "max": None}]:
        assert rssi_bounds(signal) is None


@pytest.mark.parametrize("width,height", [(730, 335), (990, 455), (1740, 820)])
def test_figures_resize_and_forget_previous_observations(window, width, height):
    import tkinter as tk
    from gui.pages.network_charts import NetworkFigures
    # A dedicated surface works even when the main test window is withdrawn.
    top = tk.Toplevel(window)
    try:
        top.geometry(f"{width}x{height}+0+0")
        panel = NetworkFigures(top)
        panel.pack(fill="both", expand=True)
        def labels():
            top.update()
            return [panel.canvas.itemcget(i, "text") for i in panel.canvas.find_all()
                    if panel.canvas.type(i) == "text"]
        panel.set({"target": {"channel": 8, "frequency_mhz": 2447, "band": "2.4 GHz"},
                   "capture": {"duration_seconds": 1.246},
                   "radio_environment": {"rssi_dbm": {"min": -62, "max": -37, "samples": 4}},
                   "observations": {"frame_statistics": {"total_frames": 4, "subtypes": {"Beacon": 3, "Probe Response": 1}}}})
        values = labels()
        for value in ("2447 MHz", "-62 đến -37 dBm", "1,25 giây", "Khung tin thu được", "Quảng bá", "3", "1"):
            assert value in values
        bounds = panel.canvas.bbox("all")
        assert bounds[0] >= -2 and bounds[1] >= 0
        assert bounds[2] <= panel.canvas.winfo_width() + 2 and bounds[3] <= panel.canvas.winfo_height()
        panel.set({"observations": {"frame_statistics": {"total_frames": 0}}})
        values = labels()
        assert "Chưa ghi nhận" in values and "Chưa có khung tin" in values and "0" in values
        assert "2447 MHz" not in values and "-62 đến -37 dBm" not in values
        panel.set(None)
        assert not labels()
    finally:
        top.destroy()


def test_compact_import_selection_and_switching_files(window, tmp_path, monkeypatch):
    from tests.wifi_evidence.fixtures import synthetic_row, synthetic_assessment
    from gui.pages import capture_evidence

    window.show_page("Import & Capture")
    page = window._pages["Import & Capture"]
    assert page.empty.winfo_manager() and not page.body.winfo_manager()
    assert not hasattr(page, "live_controls") or not page.live_controls.winfo_manager()
    assert page.primary.instate(["disabled"])
    row = synthetic_row()
    row["wlan.fixed.beacon"] = ["100"]
    other = synthetic_row(number=2, akm="8", pmfc="True", pmfr="True")
    other["wlan.fixed.beacon"] = ["100"]
    other["wlan.bssid"] = ["02:11:22:33:44:66"]
    other["wlan.ssid"] = ["4c6162"]
    def inspect(path, cancel):
        data = synthetic_assessment([row, other] if path.name == "two.pcap" else [row])
        return data, data.access_points()
    monkeypatch.setattr(page.service, "inspect_capture", inspect)
    page.open_capture(tmp_path / "two.pcap")
    pump(window, lambda: not page.worker.busy)
    assert len(page.networks.get_children()) == 2
    assert not page.networks.selection() and page.primary.instate(["disabled"])
    page.networks.selection_set("1")
    pump(window, lambda: page.compact is not None and not page.worker.busy)
    assert page.primary.instate(["!disabled"]) and page._selection_matches()
    assert "assessment_id" not in page.preview.view.text.get("1.0", "end")
    technical = Mock()
    monkeypatch.setattr(capture_evidence, "text_dialog", technical)
    page.show_details()
    assert "assessment_id" in technical.call_args.args[2]
    page.open_capture(tmp_path / "one.pcapng")
    assert page.compact is None and page.primary.instate(["disabled"])
    pump(window, lambda: page.compact is not None and not page.worker.busy)
    assert page.networks.selection() == ("0",) and "PSK" in page.preview.view.text.get("1.0", "end")
    monkeypatch.setattr(capture_evidence, "is_configured", lambda: True)
    monkeypatch.setattr(capture_evidence, "local_qwen_enabled", lambda: True)
    save = Mock()
    monkeypatch.setattr(page, "save_assessment", save)
    page.refresh()
    page.primary.invoke()
    save.assert_called_once_with(analyze=True)


def test_main_report_explains_without_raw_references(window):
    from tests.test_scoped_assessment import EXPECT, fixture, decision
    from ai_core.decision import assemble
    from gui.pages.assessment_summary import short_review, key_facts

    for case, (_, key, _) in EXPECT.items():
        payload = fixture(case)
        report = assemble(**payload, decision=decision(payload, key), model="synthetic-test")
        parts = short_review(report, report, payload["evidence"], "")
        assert not any(text.startswith("•") or "Nên làm gì" in text or "Vì sao có" in text for text, _ in parts)
        assert "advertisement-" not in str(parts) and "wifi." not in str(parts)
        facts = dict(key_facts(report, payload["evidence"]))
        if case == "pmf_off":
            assert facts["PMF"] == "Không hỗ trợ" and "PMF" in str(parts)
        elif case == "owe":
            assert "OWE" in facts["Chuẩn bảo mật"] and facts["Mã hóa"] != "Không mã hóa"
        elif case == "open":
            assert facts["Mã hóa"] == "Không mã hóa"
        elif case == "conflict":
            assert "mâu thuẫn" in str(parts) and facts["PMF"] == "Có khác biệt"


def test_criteria_match_observations_and_assessment_policy():
    from gui.pages.assessment_tables import criterion_rows
    from processing.scoped_assessment import mechanism_ledger
    from tests.test_scoped_assessment import EXPECT, fixture

    for case in EXPECT:
        ledger = mechanism_ledger(fixture(case)["evidence"])
        rows = criterion_rows(ledger)
        assert all(value and rule for _, value, rule, _ in rows)
        assert {state for _, _, _, state in rows} == {r["status"] for r in ledger["criteria"]}
        indexed = {title: (seen, rule, state) for title, seen, rule, state in rows}
        pmf, rule, state = indexed["Bảo vệ khung quản lý (PMF)"]
        if case == "pmf_off":
            assert (pmf, state) == ("Không hỗ trợ", "NEEDS_IMPROVEMENT") and "WPA2" in rule
        elif case == "transition":
            assert pmf == "Tùy chọn" and state == "GOOD" and "chuyển tiếp" in rule
        elif case == "conflict":
            assert "mâu thuẫn" in pmf and state == "UNKNOWN"
        elif case == "wps":
            seen, condition, grade = indexed["WPS"]
            assert "quảng bá" in seen and "PIN" in condition and grade == "UNKNOWN"
        elif case == "open":
            assert indexed["Mã hóa"][2] == "POOR" and state == "NOT_APPLICABLE"
        elif case == "owe":
            assert indexed["Mã hóa"][2] == "GOOD" and indexed["Xác thực"][2] == "NEEDS_IMPROVEMENT"


@pytest.mark.parametrize("case,protection,gaps", [
    ("pmf_off", ("WPA2-Personal", "PSK", "CCMP-128"), ("PMF", "ngắt kết nối")),
    ("sae", ("WPA3-Personal", "SAE", "CCMP-128", "PMF"), ()),
    ("wps", ("WPA2-Personal", "PSK", "PMF"), ()),
    ("transition", ("WPA2", "PSK", "WPA3", "SAE"), ("PSK", "SAE")),
    ("open", ("Mạng mở", "không mã hóa"), ("bị lộ",)),
    ("owe", ("OWE", "CCMP-128"), ("không xác thực danh tính",)),
    ("wpa_tkip", ("WPA1", "TKIP"), ("TKIP", "WPA1")),
    ("wep", ("WEP40",), ("WEP40",)),
    ("missing", ("Chưa xác định",), ()),
    ("conflict", ("WPA2-Personal",), ()),
    ("pmf_mismatch", ("WPA3-Personal",), ("tùy chọn", "PMF")),
])
def test_link_review_names_mechanisms_and_only_observed_gaps(case, protection, gaps):
    from tests.test_scoped_assessment import fixture
    from processing.scoped_assessment import mechanism_ledger
    from gui.pages.assessment_summary import link_summary, observed_gaps

    evidence = fixture(case)["evidence"]
    ledger = mechanism_ledger(evidence)
    intro = link_summary(ledger, evidence)
    limits = observed_gaps(ledger, evidence)
    assert all(term in intro for term in protection)
    assert bool(limits) == bool(gaps)
    assert all(term in " ".join(limits) for term in gaps)
    assert "WPS" not in " ".join(limits)


def test_mixed_profile_keeps_distinct_limitations_and_repeated_beacons_do_not_duplicate_them():
    from copy import deepcopy
    from tests.test_scoped_assessment import fixture
    from processing.scoped_assessment import mechanism_ledger
    from gui.pages.assessment_summary import link_summary, observed_gaps

    evidence = fixture("mixed")["evidence"]
    variant = evidence["advertised_security"][0]
    for key in ("pmf_capable", "pmf_required"):
        variant["features"][key]["value"] = False
    evidence["advertised_security"].append(dict(deepcopy(variant), evidence_id="advertisement-2"))
    ledger = mechanism_ledger(evidence)
    intro = link_summary(ledger, evidence)
    assert all(term in intro for term in ("WPA1", "WPA2-Personal", "PSK", "CCMP-128"))
    limits = observed_gaps(ledger, evidence)
    assert len(limits) == 2
    assert any("PMF" in text for text in limits) and any("WPA1" in text for text in limits)
    assert "TKIP" not in intro + " ".join(limits)


def test_group_cipher_gap_identifies_only_the_affected_traffic():
    from tests.test_scoped_assessment import fixture
    from processing.scoped_assessment import mechanism_ledger
    from gui.pages.assessment_summary import link_summary, observed_gaps

    evidence = fixture("wpa2_ccmp")["evidence"]
    evidence["advertised_security"][0]["features"]["group_cipher"]["value"][0]["name"] = "TKIP"
    ledger = mechanism_ledger(evidence)
    intro = link_summary(ledger, evidence)
    assert "riêng dùng CCMP-128" in intro and "nhóm dùng TKIP" in intro
    gap, = observed_gaps(ledger, evidence)
    assert "nhóm" in gap and "riêng" not in gap

def test_defense_actions_show_only_available_model_data():
    from gui.pages.results import input_sections
    from tests.test_scoped_assessment import fixture, decision
    from ai_core.decision import assemble, task

    assert not input_sections({"compact": {"advertised_security": []}, "report": None})
    payload = fixture("wpa2_ccmp")
    report = assemble(**payload, decision=decision(payload, "protected_link"), model="test-model")
    result = dict(compact=payload["evidence"], knowledge=payload["knowledge"], report=report)
    sections = input_sections(result)
    assert list(sections) == ["Đầu vào", "Phản hồi AI"]
    assert json.loads(sections["Đầu vào"]()[-1][0]) == task(**payload)[0]
    assert json.loads(sections["Phản hồi AI"][-1][0]) == report["decision"]
    result["knowledge"] = []
    assert "Thiếu dữ liệu" in input_sections(result)["Đầu vào"]()[0][0]


def test_connected_policy_card_and_capture_review_are_independent(window, monkeypatch, tmp_path):
    from tests.test_passphrase_policy import simulated_session
    folder = simulated_session(monkeypatch, tmp_path, "demo-345")
    window.latest_assessment = {"folder": folder}
    window.show_page("Assessment Results")
    view = window._pages["Assessment Results"]
    window.update_idletasks()
    assert view.cards[1].caption.cget("text") == "Rủi ro liên kết"
    summary = view.views["ai"].text.get("1.0", "end")
    assert "Mật khẩu Wi-Fi" in summary and "Ngắn hơn 12" in summary and "demo-345" not in summary
    rows = view.views["criteria"].rows
    labels = [r[0] for r in rows]
    assert labels.index("Mật khẩu Wi-Fi") == labels.index("Xác thực") + 1
    assert rows[labels.index("Mật khẩu Wi-Fi")][-1] == "NEEDS_IMPROVEMENT"
    window.latest_assessment = None
    monkeypatch.setattr(window.assessment_library, "records", lambda: ([], []))
    view.refresh()
    assert view.cards[1].caption.cget("text") == "Mức rủi ro"
    assert "Mật khẩu Wi-Fi" not in view.views["ai"].text.get("1.0", "end")
