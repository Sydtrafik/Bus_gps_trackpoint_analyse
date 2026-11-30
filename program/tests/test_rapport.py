#!/usr/bin/env python3
"""
Tests for rapport/byg_rapport.py og skabelon_v1.3.html med rapportdata fra lav_rapportdata_v1.3.py - lille syntetisk
datasæt -> rapportdata -> HTML. (Til og med 1.13.0 testede filen rapportdata v1.1 og skabelon.html, som er fjernet.)

Koer:  python tests/test_rapport.py        (ren python)   eller   python -m pytest tests/test_rapport.py
Sæt PYTHONUTF8=1 i miljøet. Browsertestene kræver playwright (pip install playwright, og en browser: Edge eller
Chromium); uden den springes de over ("SKIP"), og de øvrige tests kører.

Data: se tests/syntetisk.py. Før 10 m/s overalt, efter: halv fart i en zone om indsnævringen ved 300 m.
Kendt: køretid før 60 s, efter 72 s (+12 s), indsnævringens ekstra tid 12,0 s.
Tester byg_rapport (mærker, kort, afvist skabelon, advarsler), at der ikke er tur-id i rapportdata, og to
strækninger i browseren.
Fjernet i 1.14.0 (testede rapportdata v1.1's format og skabelon.html, som er fjernet; det samme testes for v1.2 og
v1.3 i test_rapport_v12.py og test_rapport_v13.py): test_rapportdata_indhold, test_kun_en_periode_rapportdata, test_to_straekninger_rapportdata, test_browser_foer_efter_ingen_js_fejl_og_klik, test_browser_kun_en_periode_viser_niveauer, test_browser_kontrolkrav_advarer_og_faa_ture_vises_som_streg.
"""
import json
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "rapport"))
import syntetisk as S  # noqa: E402
import test_rapport_v12 as T12  # noqa: E402  (konstrueret turtabel)
import test_rapport_v13 as T13  # noqa: E402  (lav_rapportdata_v1.3)
import byg_rapport as B  # noqa: E402

Z = S.Z
R = T13.R13
SKABELON = (ROOT / "rapport" / "skabelon_v1.3.html").read_text(encoding="utf-8")
STOPPESTEDER = [{"navn": "Stop X", "retning": 1, "lat": S.lat_af(100), "lon": S.LON0 + 0.00002},
                {"navn": "Stop X", "retning": 2, "lat": S.lat_af(140), "lon": S.LON0 - 0.00002}]


def _doc(tmp, kun_a=False, to=False, **kw):
    cfg = Z.laes_config(S.skriv_config(tmp, to_straekninger=to, **kw))
    lg, af = (S.LAENGDE_2, S.AFSTANDE_2) if to else (S.L, S.AFSTANDE_1)
    per = S.perioder(S.fart_kink, cfg, laengde=lg, afstande=af, kun_a=kun_a)
    zj, _ = Z.beregn(cfg, per, log=lambda *a: None)
    return R.bygg(cfg, per, zj, T12._turtabel(per), log=lambda *a: None)


def _rap(**extra):
    return {"titel": "Test af skabelonen", "undertitel": "Syntetiske ture", "forbehold": ["Kun test."], **extra}


def test_ingen_tur_id_i_rapportdata():
    with tempfile.TemporaryDirectory() as tmp:
        d = _doc(tmp)
    tekst = json.dumps(d, ensure_ascii=False)
    assert "Turreference" not in tekst
    for ref in ("A000", "A001", "B000", "B001", "A051", "B051"):
        assert ref not in tekst, ref


def test_byg_html_uden_maerker_og_uden_kort():
    with tempfile.TemporaryDirectory() as tmp:
        d = _doc(tmp)
    h = B.byg(d, SKABELON)
    for mark in ("{{TITEL}}", "__RAPPORTDATA__", "/*__ECHARTS__*/", "/*__VEJKORT_JS__*/", "/*__VEJKORT_CSS__*/"):
        assert mark not in h, mark
    assert "<title>Test af skabelonen</title>" in h
    assert "Apache License" in (ROOT / "rapport" / "vendor" / "ECHARTS-LICENSE.txt").read_text(encoding="utf-8")
    assert "Vejkort.lav(" in h                # skabelonens kortkode er med, men vejkort.js selv er ikke indlejret
    assert "const Vejkort" not in h and "leaflet" not in h.lower() and "tile.openstreetmap" not in h
    # selvstændig: ingen eksterne script/link-referencer
    assert "<script src" not in h and "<link " not in h
    # komfort-afgrænsningen står i skabelonen
    assert "hele strækningen (opbremsning og acceleration langs vejen), ikke stødet over selve bumpet" in h


def test_byg_html_med_kort():
    with tempfile.TemporaryDirectory() as tmp:
        d = _doc(tmp, rapport={"titel": "Med kort", "kort": True})
    assert d["meta"]["kort"]["aktiv"] is True
    h = B.byg(d, SKABELON)
    assert "const Vejkort" in h and ".vk-svg" in h and "tile.openstreetmap" not in h and "leaflet" not in h.lower()
    assert '"grund"' not in h                                    # uden vejkort.json: kun punkterne
    grund = {"omraade": [55.0, 8.0, 55.01, 8.02], "enhed": 1e-5, "hentet": "2026-11-25", "veje": [[3, "Testvej", [100, 100, 50, 50]]], "bygninger": [], "detaljer": []}
    h = B.byg(d, SKABELON, vejkort=grund)
    assert '"grund":{"omraade":[55.0,8.0,55.01,8.02]' in h and "Testvej" in h
    assert {round(p["lat"], 3) for p in B.kort_punkter(d)} >= {round(d["meta"]["straekninger"][0]["linje"][0][0], 3)}
    # kendt negativ: en egen kopi af en skabelon fra før 1.10.0 (Leaflet-mærker) bygges stadig, men uden kort
    gl = SKABELON.replace("/*__VEJKORT_JS__*/", "/*__LEAFLET_JS__*/").replace("/*__VEJKORT_CSS__*/", "/*__LEAFLET_CSS__*/")
    h = B.byg(d, gl, vejkort=grund)
    assert "const Vejkort" not in h and "__LEAFLET" not in h


def test_byg_afviser_skabelon_uden_maerker():
    try:
        B.byg({"meta": {"titel": "x"}}, "<html></html>")
    except SystemExit as e:
        assert "præcis én" in str(e)
        return
    raise AssertionError("forventede SystemExit")


# ------------------------------------------------------------------ browsertests

def _browser(p):
    for kw in ({"channel": "msedge"}, {"channel": "chrome"}, {}):
        try:
            return p.chromium.launch(**kw)
        except Exception:      # noqa
            continue
    return None


def _med_browser(d, navn, fn, skabelon=None):
    """Kør fn(sider, fejl) mod HTML bygget af d. Returnerer False hvis playwright/browser mangler."""
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        print(f"SKIP {navn}: playwright er ikke installeret")
        return False
    with tempfile.TemporaryDirectory() as tmp:
        sti = Path(tmp) / "rapport.html"
        sti.write_text(B.byg(d, skabelon or SKABELON), encoding="utf-8")
        with sync_playwright() as p:
            b = _browser(p)
            if b is None:
                print(f"SKIP {navn}: ingen browser (Edge/Chrome/Chromium) kunne startes")
                return False
            fejl = []

            def ny(bredde):
                pg = b.new_page(viewport={"width": bredde, "height": 900})
                pg.on("pageerror", lambda e: fejl.append(str(e)))
                pg.on("console", lambda m: fejl.append(m.text) if m.type == "error" and "tile.openstreetmap" not in m.text
                      and "Failed to load resource" not in m.text and "ERR_" not in m.text else None)
                pg.goto(sti.as_uri())
                pg.wait_for_function("window.RAPPORT_KLAR === true")
                pg.wait_for_timeout(400)
                return pg
            fn(ny, fejl)
            b.close()
    return True


TOMME = ("[...document.querySelectorAll('.graf')].filter(e => { const c = echarts.getInstanceByDom(e); "
         "return !c || !c.getOption().series.length || e.clientWidth < 100; }).map(e => e.id)")
TXT = "(i) => document.getElementById(i).innerText.replace(/\\s+/g,' ').trim()"


def test_browser_to_straekninger_vaelger_stop_pr_retning_og_kort():
    with tempfile.TemporaryDirectory() as tmp:
        d = _doc(tmp, to=True, rapport=_rap(stoppesteder=STOPPESTEDER, kort=True))

    def marks(pg):
        return pg.evaluate("""() => { const s = echarts.getInstanceByDom(document.getElementById('c-fart')).getOption().series.find(x => x.markLine);
            return s.markLine.data.map(m => [m.label.formatter, m.xAxis]); }""")

    def fn(ny, fejl):
        for bredde in (1440, 375):
            pg = ny(bredde)
            assert pg.evaluate(TOMME) == [], pg.evaluate(TOMME)
            assert pg.evaluate("document.documentElement.scrollWidth") <= pg.evaluate("window.innerWidth"), f"vandret scroll ved {bredde} px"
            if bredde == 375:
                pg.close()
                continue
            vael = pg.evaluate("[...document.querySelectorAll('#s-knapper button')].map(b => b.innerText)")
            assert vael == ["Strækning A", "Strækning B"], vael
            assert pg.evaluate("document.querySelector('#s-knapper button.on').innerText") == "Strækning A"
            assert "Strækning A" in pg.evaluate(TXT, "omfang")
            assert "+12 s" in pg.evaluate(TXT, "k1") and "Indsnævring B" in pg.evaluate(TXT, "t-zone")
            # stoppesteder pr. retning i fartprofilen: begge retninger -> begge stolper med retning i navnet
            navne = [m[0] for m in marks(pg)]
            assert "Stop X (retn. 1)" in navne and "Stop X (retn. 2)" in navne, navne
            KORT_NAVNE = "[...document.querySelectorAll('#kort .vk-lag .vk-lbl')].map(t => t.textContent)"
            n_b = pg.evaluate(KORT_NAVNE)
            assert "Stop X (retn. 1)" in n_b and "Stop X (retn. 2)" in n_b and pg.locator('#kort .vk-svg').count() == 1, n_b
            pg.click('.knapper[data-f="ret"] button:nth-child(2)')                  # retning 1
            m1 = marks(pg)
            assert [m for m in m1 if m[0].startswith("Stop X")] == [["Stop X", "100"]], m1
            n_1 = pg.evaluate(KORT_NAVNE)
            assert len(n_1) == len(n_b) - 1 and "Stop X" in n_1, (n_1, n_b)       # kortet viser kun retning 1's stoppested
            pg.click('.knapper[data-f="ret"] button:nth-child(3)')                  # retning 2 (omvendt: kørselsretningen fra venstre)
            m2 = marks(pg)
            bin_max = d["meta"]["straekninger"][0]["bin_max_m"]                     # 590: strækningen er 599,99999 m
            assert [m for m in m2 if m[0].startswith("Stop X")] == [["Stop X", str(int(bin_max - 140))]], m2
            # skift til strækning B: nye elementer, nøgletal og tabel; ingen stoppesteder; retningsvalget nulstilles ikke ugyldigt
            pg.click('#s-knapper button:nth-child(2)')
            assert pg.evaluate("window.RAPPORT.state.s") == "b"
            assert "Strækning B" in pg.evaluate(TXT, "omfang")
            assert pg.evaluate("[...echarts.getInstanceByDom(document.getElementById('c-fart')).getOption().series.find(x => x.markLine).markLine.data.map(m => m.label.formatter)]") == ["Bump C"]
            assert "Bump C" in pg.evaluate(TXT, "t-zone") and "Indsnævring B" not in pg.evaluate(TXT, "t-zone")
            assert pg.evaluate("document.getElementById('t-zone').innerText").count("Bump C") == 1
            k1 = pg.evaluate(TXT, "k1")
            assert "60 → 60 s" in k1, k1
            assert pg.evaluate(TOMME) == []
            pg.close()
        assert fejl == [], fejl
    _med_browser(d, "test_browser_to_straekninger", fn)


def test_advarsel_om_standardtitel_og_forbehold():
    with tempfile.TemporaryDirectory() as tmp:
        d = _doc(tmp, rapport={"kort": False})
    assert d["meta"]["titel"] == R.R12.STANDARD_TITEL
    a = B.advarsler(d)
    assert any("pladsholder" in t for t in a) and any("forbehold" in t for t in a), a
    with tempfile.TemporaryDirectory() as tmp:
        d = _doc(tmp)
    assert [x for x in B.advarsler(d) if "pladsholder" in x or "forbehold" in x] == []
    # skabelonens nye pladsholder (hvad og hvor) giver også en advarsel; en udfyldt beskrivende titel gør ikke
    d["meta"]["titel"] = "Køretid og fart på <vejnavn> før og efter <ændring>"
    assert any("pladsholder" in t for t in B.advarsler(d))
    d["meta"]["titel"] = "Køretid og fart på Kvaglundvej før og efter bump"
    assert [x for x in B.advarsler(d) if "pladsholder" in x or "forbehold" in x] == []


def _run_all():
    tests = [(n, f) for n, f in sorted(globals().items()) if n.startswith("test_") and callable(f)]
    failed = 0
    for name, fn in tests:
        try:
            fn()
            print(f"PASS {name}")
        except Exception as e:  # noqa
            failed += 1
            import traceback
            print(f"FAIL {name}: {type(e).__name__}: {e}")
            traceback.print_exc()
    print(f"\n{len(tests) - failed} af {len(tests)} tests bestået")
    return 1 if failed else 0


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    sys.exit(_run_all())
