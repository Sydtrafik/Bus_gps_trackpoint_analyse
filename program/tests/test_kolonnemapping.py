#!/usr/bin/env python3
"""
Tests for kolonnemapping (config-sektionen kolonner:) i analyse_v2.3.py, turtabel_v1.2.py, skabeloner\\tjek_config.py
og skabeloner\\forbered.py. Syntetiske data fra test_v2.py (HAFAS-navne) og en kopi med omdøbte kolonner.

Kendt positiv: omdøbte kolonner + mapping giver samme output som HAFAS-navnene uden mapping.
Kendte negativer: omdøbt uden mapping, mapping til et navn, der ikke findes, ukendt nøgle og dobbelt navn giver en
dansk besked (ingen exception).

Koer:  python -m pytest tests/test_kolonnemapping.py     Sæt PYTHONUTF8=1 i miljøet.
"""
import copy
import importlib.util
import sys
import tempfile
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "skabeloner"))
import test_v2 as TV  # noqa: E402  (syntetiske ture og config)
import tjek_config as TJ  # noqa: E402
import forbered as FB  # noqa: E402


def _load(name, fname):
    spec = importlib.util.spec_from_file_location(name, ROOT / fname)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


V23 = _load("analyse_v2_3_kol", "analyse_v2.3.py")
TT12 = _load("turtabel_v1_2_kol", "turtabel_v1.2.py")
TT11 = _load("turtabel_v1_1_kol", "turtabel.py")
V23.logger.addHandler(TV._CAP)

OMD_D = {"Turreference": "TripRef", "Stop-navn": "StopName", "Stop-nummer": "StopNo",
         "Breddegrad (PLANLAGT)": "Latitude", "Længdegrad (PLANLAGT)": "Longitude", "Projektion": "Projection"}
OMD_L = {"Køredag": "OperatingDay", "Retningsflag": "Direction"}
MAPPING = {"details": dict(OMD_D), "list": {"Turnummer": "TripRef", "Turnummer (planlagt)": "PlannedTripNo",
                                            "Køredag": "OperatingDay", "Retningsflag": "Direction"}}


def _omdoeb(src, dst, details):
    """Kopi af en HAFAS-CSV med omdøbte kolonnenavne (uden HAFAS' tabulator og anførselstegn) i første række."""
    linjer = Path(src).read_text(encoding="utf-8-sig").splitlines(keepends=True)
    navne, tur = [], 0
    for c in linjer[0].rstrip("\r\n").split(";"):
        r = c.strip().strip('"').strip()
        if details:
            navne.append(OMD_D.get(r, r))
        elif r == "Turnummer":
            navne.append(["TripRef", "PlannedTripNo"][tur])
            tur += 1
        else:
            navne.append(OMD_L.get(r, r))
    Path(dst).write_text(";".join(navne) + "\n" + "".join(linjer[1:]), encoding="utf-8-sig")


def _datasaet(tmp):
    """(hafas-config, omdøbt-config med mapping, omdøbt-config uden mapping)."""
    tmp = Path(tmp)
    (tmp / "h").mkdir()
    (tmp / "o").mkdir()
    (tmp / "u").mkdir()
    d, l = TV.build_dataset(tmp / "h")
    od, ol = tmp / "o" / "Details.csv", tmp / "o" / "List.csv"
    _omdoeb(d, od, True)
    _omdoeb(l, ol, False)
    h = TV.base_config(tmp / "h", d, l)
    o = TV.base_config(tmp / "o", od, ol, extra={"kolonner": copy.deepcopy(MAPPING)})
    u = TV.base_config(tmp / "u", od, ol)
    return h, o, u


def _koer(cfg, *args):
    TV._CAP.lines.clear()
    rc = V23.main(["--config", str(cfg), "--period", "A", *args])
    out = Path(yaml.safe_load(Path(cfg).read_text(encoding="utf-8"))["data"]["output"]).parent
    return rc, out, TV.last_log()


def _med_kolonner(cfg, kolonner):
    c = yaml.safe_load(Path(cfg).read_text(encoding="utf-8"))
    c["kolonner"] = kolonner
    Path(cfg).write_text(yaml.safe_dump(c, allow_unicode=True, sort_keys=False), encoding="utf-8")
    return cfg


# ------------------------------------------------------------------ nøglesættet er det samme i alle filer
def test_noeglesaet_ens_i_alle_filer():
    for fil in ("details", "list"):
        assert sorted(TJ.KOLONNER[fil]) == sorted(V23.COLUMN_MAP_KEYS[fil])
    paakraevet = {f: [k for k, p in TJ.KOLONNER[f].items() if p] for f in TJ.KOLONNER}
    assert paakraevet["details"] == [V23.COLUMNS["details"][k] for k in V23.DETAILS_REQUIRED]
    assert paakraevet["list"] == [V23.COLUMNS["list"][k] for k in V23.LIST_REQUIRED]
    assert set(TJ.KOLONNER["list"]) == set(TT12.ANDRE_NOEGLER["list"]) | set(TT12.LISTE_NOEGLER)
    assert set(TJ.KOLONNER["details"]) == set(TT12.ANDRE_NOEGLER["details"])
    assert TJ.DATO_KOLONNER == V23.DEFAULTS["date_columns"] and TJ.TID_KOLONNER == V23.DEFAULTS["time_columns"]


# ------------------------------------------------------------------ analyse_v2.3
def test_omdoebt_med_mapping_giver_samme_output():
    """Kendt positiv: samme filer byte for byte som HAFAS-navnene uden mapping (n > 0 ture)."""
    with tempfile.TemporaryDirectory() as tmp:
        h, o, _u = _datasaet(tmp)
        rc_h, out_h, _ = _koer(h, "--export-segments")
        rc_o, out_o, log = _koer(o, "--export-segments")
        assert rc_h == 0 and rc_o == 0, log
        assert "Kolonnemapping (Details): Turreference = TripRef" in log
        for f in ("result.csv", "opsummering.csv", "kvalitet.csv", "kasserede_ture.csv", "segmenter.csv"):
            assert (out_h / f).read_bytes() == (out_o / f).read_bytes(), f
        assert len(TV.read(out_o, "result.csv")) > 0


def test_omdoebt_uden_mapping_giver_dansk_besked():
    """Kendt negativ: de påkrævede HAFAS-navne meldes manglende, ingen exception."""
    with tempfile.TemporaryDirectory() as tmp:
        _h, _o, u = _datasaet(tmp)
        rc, _out, log = _koer(u)
        assert rc == 1
        assert "PÅKRÆVEDE kolonner mangler: Turreference, Stop-navn, Stop-nummer" in log
        assert "List (List.csv): PÅKRÆVEDE kolonner mangler: Turnummer, Retningsflag" in log


def test_mapping_til_navn_der_ikke_findes():
    with tempfile.TemporaryDirectory() as tmp:
        _h, o, _u = _datasaet(tmp)
        k = copy.deepcopy(MAPPING)
        k["details"]["Turreference"] = "TripReference"
        rc, _out, log = _koer(_med_kolonner(o, k))
        assert rc == 1
        assert 'TripReference (kolonner > details > Turreference) [nærmeste i filen: "TripRef"]' in log


def test_forslag_kun_blandt_kolonner_der_ikke_bruges():
    """Mangler Breddegrad, må Længdegrad (en anden af værktøjets kolonner) ikke foreslås; en ubrugt kolonne må."""
    with tempfile.TemporaryDirectory() as tmp:
        h, _o, _u = _datasaet(tmp)
        d = Path(tmp) / "h" / "Details.csv"
        tekst = d.read_text(encoding="utf-8-sig")
        d.write_text(tekst.replace("Breddegrad (PLANLAGT)", "Nr2", 1), encoding="utf-8-sig")
        rc, _out, log = _koer(h)
        assert rc == 1 and "PÅKRÆVEDE kolonner mangler: Breddegrad (PLANLAGT)" in log
        assert "nærmeste i filen" not in log, log
        t = _tjek_cfg(tmp, h)
        assert len(t.fejl) == 1 and "Nærmeste i filen" not in t.fejl[0], t.tekst()
        d.write_text(tekst.replace("Breddegrad (PLANLAGT)", "Breddegrad (PLAN)", 1), encoding="utf-8-sig")
        rc, _out, log = _koer(h)
        assert rc == 1 and 'Breddegrad (PLANLAGT) [nærmeste i filen: "Breddegrad (PLAN)"]' in log


def test_ombytning_af_to_kolonnenavne():
    """Review-fund: bytter filen navnene på Stop-navn og Stop-nummer, giver ombytningen samme output (omdøbes én gang)."""
    with tempfile.TemporaryDirectory() as tmp:
        h, _o, _u = _datasaet(tmp)
        rc, out, _ = _koer(h)
        ref = (out / "result.csv").read_bytes()
        d = Path(tmp) / "h" / "Details.csv"
        tekst = d.read_text(encoding="utf-8-sig")
        hoved, rest = tekst.split("\n", 1)
        hoved = hoved.replace("Stop-navn", "#").replace("Stop-nummer", "Stop-navn").replace("#", "Stop-nummer")
        d.write_text(hoved + "\n" + rest, encoding="utf-8-sig")
        rc_u, out_u, _ = _koer(h)                                                 # kendt negativ: uden mapping
        uden = (out_u / "result.csv").read_bytes() if rc_u == 0 and (out_u / "result.csv").exists() else None
        assert uden != ref
        k = {"details": {"Stop-navn": "Stop-nummer", "Stop-nummer": "Stop-navn"}}
        rc2, out2, log = _koer(_med_kolonner(h, k))
        assert rc == 0 and rc2 == 0, log
        assert (out2 / "result.csv").read_bytes() == ref
        assert _tjek_cfg(tmp, h, k).fejl == []                                   # ombytning er lovlig i tjekket


def test_kolonne_brugt_to_gange_og_mappet_valgfri_mangler():
    """Review-fund: et mappet navn, der er en anden umappet kolonne eller en dato-/tidskolonne, er en fejl; en mappet
    valgfri kolonne, der ikke findes, er en fejl (ikke kun en advarsel)."""
    with tempfile.TemporaryDirectory() as tmp:
        h, o, _u = _datasaet(tmp)
        for kol, tekst in (({"details": {"Stop-navn": "Stop-nummer"}}, 'kolonnen "Stop-nummer" ville blive brugt både'),
                           ({"list": {"Retningsflag": "Turnummer"}}, 'kolonnen "Turnummer" ville blive brugt både'),
                           ({"details": {"Stop-navn": "Tid (REALTID) (+sekunder)"}}, "står også i date_columns/time_columns")):
            rc, _out, log = _koer(_med_kolonner(h, kol))
            assert rc == 1 and tekst in log and "Traceback" not in log, (kol, log)
            t = "\n".join(_tjek_cfg(tmp, h, kol).fejl)
            assert ("ville blive brugt både" in t or "står også i date_columns" in t), (kol, t)
        k = copy.deepcopy(MAPPING)
        k["list"]["Køredag"] = "OperatingDate"                                    # stavefejl i en valgfri kolonne
        rc, _out, log = _koer(_med_kolonner(o, k))
        assert rc == 1 and "kolonnen OperatingDate (kolonner > list > Køredag) findes ikke" in log, log


def test_ukendt_noegle_tomt_og_dobbelt_navn():
    with tempfile.TemporaryDirectory() as tmp:
        _h, o, _u = _datasaet(tmp)
        for kol, tekst in (({"details": {"Turref": "TripRef"}}, 'Mente du "Turreference"?'),
                           ({"detail": {"Turreference": "TripRef"}}, "kolonner > detail: kendes ikke"),
                           ({"details": {"Turreference": ""}}, "skal være kolonnens navn i din fil"),
                           ({"details": {"Turreference": "X", "Stop-navn": "X"}}, '"X" står både ved Turreference og Stop-navn'),
                           ("tekst", "'kolonner' skal være en sektion")):
            rc, _out, log = _koer(_med_kolonner(o, kol))
            assert rc == 1 and tekst in log, (kol, log)


def test_uden_kolonner_og_hafas_navne_som_vaerdi_er_som_foer():
    """kolonner: med HAFAS-navnene som værdi (eller tom) ændrer intet."""
    with tempfile.TemporaryDirectory() as tmp:
        h, _o, _u = _datasaet(tmp)
        rc, out, _ = _koer(h)
        ref = (out / "result.csv").read_bytes()
        rc2, out2, log = _koer(_med_kolonner(h, {"details": {"Turreference": "Turreference"}, "list": None}))
        assert rc == 0 and rc2 == 0 and (out2 / "result.csv").read_bytes() == ref
        assert "Kolonnemapping" not in log


# ------------------------------------------------------------------ turtabel_v1.2
def test_turtabel_rute_og_turnummer_med_mapping():
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        hl = tmp / "List.csv"
        hl.write_text('"\tTurnummer";"\tKøredag";"\tRute";"\tTurnummer";"\tRetningsflag"\n'
                      '"\t1001";"\t2025-08-04";"\t3A";"\t5011";1\n"\t1002";"\t2025-08-04";"\t3A";"\t5012";2\n',
                      encoding="utf-8-sig")
        ol = tmp / "List_omd.csv"
        ol.write_text("TripRef;OperatingDay;Route;PlannedTripNo;Direction\n"
                      "1001;2025-08-04;3A;5011;1\n1002;2025-08-04;3A;5012;2\n", encoding="utf-8")
        ref = TT11.laes_rute(hl)
        assert TT12.laes_rute(hl).equals(ref)                                   # uden mapping som v1.1
        k = {"Turnummer": "TripRef", "Turnummer (planlagt)": "PlannedTripNo", "Rute nr.": "Route"}
        ny = TT12.laes_rute(ol, k)
        assert ny.equals(ref) and list(ny["Turnummer"]) == ["5011", "5012"] and list(ny["Rute"]) == ["3A", "3A"]
        assert TT12.laes_rute(ol) is None                                     # kendt negativ: uden mapping
        try:
            TT12.laes_rute(ol, {**k, "Rute nr.": "Linje"})
            assert False, "skulle stoppe"
        except SystemExit as e:
            assert '"Linje" (kolonner > list > Rute nr.) findes ikke' in str(e) and "Route" in str(e)
        assert TT12.laes_kolonner({"list": dict(k), "details": {"Turreference": "TripRef"}}) == k
        for raw in ({"list": {"Turnumer": "X"}}, {"lister": {}}, {"list": {"Rute nr.": 5}}):
            try:
                TT12.laes_kolonner(raw)
                assert False, raw
            except SystemExit:
                pass


# ------------------------------------------------------------------ tjek_config
def _tjek_cfg(tmp, cfg_sti, kolonner=None, dato=None):
    """Kvaglundvej-lignende config til tjek_config med de syntetiske datafiler."""
    c = yaml.safe_load(Path(cfg_sti).read_text(encoding="utf-8"))
    c.update({"analysetype": "kryds", "distances": {"d1": {"name": "Lang", "from": "p1", "to": "p3"}}})
    c.pop("kolonner", None)
    if kolonner is not None:
        c["kolonner"] = kolonner
    if dato is not None:
        c["date_columns"] = dato
    sti = Path(tmp) / "tjek.yaml"
    sti.write_text(yaml.safe_dump(c, allow_unicode=True, sort_keys=False), encoding="utf-8")
    return TJ.tjek(sti)


def test_tjek_config_kolonner():
    with tempfile.TemporaryDirectory() as tmp:
        h, o, _u = _datasaet(tmp)
        assert _tjek_cfg(tmp, h).fejl == []                                     # HAFAS uden mapping
        assert _tjek_cfg(tmp, o, copy.deepcopy(MAPPING)).fejl == []             # kendt positiv
        t = _tjek_cfg(tmp, o)                                                   # kendt negativ: uden mapping
        tekst = "\n".join(t.fejl)
        assert len(t.fejl) == 2, t.tekst()
        assert "Details.csv mangler 5 kolonner" in tekst and "List.csv mangler 2 kolonner" in tekst
        assert '"Retningsflag" findes ikke.' in tekst and "Filen har kolonnerne: TripRef, OperatingDay" in tekst
        assert 'kolonner: > details:  Turreference: "<navnet i filen>"' in tekst
        k = copy.deepcopy(MAPPING)
        k["details"]["Stop-navn"] = "Stopnavn"                                   # findes ikke
        tekst = "\n".join(_tjek_cfg(tmp, o, k).fejl)
        assert '"Stopnavn" (værktøjets "Stop-navn", sat under kolonner > details) findes ikke. Nærmeste i filen: "StopName"' in tekst
        tekst = "\n".join(_tjek_cfg(tmp, o, {"details": {"Turref": "TripRef"}}).fejl)   # ukendt nøgle
        assert 'Nøglen "Turref" kendes ikke' in tekst and 'Mente du "Turreference"?' in tekst
        tekst = "\n".join(_tjek_cfg(tmp, o, {"details": {"Turreference": "TripRef", "Stop-navn": "TripRef"}}).fejl)
        assert '"TripRef" står både ved Turreference og Stop-navn' in tekst
        tekst = "\n".join(_tjek_cfg(tmp, h, dato=["Dato"]).fejl)                 # ingen datokolonne
        assert "Mindst én dato-kolonne skal findes" in tekst
        tekst = "\n".join(_tjek_cfg(tmp, o, {"list": {"Rute nr.": "Route"}}).fejl)  # mappet valgfri, findes ikke
        assert '"Route" (værktøjets "Rute nr.")' in tekst


def test_tjek_config_fil_ikke_utf8():
    with tempfile.TemporaryDirectory() as tmp:
        h, _o, _u = _datasaet(tmp)
        d = Path(tmp) / "h" / "Details.csv"
        d.write_bytes(d.read_text(encoding="utf-8-sig").encode("cp1252"))
        assert "er ikke gemt som UTF-8" in "\n".join(_tjek_cfg(tmp, h).fejl)


# ------------------------------------------------------------------ forbered.py
def test_forbered_stoppesteder_med_mapping():
    with tempfile.TemporaryDirectory() as tmp:
        h, o, u = _datasaet(tmp)
        ref = FB.laes_stop(h, FB.laes_config(h), brug_cache=False)
        assert sum(len(v["stop"]) for v in ref.values()) > 0
        assert FB.laes_stop(o, FB.laes_config(o), brug_cache=False) == ref     # kendt positiv
        try:                                                                     # kendt negativ
            FB.laes_stop(u, FB.laes_config(u), brug_cache=False)
            assert False, "skulle stoppe"
        except SystemExit as e:
            assert "mangler kolonner" in str(e) and "kolonner:" in str(e)


def test_forbered_beregnet_config_beholder_kolonner():
    with tempfile.TemporaryDirectory() as tmp:
        _h, o, _u = _datasaet(tmp)
        ud = Path(tmp) / "beregnet.yaml"
        FB.beregnet_config(o, ud)
        assert yaml.safe_load(ud.read_text(encoding="utf-8"))["kolonner"] == MAPPING


if __name__ == "__main__":
    for navn, f in list(globals().items()):
        if navn.startswith("test_"):
            f()
            print("OK", navn)
