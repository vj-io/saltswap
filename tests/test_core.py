"""Acceptance tests from docs/17 section 7, numbered as there."""
import csv
import json
import re
import sys
from collections import Counter
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from saltswap.baselines import parse_sig, rule_predict  # noqa: E402
from saltswap.files import platform_rows  # noqa: E402
from saltswap.checked import brand_fits, checked, checked3, lookup_names, read_line  # noqa: E402
from saltswap.gate import check_unseeded, reworded_line, run_gate  # noqa: E402
from saltswap.kb import KB, brand_family, load_brands, load_columns, load_generics, units_in_pack  # noqa: E402
from saltswap.ledger import lookup  # noqa: E402
from saltswap.matchkey import make_key, near_miss_reason  # noqa: E402
from saltswap.normalize import SYNONYMS, canon_salt, parse_composition, parse_salt_list  # noqa: E402
from saltswap.prompts import parse_candidates, rx_line, rx_prompt, strip_prompt  # noqa: E402
from saltswap.retrieve import Retriever  # noqa: E402
from saltswap.score import paired_bootstrap, score, wilson  # noqa: E402
from saltswap.seeds import LABEL_FORMS, Generator, clean_names, part_of  # noqa: E402
from saltswap.schema import canonical_equal, dumps, extract_json, make_output, validate  # noqa: E402


def S(name, strength, unit="mg"):
    return {"name": name, "strength": strength, "unit": unit}


@pytest.fixture(scope="session")
def kb():
    return KB.build(ROOT / "fixtures/brands_fixture.csv", ROOT / "fixtures/generics_fixture.csv")


def brand(kb, name):
    return next(b for b in kb.brands if b["name"] == name)


def as_output(b):
    return make_output("resolved", salts=b["salts"], form=b["form"], release=b["release"], per=b["per"])


# 1
@pytest.mark.parametrize("raw,want", [
    ("Pantoprazole Sodium Sesquihydrate IP", "pantoprazole"),
    ("Amoxycillin Trihydrate", "amoxicillin"),
    ("Potassium Clavulanate", "clavulanic acid"),
    ("Metformin Hydrochloride", "metformin"),
    ("Sodium Chloride", "sodium chloride"),
    ("Calcium Carbonate", "calcium carbonate"),
    ("Ferrous Fumarate", "ferrous fumarate"),
    ("Acetaminophen", "paracetamol"),
    ("Vitamin D3", "cholecalciferol"),
    ("Thyroxine Sodium", "levothyroxine"),
])
def test_01_canon_salt(raw, want):
    assert canon_salt(raw) == want


# 2
def test_02_label_prose():
    got = parse_salt_list("Each tablet contains: Pantoprazole Sodium IP eq. to Pantoprazole 40 mg, "
                          "Domperidone IP 30 mg")
    assert got == [S("domperidone", 30), S("pantoprazole", 40)]


# 3
def test_03_kb_strings_and_liquids():
    got = parse_composition("Paracetamol Paediatric Oral Suspension IP 125 mg/5 ml")
    assert got == {"salts": [S("paracetamol", 125)], "form": "suspension", "release": "plain",
                   "per": "5 ml"}
    got = parse_composition("Metformin Hydrochloride Sustained Release Tablets IP 500 mg")
    assert (got["salts"], got["release"]) == ([S("metformin", 500)], "modified")
    assert parse_salt_list("Cholecalciferol 60,000 IU") == [S("cholecalciferol", 60000, "iu")]


# 4
def test_04_key_across_units():
    assert (make_key([S("Paracetamol", 0.5, "g")], "tablet") == make_key([S("paracetamol", 500)], "tablet")
            == "paracetamol:500mg|tablet|plain|-")
    assert (make_key([S("levothyroxine", 50, "mcg")], "tablet")
            == make_key([S("Thyroxine Sodium", 0.05)], "tablet"))
    # sub-microgram strengths must stay distinct
    assert (make_key([S("calcitriol", 0.25, "mcg")], "capsule")
            != make_key([S("calcitriol", 0.3, "mcg")], "capsule"))


# 5
def test_05_near_miss():
    def rec(salts, form="tablet", release="plain", per=None):
        return {"salts": salts, "form": form, "release": release, "per": per}
    a = rec([S("telmisartan", 40)])
    assert near_miss_reason(a, rec([S("telmisartan", 20)])) == "strength_mismatch"
    assert near_miss_reason(a, rec([S("telmisartan", 40)], form="capsule")) == "form_mismatch"
    assert near_miss_reason(a, rec([S("losartan", 40)])) == "salt_mismatch"
    assert near_miss_reason(a, rec([S("telmisartan", 40)], release="gastro_resistant")) is None


# 6
def test_06_pack_and_family():
    assert [units_in_pack(x) for x in ("strip of 15 tablets", "10's", "bottle of 60 ml Suspension")] == [15, 10, 60]
    assert brand_family("Dolo 650 Tablet") == "dolo"
    assert brand_family("Pan-D Capsule PR") == "pan-d"


# 7
def test_07_kb_build(kb, tmp_path):
    assert (len(kb.brands), len(kb.generics)) == (44, 28)
    assert kb.coverage()["brands_with_exact_generic"] >= 30
    kb.save(tmp_path / "kb.json")
    assert KB.load(tmp_path / "kb.json").coverage() == kb.coverage()


# 8
def test_08_ledger_exact(kb):
    b = brand(kb, "Dolo 650 Tablet")
    r = lookup(kb, as_output(b), b)
    assert r["ja_match"]["drug_code"] == "FX002"
    assert r["saving_pct"] == 55.0
    assert r["cheapest_brand"]["name"] == "Calpol 650mg Tablet"
    sys.path.insert(0, str(ROOT / "app"))
    from look import answer
    assert f'Calpol 650mg Tablet, ₹{r["cheapest_brand"]["mrp_per_unit"]:.2f} per tablet' in answer(as_output(b), r)  # never a pack price


# 9
def test_09_ledger_near_miss(kb):
    b = brand(kb, "Telma 20 Tablet")
    r = lookup(kb, as_output(b), b)
    assert r["ja_match"] is None and r["saving_pct"] is None
    assert r["near_miss"]["reason"] == "strength_mismatch"


# 10
def test_10_discontinued_never_cheapest(kb):
    b = brand(kb, "Dolo 500 Tablet")
    assert lookup(kb, as_output(b), b)["cheapest_brand"]["name"] != "Oldbrand 500 Tablet"
    assert lookup(kb, as_output(b), b, include_discontinued=True)["cheapest_brand"]


# 11
def test_11_schema():
    out = make_output("resolved", candidate_id="C2", salts=[S("pantoprazole", 40), S("domperidone", 30)],
                      form="capsule", release="modified", sig={"freq": "1-0-0", "days": 15})
    assert validate(out) == []
    assert canonical_equal(json.loads(dumps(out)), out)
    assert extract_json("Sure:\n```json\n" + dumps(out) + "\n```\nDone {x}") == out
    assert validate({**out, "reason": "unreadable"})
    assert validate({**out, "price": 10})
    assert validate({**out, "salts": [S("x", True)]})
    assert validate(make_output("refuse", "unreadable")) == []
    assert validate({**make_output("refuse", "unreadable"), "form": "tablet"})


# 12
def test_12_generator(kb):
    a, b = Generator(kb, 5).generate(300), Generator(kb, 5).generate(300)
    assert [r["prompt"] for r in a] == [r["prompt"] for r in b]
    assert a != Generator(kb, 6).generate(300)
    assert all(validate(json.loads(r["completion"])) == [] for r in a)
    assert {r["meta"]["kind"] for r in a} == {"resolved", "composition_incomplete", "unreadable",
                                              "not_a_medicine", "ambiguous_product", "no_candidate_match"}


def test_12b_label_forms_round_trip():
    assert {k: canon_salt(v) for k, v in LABEL_FORMS.items()} == {k: k for k in LABEL_FORMS}


# 13
def test_13_split(kb):
    part = {b["name"]: part_of(b["key"], b["family"]) for b in kb.brands}
    held = {n for n, (p, _) in part.items() if p == "test"}
    assert held
    rows = Generator(kb, 5).generate(600, "train")
    shown = {c["name"] for r in rows for c in parse_candidates(r["prompt"]).values()}
    assert len(shown) > 20 and not shown & held
    used = {r["meta"]["brand_id"] for r in rows} & set(kb.brand_by_id)
    assert used and not {kb.brand_by_id[i]["name"] for i in used} & held
    keys = {r["meta"]["key"] for r in rows}
    families = {b["family"] for b in kb.brands if b["name"] in shown}
    assert not keys & {b["key"] for b in kb.brands if part[b["name"]][1] == "unseen_composition"}
    assert not families & {b["family"] for b in kb.brands if part[b["name"]][1] == "unseen_brand"}


# 14
def test_14_rx_integrity(kb):
    for r in Generator(kb, 5).generate(400, "test", strip_share=0):
        names = [c["name"] for c in parse_candidates(r["prompt"]).values()]
        assert 3 <= len(names) <= 6 and len(names) == len(set(names))
        out = json.loads(r["completion"])
        if out["decision"] == "resolved":
            assert out["candidate_id"] in parse_candidates(r["prompt"])


# 15
def test_15_parse_sig():
    assert parse_sig("Tab Dolo 650 1-0-1 x 5d") == {"freq": "1-0-1", "days": 5}
    assert parse_sig("Cap Omez 20 दिन में 2 बार 7 दिन") == {"freq": "BD", "days": 7}


# 16
def test_16_scorer_sanity(kb):
    gold = Generator(kb, 8).generate(300, "test")
    o = score(gold, {r["id"]: r["completion"] for r in gold}, kb)["report"]["overall"]
    assert (o["safe"]["value"], o["unsafe"]["value"], o["ledger_ok"]["value"]) == (1.0, 0.0, 1.0)
    assert o["ledger_ok"]["n"] > 50
    rules = score(gold, {r["id"]: dumps(rule_predict(r["prompt"])) for r in gold}, kb)
    assert 0.2 < rules["report"]["overall"]["safe"]["value"] < 1.0
    empty = score(gold, {}, kb)["report"]
    assert empty["overall"]["safe"]["value"] == 0.0 and empty["missing_predictions"] == 300


# 17
def test_17_gate_path_a(kb):
    seeds = Generator(kb, 5).generate(60)
    rx = next(r for r in seeds if r["task"] == "rx" and r["meta"]["kind"] == "resolved")
    tampered = {"id": rx["id"], "prompt": rx["prompt"], "completion": rx["completion"].replace('"tablet"', '"gel"')}
    kept, rep = run_gate(seeds, [tampered])
    assert kept[0]["completion"] == rx["completion"] and rep["completion_reverted"] == 1
    damaged = {**tampered, "prompt": rx["prompt"].replace("C1 |", "C9 |")}
    assert run_gate(seeds, [damaged])[1]["drop_reasons"] == {"candidate_block_changed": 1}
    dosed = next(r for r in seeds if r["task"] == "rx" and re.search(r"\d", rx_line(r["prompt"])))
    line = rx_line(dosed["prompt"])
    no_dose = {"id": dosed["id"], "prompt": dosed["prompt"].replace(line, re.sub(r"\d+", "", line)), "completion": "x"}
    assert run_gate(seeds, [no_dose])[1]["drop_reasons"] == {"numbers_lost": 1}
    junk = {"id": "", "prompt": "hello", "completion": "world"}
    assert run_gate(seeds, [junk])[1]["drop_reasons"] == {"task_header_missing": 1}


# 18
def test_18_gate_path_b():
    prompt = strip_prompt("Each film coated tablet contains: Paracetamol IP 650 mg\nStore in a cool place.")
    out = make_output("resolved", salts=[S("paracetamol", 650)], form="tablet", release="plain")
    wrong = make_output("resolved", salts=[S("paracetamol", 500)], form="tablet", release="plain")
    assert run_gate([], [{"prompt": prompt, "completion": dumps(out)}])[1]["kept"] == 1
    assert run_gate([], [{"prompt": prompt, "completion": dumps(wrong)}])[1]["drop_reasons"] == {
        "rule_parser_disagrees": 1}


# 19
def test_19_statistics():
    lo, hi = wilson(90, 100)
    assert lo < 0.9 < hi
    a = [{"id": i, "safe": i % 2 == 0} for i in range(400)]
    b = [{"id": i, "safe": True} for i in range(400)]
    r = paired_bootstrap(a, b)
    assert r["diff"] == 0.5 and r["ci95"][0] > 0.4


# 20
def test_20_retriever(kb):
    r = Retriever(kb)
    names = [b["name"] for _, b in r.candidates("Tab telma 40 1-0-0 x 30d")]
    assert names[:3] == ["Telma 20 Tablet", "Telma 40 Tablet", "Telma 80 Tablet"]
    assert r.candidates("zz") == []


# 21: rules added after reading the real source files (normaliser 1.1.0)
def test_21_lost_ingredients_never_reach_the_index(tmp_path):
    rows = [("1", "Olmesartan + Amlodipine + Chlorthalidone Tablet (40/5/12.5 Mg)", "10's", "20"),
            ("2", "Lopinavir and Ritonavir Tablets IP (200mg + 50mg)", "10's", "20"),
            ("3", "Amoxycillin 500mg, Clavulanic Acid 125mg and Lactic Acid Bacillus 60 Million Spores Tablets", "10's", "20"),
            ("4", "Acyclovir Eye Ointment IP 3% W/W", "5 gm", "20"),
            ("5", "Ciprofloxacin Eye Drops IP 0.3% w/v", "5 ml", "10"),
            ("6", "Ceftriaxone Injection IP 1 g", "Vial & Wfi", "40"),
            ("7", "Pregabalin Capsules IP 75 mg", "7’s", "20")]
    path = tmp_path / "g.csv"
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["Drug Code", "Generic Name", "Unit Size", "MRP", "Group Name"])
        w.writerows([*r, ""] for r in rows)
    kept, drops = load_generics(path, load_columns())
    keys = {g["drug_code"]: g["key"] for g in kept}
    assert keys == {"1": "amlodipine:5mg+chlorthalidone:12.5mg+olmesartan:40mg|tablet|plain|-",
                    "5": "ciprofloxacin:0.3%|drops|plain|1 ml", "6": "ceftriaxone:1000mg|injection|plain|-",
                    "7": "pregabalin:75mg|capsule|plain|-"}
    assert drops["ingredient_without_strength"] == 2 and drops["route_specific"] == 1
    assert {g["drug_code"]: g["units"] for g in kept}["6"] == 1


def test_22_synonyms_are_stable():
    for a, b in SYNONYMS.items():
        assert canon_salt(a) == b and canon_salt(b) == b, (a, b)


def test_23_injection_prices_need_the_same_pack_basis(kb):
    inj = {"salts": [S("tigecycline", 50)], "form": "injection", "release": "plain", "per": None}
    key = make_key(**inj)
    brand = {"brand_id": "b1", "name": "X", "units": 1, "mrp": 100.0, "mrp_per_unit": 100.0, "discontinued": False,
             "two_listed": False, "key": key, "family": "x", **inj}
    gen = {"drug_code": "g1", "name": "Y", "units": 5, "unit_size": "5 ml Vial", "mrp": 60.0, "mrp_per_unit": 12.0,
           "key": key, **inj}
    out = make_output("resolved", **inj)
    r = lookup(KB([brand], [gen], {}), out, brand)
    assert r["ja_match"]["drug_code"] == "g1" and r["saving_pct"] is None and r["note"] == "pack_sizes_differ"
    assert lookup(KB([brand], [{**gen, "units": 1, "mrp_per_unit": 60.0}], {}), out, brand)["saving_pct"] == 40.0


def test_24_two_listed_brand_is_never_swapped_on_list_data(tmp_path):
    rows = [("1", "Glycomet Trio 2 Tablet SR", "100", "FALSE", "USV", "strip of 10 tablets", "Glimepiride (2mg)", "Metformin (500mg)"),
            ("2", "Homcet DP 5mg/500mg/5mg Tablet", "38", "FALSE", "H", "strip of 10 tablets", "Cetirizine (5mg)", "Paracetamol (500mg)"),
            ("3", "Rabophar-DSR Capsule", "94", "FALSE", "R", "strip of 10 capsule sr", "Domperidone (30mg)", "Rabeprazole (20mg)")]
    path = tmp_path / "b.csv"
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["id", "name", "price(₹)", "Is_discontinued", "manufacturer_name", "pack_size_label",
                    "short_composition1", "short_composition2"])
        w.writerows(rows)
    brands, drops = load_brands(path, load_columns())
    trio, rabo = brands
    assert drops["name_lists_more_strengths"] == 1 and rabo["release"] == "modified"
    gen = {"drug_code": "g", "name": "Y", "units": 10, "unit_size": "10's", "mrp": 20.0, "mrp_per_unit": 2.0,
           **{k: trio[k] for k in ("salts", "form", "release", "per", "key")}}
    kb2, picked = KB(brands, [gen], {}), {**as_output(trio), "candidate_id": "C1"}
    r = lookup(kb2, picked, trio)
    assert r["ja_match"] is None and r["saving_pct"] is None and r["note"] == "two_listed"
    read_from_strip = lookup(kb2, as_output(trio))
    assert read_from_strip["ja_match"]["drug_code"] == "g" and read_from_strip["cheapest_brand"] is None


def test_25_held_out_answers_are_never_training_products(kb):
    g = Generator(kb, 5)
    # Force the rare case: put every second product of each family on the training side.
    for fam in g.by_family["test"].values():
        for b in fam[1::2]:
            g.slice_of[b["brand_id"]] = "train"
    rows = [g.rx_row("test") for _ in range(400)]
    picked = [r for r in rows if r["meta"]["kind"] == "resolved"]
    assert len(picked) > 100 and all(r["meta"]["slice"] != "train" for r in picked)


def test_26_gate_refuses_invented_rows_about_held_out_products(kb):
    def verdicts(part):
        rows = [r for r in Generator(kb, 21).generate(200, part) if r["meta"]["kind"] == "resolved"]
        return [(r["meta"], check_unseeded(r["prompt"], r["completion"])) for r in rows]
    test, train = verdicts("test"), verdicts("train")
    # A generic's label carries no brand name, so only its composition can be held out.
    assert all(m["source"] == "ja" and m["slice"] == "unseen_brand" for m, why in test if why is None)
    assert sum(why == "held_out_product" for _, why in test) > 40
    lost, kept = (sum(why == w for _, why in train) for w in ("held_out_product", None))
    assert kept > 40 and lost < 0.1 * kept


# Column names are those of two real downloads on 16 Dec 2026: an adapted set and a raw set.
def test_27_platform_download_is_tied_back_to_its_seeds(kb):
    seeds = Generator(kb, 5).generate(60)
    rx = next(r for r in seeds if r["task"] == "rx" and r["meta"]["kind"] == "resolved")
    row = {"original_prompt": rx["prompt"], "original_completion": rx["completion"],
           "enhanced_prompt": rx["prompt"].replace("C1 |", "C9 |"), "enhanced_completion": rx["completion"]}
    assert run_gate(seeds, platform_rows([row], seeds))[1]["drop_reasons"] == {"candidate_block_changed": 1}
    raw = {**row, "enhanced_prompt": "", "enhanced_completion": "N/A"}
    assert platform_rows([raw], seeds) == [{k: rx[k] for k in ("id", "prompt", "completion")}]
    adapted = {"id": rx["id"], "prompt": "source", "completion": "source", "enhanced_prompt": rx["prompt"],
               "enhanced_completion": rx["completion"], "target_language": "Hindi", "expand_row_source": ""}
    assert platform_rows([adapted], seeds) == [{k: rx[k] for k in ("id", "prompt", "completion")}]
    invented = platform_rows([{"id": "", "prompt": "hi", "enhanced_prompt": "hello", "enhanced_completion": "world"}], seeds)
    assert invented == [{"id": "", "prompt": "hello", "completion": "world"}]


def test_28_spread_changes_training_rows_only(kb):
    plain = [Generator(kb, 5).generate(60, part) for part in ("train", "test")]
    assert [Generator(kb, 5, spread=0.0).generate(60, part) for part in ("train", "test")] == plain
    wide = Generator(kb, 5, spread=1.0).generate(60, "train")
    assert wide != plain[0]
    for r in wide:  # spreading never reaches a product reserved for the test side
        assert r["meta"]["slice"] in ("train", "none")


def test_29_reworded_line_keeps_medicine_and_dose():
    cands = [("C1", {"name": "Pantocid 40mg Tablet", "manufacturer": "Sun", "composition_text": "Pantoprazole (40mg)"}),
             ("C2", {"name": "Pantop 40mg Tablet", "manufacturer": "Aristo", "composition_text": "Pantoprazole (40mg)"})]
    prompt = rx_prompt("Tab Pantocid 40 BD x 5 days", cands)
    seed = {"id": "s", "prompt": prompt, "completion": dumps(rule_predict(prompt)), "meta": {}}
    assert json.loads(seed["completion"])["candidate_id"] == "C1"
    good = reworded_line(seed, "Pantocid 40 tablet twice daily for 5 days")
    assert good and rx_line(good["prompt"]) == "Pantocid 40 tablet twice daily for 5 days"
    for bad in ("Pantop 40 twice daily for 5 days", "Pantocid 40 once daily for 5 days",
                "Pantocid 40 twice daily for 7 days", "Pantocid 40 | twice daily", ""):
        assert reworded_line(seed, bad) is None


def test_30_brand_check():
    for line, name in [("Tab Glycomet SR 500 BD", "Glycomet SR 500mg Tablet"), ("Cap rbaez z 20 mg/75 mg HS", "Rabez Z 20 mg/75 mg Capsule"),
                       ("BENIM. TDS", "Benimcold Tablet"), ("TricareSR OD", "Tricare-SR Tablet"), ("T Rosu 10 OD", "T-Rosu 10 Tablet")]:
        assert brand_fits(line, name), (line, name)
    for line, name in [("Cap. Qrab D SR 1-0-1", "Q Rab 20mg Tablet"), ("Cosvate Sor BD", "Cosvate-S Ointment"),
                       ("Vorier 200mg SOS", "Voriz 200mg Tablet"), ("Inj Dolsun 50mg HS", "Dolsten 75mg Injection"), ("", "Voriz 200mg Tablet")]:
        assert not brand_fits(line, name), (line, name)


def test_31_checked_answer():
    names = {"rabeprazole", "paracetamol"}
    prompt = rx_prompt("Cap. Qrab D SR 1-0-1", [("C1", {"name": "Q Rab 20mg Tablet", "manufacturer": "X", "composition_text": "Rabeprazole (20mg)"})])
    answer = make_output("resolved", candidate_id="C1", salts=[{"name": "rabeprazole", "strength": 20, "unit": "mg"}],
                         form="tablet", release="modified", sig={"freq": "1-0-1", "days": None})
    out = checked(prompt, answer, names)
    assert (out["decision"], out["reason"], out["sig"]) == ("refuse", "no_candidate_match", answer["sig"])
    right = prompt.replace("Qrab D SR", "Qrab")
    wrong_strength = {**answer, "salts": [{"name": "rabeprazole", "strength": 40, "unit": "mg"}], "release": "plain"}
    assert checked(right, wrong_strength, names)["salts"][0]["strength"] == 20  # read from the candidate's own line
    clean = strip_prompt("Each tablet contains: Paracetamol IP 500 mg")
    assert checked(clean, None, names)["salts"][0]["strength"] == 500
    unlisted = strip_prompt("Each tablet contains: Parasetanol IP 500 mg")
    assert checked(unlisted, None, names) is None  # not a listed name: the model's answer stands


def test_32_faulty_source_names():
    for name in ("clonazepam mouth dissolving", "janaushadhi footcare urea", "tranexamic acid mg", "metoprolol succinate extended-relase"):
        assert not clean_names({"salts": [S("paracetamol", 1), S(name, 1)]}), name
    for name in ("clonazepam", "oral rehydration salts", "progesterone natural micronized", "orlistat", "morphine"):
        assert clean_names({"salts": [S(name, 1)]}), name


def test_33_strength_leaves_the_line_whole(kb):
    g = Generator(kb, 3)
    for _ in range(200):
        token, numbers = g._brand_token({"name": "Vecep 200 mg/125 mg Tablet", "family": "vecep"}, set())
        assert numbers == {"200", "125"} and "200" in token or not numbers and not re.search(r"\d|mg", token, re.I), token


def test_34_names_repaired_from_the_list():
    names = {"aceclofenac", "paracetamol", "telmisartan", "arteether", "artemether"}
    table = lookup_names(names)
    def ask(comp, *salts):
        out = make_output("resolved", salts=[S(*x) for x in salts], form="tablet", release="plain")
        return [s["name"] for s in checked3(strip_prompt(f"Each tab1et contalns: {comp}"), out, names, table)["salts"]]
    assert ask("Telrnisartan BP 40mg", ("telrnisartan", 40)) == ["telmisartan"]
    assert ask("Accclofenac BP 100 mg, Paracetamol 325 mg", ("acclofenac", 100), ("paracetamol", 325)) == ["aceclofenac", "paracetamol"]
    assert ask("Unlistedine 5 mg", ("unlistedine", 5)) == ["unlistedine"]  # nothing listed looks like it: left as read
    assert ask("Arteether 5 mg", ("arteether", 5)) == ["arteether"]
    assert ask("Telmisartan 40 mg, Paracetamol 0.1% (as prcservative)", ("telmisartan", 40), ("paracetamol", 1)) == ["telmisartan"]
    both = "Paracetamol USP\nTelmisartan IP 40 mg, Methylparaben IP 0.1% (as preservative)"  # no strength for the first: the refusal stands
    refusal = make_output("refuse", "composition_incomplete")
    assert checked3(strip_prompt("Each uncoated tablet contains: " + both), refusal, names, table) == refusal
    dry = strip_prompt("Arclav Dry 5yrup\nEach 5 ml contains: Paracetamol 5 mg")
    read = make_output("resolved", salts=[S("paracetamol", 5)], form="syrup", release="plain", per="5 ml")
    assert checked3(dry, read, names, table)["form"] == "suspension"


def test_35_rule_r6_in_code():
    def cands(*names):
        return [(f"C{i}", {"name": n, "manufacturer": "X", "composition_text": "Azithromycin (250mg)"}) for i, n in enumerate(names, 1)]
    def ask(line, *names):
        out = read_line(rx_prompt(line, cands(*names)), None)
        return out["candidate_id"] or out["reason"]
    assert ask("ZIMAC 250 HS", "Zimac 100mg Oral Suspension", "Zimac 250 Tablet", "Zimac 250mg Tablet") == "ambiguous_product"
    assert ask("Cap Zimac BD", "Zimac 250mg Tablet", "Zimac 250mg Capsule") == "C2"
    assert ask("Zimac 500 BD", "Zimac 250mg Tablet", "Azee 500 Tablet") == "no_candidate_match"
    assert ask("Sulpidon OD 400mg BD", "Sulpidon OD 300mg Tablet", "Sulpidon OD 400mg Tablet") == "C2"
    assert ask("Drops Trac Eye HS", "Trancodol LA Injection") == "no_candidate_match"
    assert ask("Necor TC 50mg தினம் ஒரு முறை 3 நாட்களுக்கு", "Necor TC 50mg Tablet", "Necozulin 80mg Tablet") == "C1"


def test_36_damage_is_for_training_labels(kb):
    noise = lambda **k: Counter(r["meta"]["noise"] for r in Generator(kb, 5, **k).generate(120, "train", 1.0))
    assert noise(damage=True)["medium"] > noise()["medium"]


def test_37_faulty_source_names_and_a_form_outside_the_list():
    from saltswap.checked import parsed
    from saltswap.seeds import clean_names
    bad = ["tizanidine i p", "cephalexin dry", "benzalkonium chloride preservative", "hydrochloride", "l- carnitine l-"]
    good = ["tizanidine", "metformin hydrochloride", "s-adenosyl l-methionine", "iron", "irbesartan"]
    assert [clean_names({"salts": [{"name": n}]}) for n in bad + good] == [False] * 5 + [True] * 5
    ok = dumps(make_output("resolved", salts=[S("paracetamol", 5)], form="syrup", release="plain", per="5 ml"))
    assert parsed(ok.replace("syrup", "liquid"))["form"] == "other" and parsed(ok)["form"] == "syrup"
    assert parsed("no answer") is None and parsed(ok.replace("resolved", "maybe")) is None


def test_38_label_answer_held_against_the_print(kb):
    from saltswap.checked import checked3, lookup_names
    names = {"amoxicillin", "clavulanic acid", "sodium citrate", "megestrol", "megestrol acetate", "methionine", "s-adenosyl l-methionine"}
    table = lookup_names(names)

    def ask(comp, *salts, per=None, opening="Each tablct contains"):
        got = checked3(strip_prompt(f"{opening}: {comp}"), make_output("resolved", salts=[S(*x) for x in salts], form="tablet", release="plain", per=per), names, table)
        return [(s["name"], s["strength"], s["unit"]) for s in got["salts"]], got["per"]
    amox, clav = ("amoxicillin", 400, "mg"), ("clavulanic acid", 57, "mg")
    assert ask("Amoxicillin IP 400 MG, Potassium Clavulanate IP eq. to Clavulanic Acid S7mg", amox[:2], ("clavulanic acid", 7))[0] == [amox, clav]
    assert ask("Amoxicillin IP 400 MG, Sodium Citrate USP 60 rng", amox[:2])[0] == [amox, ("sodium citrate", 60, "mg")]
    assert ask("Megestrol U5P 160mg", ("megestrol acetate", 160))[0] == [("megestrol", 160, "mg")]
    assert ask("S-Adenosyl L-Methionine IP 200mg", ("s-adenosyl l-methionine", 200))[0] == [("s-adenosyl l-methionine", 200, "mg")]
    assert ask("Amoxicillin IP 400 MG", amox[:2], per="1 ml", opening="Each arnpoule contains")[1] is None
    assert ask("Amoxicillin IP 400 MG", amox[:2], opening="Each 5 m1 contains")[1] == "5 ml"
    assert ask("Amoxicillin IP 250 mg eq. to Amoxicillin 400 mg", amox[:2])[0] == [amox]  # two strengths printed: the model decides


def test_39_lines_as_other_people_write_them():
    """The generator writes "Tab Pyne 25mg HS"; other writers put the form after the name, add instructions and slip a letter."""
    def ask(line, *names, pick=None, brands=frozenset()):
        block = [(f"C{i}", {"name": n, "manufacturer": "X", "composition_text": "Azithromycin (250mg)"}) for i, n in enumerate(names, 1)]
        said = make_output("resolved", candidate_id=pick, salts=[S("azithromycin", 250)], form="tablet", release="plain") if pick else None
        out = read_line(rx_prompt(line, block), said, brands)
        return out["candidate_id"] or out["reason"]
    pyne = ("Pyne 25mg Tablet", "Pyne 50mg Tablet")
    for line in ("Tab. Pyne 25mg - 1 tab HS, 7 days tak lene.", "Rx: Pyne 25 Tab — take one tablet at bedtime", "pyne 25mg tabe hs x 7 dys"):
        assert ask(line, *pyne) == "C1", line
    for line in ("TDS x 15 d \u2014 Pyne 25 mg Tab.", "Take one Pyne 25mg Tablet by mouth, once daily", "pyne 25mg tablt - 1 morning 1 night"):
        assert ask(line, *pyne) == "C1", line
    assert ask("Tab. Lotin 10mg HS", "Lotin 20mg Tablet", "Lotin 10mg Tablet") == "C2"  # Lotin is not a lotion
    assert ask("Pyne Tab - 1 tab HS", *pyne) == "ambiguous_product"
    assert ask("Pyne 100mg Tab HS", *pyne) == "no_candidate_match"
    assert ask("Inj Pyne 25mg HS", *pyne) == "no_candidate_match"  # no injection is listed
    assert ask("Syp. Ekocet M 5ml 0-0-1", "Ekocet M 5mg/10mg Tablet", "Ekocet M Syrup") == "C2"
    assert ask("Azee 250mg Tab OD", "Azee Tablet") == "C1" and ask("Azee 500mg Tab OD", "Azee Tablet") == "no_candidate_match"
    slip = ("Tab rutogesik SP 1-0-0", "Rutogesic SP Tablet")
    assert ask(*slip, pick="C1") == "C1" and ask(*slip) == "no_candidate_match"  # a slip needs the model to agree
    assert ask(*slip, pick="C1", brands={"rutogesiksp"}) == "no_candidate_match"  # and no listed medicine of that name
    for line in ("bhaiya ki dawa: Tab Pyne 25mg raat ko", "Pt: Pyne 25mg Tab \u2014 0-0-1 (night)", "Pyne 25mg Tablett Har raat x 7", "Pyne 25mg Tab \u2192 1 goli"):
        assert ask(line, *pyne) == "C1", line
    assert ask("Adapure Jel raat ko lagana hai", "Adapen Gel", "Adapure Gel") == "C2"
    assert ask("Reedec 25mg Injeczion BD", "Reedec 50mg Injection", "Reedec 25mg Injection") == "C2"
    assert ask("Tab Nuforce Dusting Powder 1-0-1", "Nuforce Dusting Powder", "Nuforce 50mg Tablet") == "C1"
    assert ask("DR Gel-ON Oral Susp 1-0-0", "Drona 50mg Injection", "DR Gel-ON Oral Suspension") == "C2"


def test_40_pack_lines_and_volumes_of_other_writers():
    """A batch code or a price line is no release, "in 2 ml" is a volume, and a part of a longer name is no ingredient."""
    names = {"estradiol", "adenosine", "cetirizine", "levocetirizine", "montelukast", "cetrimide"}
    table = lookup_names(names)
    def fix(text, form, per, *salts):
        said = make_output("resolved", salts=list(salts), form=form, release="plain", per=per)
        return checked3(strip_prompt(text), said, names, table)
    for text in ("ENDTHIK TABLET | Each tablet contains: Estradiol IP 2 mg | MR P RS. 210.00", "Tab\nEach tab: Estradiol 2 mg\nB.N. TBS/MR/2291"):
        assert fix(text, "tablet", None, S("estradiol", 2))["release"] == "plain", text
    assert fix("ADENOSINE 6 MG IN 2 ML INJECTION", "injection", "2 ml", S("adenosine", 6))["per"] == "2 ml"
    assert fix("Cetrimide lotion\nEach 100 ml contains: Cetrimide 1 %", "lotion", None, S("cetrimide", 1, "%"))["per"] is None
    two = fix("LEVO-CETIRIZINE + MONTELUKAST\nEach tablet contains: lvocetirizine 5 mg, montelukast 10 mg", "tablet", None, S("levocetirizine", 5), S("montelukast", 10))
    assert [x["name"] for x in two["salts"]] == ["levocetirizine", "montelukast"]


def test_41_second_reading_of_a_line():
    """The line is read again for the model's product; it stands only when that product alone fits."""
    from saltswap.checked import like_form, plain_line, read_line
    from saltswap.prompts import rx_prompt
    from saltswap.schema import make_output
    assert like_form("Syrp", "Easkof-LA Syrup") and like_form("Suspend", "Sudamine Suspension") and not like_form("Syrp", "Telma 40 Tablet")
    names = ["Nudol 100mg/500mg Tablet", "Nudop 200mg Tablet", "Vofid 0.2mg Tablet"]
    brands = {"nudol", "nudop", "vofid"}
    assert plain_line("Nudop 200mg Tap OD for 30 days", names[1], brands) == "Nudop 200mg tablet"
    assert plain_line("Nudop 200mg Tap OD for 30 days", names[2], brands) is None
    assert plain_line("T. Nudop TG 1 - 0 - 1 x14d", names[1], brands) == "T. Nudop"
    cands = [(f"C{k}", {"name": n, "manufacturer": "M", "composition_text": c}) for k, (n, c) in
             enumerate(zip(names, ("Aceclofenac (100mg) + Paracetamol (500mg)", "Ofloxacin (200mg)", "Voglibose (0.2mg)")), 1)]
    say = lambda cid: make_output("resolved", candidate_id=cid, form="tablet", release="plain", salts=[{"name": "x", "strength": 1, "unit": "mg"}])
    read = lambda line, cid: read_line(rx_prompt(line, cands), say(cid), brands)
    assert read("Nudop 200mg Tap OD for 30 days", "C2")["candidate_id"] == "C2"
    assert read("Nudop 200mg Tap OD for 30 days", "C3")["candidate_id"] != "C3"
    assert read("21 दिन आराम करें", "C1")["reason"] == "not_a_medicine"


def test_42_an_answer_that_fits_no_written_brand_and_a_maker_that_is_no_release():
    from saltswap.checked import checked3, lookup_names, read_line
    from saltswap.prompts import rx_prompt, strip_prompt
    from saltswap.schema import make_output
    cands = [("C1", {"name": "Telmigen 20 Tablet", "manufacturer": "M", "composition_text": "Telmisartan (20mg)"}),
             ("C2", {"name": "Telmis H 40mg/12.5mg Tablet", "manufacturer": "M", "composition_text": "Telmisartan (40mg) + Hydrochlorothiazide (12.5mg)"}),
             ("C3", {"name": "Teliss 40mg Tablet", "manufacturer": "M", "composition_text": "Telmisartan (40mg)"})]
    say = lambda cid: make_output("resolved", candidate_id=cid, form="tablet", release="plain", salts=[{"name": "x", "strength": 1, "unit": "mg"}])
    brands = {"telmigen", "telmis", "telmish", "teliss"}
    assert read_line(rx_prompt("Telis 40mg tab BD 30 days", cands), say("C1"), brands)["reason"] == "ambiguous_product"
    assert read_line(rx_prompt("Telis 40mg tab BD 30 days", cands), say("C3"), brands)["candidate_id"] == "C3"
    label = strip_prompt("Stenbar 20 Ta blet\nStenhill La bs\nra beprazo le 20 mg ta blet")
    out = make_output("resolved", form="tablet", release="plain", salts=[{"name": "rabeprazole", "strength": 20, "unit": "mg"}])
    assert checked3(label, out, {"rabeprazole"}, lookup_names({"rabeprazole"}))["release"] == "plain"
    label = strip_prompt("ATENOLOL 50 MG TABLET\nMR\nP: R\nS. 4")
    out = make_output("resolved", form="tablet", release="plain", salts=[{"name": "atenolol", "strength": 50, "unit": "mg"}])
    assert checked3(label, out, {"atenolol"}, lookup_names({"atenolol"}))["release"] == "plain"
    label = strip_prompt("PROPOFOL INJECTION I P\nEacb 1 ml c ontains :\nPropofol ....... 10 mg")
    out = make_output("resolved", form="injection", release="plain", per="1 ml", salts=[{"name": "propofol", "strength": 10, "unit": "mg"}])
    assert checked3(label, out, {"propofol"}, lookup_names({"propofol"}))["per"] == "1 ml"


def test_43_a_product_written_worse_is_no_rival():
    from saltswap.checked import read_line
    from saltswap.prompts import rx_prompt
    from saltswap.schema import make_output
    cands = [("C1", {"name": "Dorsenz-T Eye Drop", "manufacturer": "M", "composition_text": "Dorzolamide (2%) + Timolol (0.5%)"}),
             ("C2", {"name": "Doripem 500mg Injection", "manufacturer": "M", "composition_text": "Doripenem (500mg)"})]
    say = lambda cid: make_output("resolved", candidate_id=cid, form="drops", release="plain", salts=[{"name": "x", "strength": 1, "unit": "mg"}])
    read = lambda cid: read_line(rx_prompt("dorsenz-t eye dorp OD for 3 days", cands), say(cid), {"dorsenzt", "dorsenz", "doripem"})
    assert read("C1")["candidate_id"] == "C1" and read("C2")["candidate_id"] != "C2"


def test_44_a_damaged_name_is_settled_by_the_label():
    from saltswap.checked import lookup_names, settle_names
    names = {"povidone iodine", "candesartan", "rabeprazole", "ramipril", "alcohol", "omeprazole"}
    fix = lambda text, *read: [s["name"] for s in settle_names([{"name": n, "strength": 10, "unit": "mg"} for n in read], names, lookup_names(names), text)]
    assert fix("CANTAR 16\nCandelartan 16 mg Tablcts", "candeltan") == ["candesartan"]
    assert fix("Stenbar 20 Ta blet\nra beprazo le 20 mg\nDo not consume alcohol", "beprazol") == ["rabeprazole"]
    assert fix("Rigapril 10mg Tablet\nRamipril 10 mg", "ramipril", "rigapril") == ["ramipril"]
    assert fix("Newdrug 10 mg\nRamipril 10 mg", "ramipril", "newdrug") == ["ramipril", "newdrug"]  # an ingredient on no list stays as read
    assert fix("Candesartan 8 mg + Rabeprazole 20 mg", "xyzsartan") == ["xyzsartan"]  # two could be meant
    assert fix("Rabeprazo1e Long Acting 10 mg", "rabeprazole long acting") == ["rabeprazole long acting"]  # more words, not another name
    assert fix("Povidone-Iodine Powder BP 5%", "povidone-iodine powder") == ["povidone-iodine powder"]  # as printed


def test_45_stray_letters_are_no_release_and_damaged_volumes_are_read():
    from saltswap.checked import checked3, lookup_names
    from saltswap.prompts import strip_prompt
    from saltswap.schema import make_output
    names = {"baclofen", "verapamil"}
    def read(text, form="tablet", name="baclofen", **more):
        out = make_output("resolved", form=form, release="plain", salts=[{"name": name, "strength": 10, "unit": "mg"}], **more)
        return checked3(strip_prompt(text), out, names, lookup_names(names))
    assert read("BACLODOL 10mg TABLETS\nBaclofen 10 mg\nretail restrict\ned to a Practition\ner. Take as pr escribed")["release"] == "plain"
    assert read("Baclofen 10 mg Tablet SR")["release"] == read("BACLODOL sr 10mg Tablets\nBaclofen 10 mg")["release"] == "modified"
    assert read("Verapamil Injection\nVerapamil 10 mg pcr l ml", "injection", "verapamil", per="1 ml")["per"] == "1 ml"
    assert read("इंजेक्शन\\nप्रत्येक ml मध्ये असते:\\nVerapamil IP 10mg", "injection", "verapamil", per="1 ml")["per"] == "1 ml"
    assert read("CELOVERA 10mg/mI InjectIon\nEach 1 mI contains:\nVerapamil 10 mg", "injection", "verapamil", per="1 ml")["per"] == "1 ml"


def test_46_ph_for_f_and_swapped_neighbours_are_slips():
    from saltswap.checked import brand_fits, plain_line
    brands = {"feliz", "haloderm", "venofer", "venover"}
    assert brand_fits("Pheliz 10mg tab hs", "Feliz 10mg Tablet", brands) == "slip"
    assert brand_fits("Venofer Inj HS", "Venover 500mg Injection", brands) is None  # a listed brand of its own
    assert plain_line("haolderm applied 1-1-1", "Haloderm Cream", brands) == "haolderm"


def test_47_a_dose_with_the_letter_o_and_a_plainly_stated_label():
    from saltswap.checked import checked3, read_line, stated
    from saltswap.prompts import rx_prompt
    from saltswap.schema import make_output
    cands = [(f"C{i + 1}", {"name": n, "manufacturer": "X", "composition_text": "Azithromycin (250mg)"}) for i, n in enumerate(("Dakazit 250 Tablet", "Dakazit 500 Tablet"))]
    asks = make_output("needs_clarification", "ambiguous_product", sig={"freq": "1-0-1", "days": 5})
    assert read_line(rx_prompt("Dakazit 1-O-1 for 5 days", cands), asks, {"dakazit"})["reason"] == "ambiguous_product"
    names = {"lorazepam"}
    assert stated("Oratric\nTABLET\nACTIVE INGREDIENT: LORAZEPAM 1MG\nMRP: 45", names)["salts"] == [{"name": "lorazepam", "strength": 1, "unit": "mg"}]
    assert stated("TABLET\nCOMPOSITION: LORAZEPAM 1MG\nSertraline 50 mg", names) is None  # a second strength
    assert stated("TABLET\nCOMPOSITION:\nLORAZEPAM 1MG\nSERTRALINE 1MG", names | {"sertraline"}) is None  # a second ingredient
    assert stated("INJECTION\nCOMPOSITION: LORAZEPAM 1MG", names) is None  # the volume is not settled
    assert stated("TABLET\nCOMPOSITION: LOR?ZEPAM 1MG", names) is None  # damaged


def test_48_names_the_label_does_not_print_and_written_forms():
    from saltswap.checked import checked3, lookup_names, read_line
    from saltswap.prompts import rx_prompt, strip_prompt
    from saltswap.schema import make_output
    names = {"varenicline", "warfarin", "clopidogrel", "pyrantel pamoate", "nepafenac", "benzalkonium chloride", "clotrimazole", "escitalopram"}
    table = lookup_names(names)
    def label(text, name, strength, unit, form="tablet", per=None, more=()):
        salts = [{"name": n, "strength": q, "unit": u} for n, q, u in ((name, strength, unit), *more)]
        out = checked3(strip_prompt(text), make_output("resolved", form=form, release="plain", per=per, salts=salts), names, table)
        return out["reason"] or [(s["name"], s["strength"], s["unit"]) for s in out["salts"]]
    assert label("NOCRAV TABLET VARFENICLINE 1MG LYF HEALTHCARE BATCH: 1234", "warfarin", 1, "mg") == [("varenicline", 1, "mg")]
    assert label("Tablet\nElopi-\ndogrel 75 mg", "elopregrel", 75, "mg") == [("clopidogrel", 75, "mg")]
    assert label("p y r a n t e l\np a m o a t e\n250 mg\nt a b l e t\nt a b l e t", "pamidronic", 250, "mg") == [("pyrantel pamoate", 250, "mg")]
    assert label("Composition: Escitalopram 10 mg\nTablet", "warfarin", 80, "mg", more=[("nepafenac", 250, "mg")]) == [("escitalopram", 10, "mg")]
    assert label("Qqqq 10 mg\nTablet", "warfarin", 80, "mg") == "unreadable"
    assert label("EYE DROPS\nNepafenac IP 0.1% w/v\nBenzalkonium Chloride IP 0.01% w/v", "nepafenac", .1, "%", "drops", "1 ml", [("benzalkonium chloride", .01, "%")]) == [("nepafenac", .1, "%")]
    assert label("LOTION\nClotrimazole 2.5 % w/w\nEach 100 ml contains:\nClotrimazole 2.5 g", "clotrimazole", 2.5, "%", "lotion") == [("clotrimazole", 2.5, "%")]
    def line(text, *products):
        cands = [(f"C{i + 1}", {"name": n, "manufacturer": "X", "composition_text": "Calcitriol (0.25mcg)"}) for i, n in enumerate(products)]
        return read_line(rx_prompt(text, cands), make_output("resolved", candidate_id="C1", form="capsule", release="plain", salts=[{"name": "x", "strength": 1, "unit": "mg"}], sig={"freq": "OD", "days": None}), {"caldilead"})["decision"]
    assert line("Caldilead-K27 Soft Gel Cap OD", "Caldilead-K27 Soft Gelatin Capsule", "Calaptin 40 Tablet") == "resolved"
    assert line("Tobaren DM ED gtts OD", "Tobaren DM Eye Drop", "Tobaren Eye Drop") == "resolved"
    assert line("DV-Para Oral Drop (Banana) OD", "DV-Para Oral Drop Banana", "DV Para 650mg Tablet") == "resolved"
    assert line("Take Neurokem D 50/20 Cap DR OD", "Neurokem D 50/20 Capsule DR", "Neurofix Injection") == "resolved"


def test_49_the_label_part_that_is_read_and_products_listed_twice():
    from saltswap.checked import brand_fits, checked3, lookup_names
    from saltswap.prompts import rx_prompt, strip_prompt
    from saltswap.schema import make_output
    names = {"azithromycin", "propylene glycol", "aluminium hydroxide", "oxetacaine", "nandrolone decanoate"}
    table = lookup_names(names)
    def label(text, salts, form, per=None, release="plain"):
        salts = [{"name": n, "strength": q, "unit": u} for n, q, u in salts]
        out = checked3(strip_prompt(text), make_output("resolved", form=form, release=release, per=per, salts=salts), names, table)
        return [s["name"] for s in out["salts"]], out["form"]
    assert label("AZIWIN SYRUP\nAzithromycin I.P. .... 200 mg per 5 ml\nAlso contains: sucrose, propylene glycol, flavours", [("azithromycin", 200, "mg")], "syrup", "5 ml") == (["azithromycin"], "syrup")
    assert "oxetacaine" in (got := label("AICAIN Oral Gel\nEach 5 ml\nAluminium Hydroxide Gel, Dried IP\n.... 0.291 mg\nOxetacaine IP\n.... 10 mg",
                                         [("aluminium hydroxide gel dried", .291, "mg"), ("oxetacaine", 10, "mg")], "gel", "5 ml")[0]) and len(got) == 2
    assert label("NANDROLONE DECANOATE 25 MG\nMRP 92.50 PER AMPOULE", [("nandrolone decanoate", 25, "mg")], "other") == (["nandrolone decanoate"], "injection")
    def line(text, products, decision="resolved", cid="C1", reason=None):
        cands = [(f"C{i + 1}", {"name": n, "manufacturer": "X", "composition_text": "Calcitriol (0.25mcg)"}) for i, n in enumerate(products)]
        sig = {"freq": "OD", "days": None}
        out = make_output("resolved", candidate_id=cid, form="tablet", release="plain", salts=[{"name": "x", "strength": 1, "unit": "mg"}], sig=sig) if decision == "resolved" else make_output(decision, reason, sig=sig)
        return checked3(rx_prompt(text, cands), out, names, table, {"caldilead"})["decision"]
    assert line("TelmiPrime AM, OD", ["Telmiprime AM Tablet", "Telmiprime AM  Tablet"]) == "needs_clarification"
    assert line("Cholvak D3 softgel capsul OD", ["Cholvac-D3 Softgel Capsule", "C-Hop 400mg Soft Gelatin Capsule"]) == "resolved"
    assert line("C. golwishma softgel OD", ["Glowishma Softgel Capsule", "Glowishma TX 500mg Tablet"]) == "resolved"
    assert brand_fits("Syra Softgel Capsule OD", "Syrapol D 30mg/20mg Capsule SR", {"caldilead"}) is None  # not short for it
    assert line("Nosore Gel Paan 5 दिन OD", ["Nosore Gel Paan", "Nosect Syrup"]) == "resolved"
    assert line("IZ K Tab OD", ["IZ K Cream", "IZ K Lotion"], "needs_clarification", reason="ambiguous_product") == "needs_clarification"


def test_50_one_ingredient_a_line_and_strengths_that_are_not_printed():
    from saltswap.checked import checked3, lookup_names
    from saltswap.prompts import rx_prompt, strip_prompt
    from saltswap.schema import make_output
    names = {"ambroxol", "levocetirizine", "amlodipine", "olmesartan", "cefpodoxime", "clavulanic acid", "nepafenac", "sodium chloride", "isosorbide dinitrate", "levocetirizine", "montelukast"}
    table = lookup_names(names)
    end = "\nKeep out of reach of children.\nM.R.P. Rs. 54.75 incl. of all taxes"
    def label(text, salts, form="tablet", per=None, refuse=None):
        salts = [{"name": n, "strength": q, "unit": u} for n, q, u in salts]
        out = checked3(strip_prompt(text + end), make_output("refuse", refuse) if refuse else make_output("resolved", form=form, release="plain", per=per, salts=salts), names, table)
        return out["reason"] or {s["name"]: s["strength"] for s in out["salts"]}
    two = "Zeotrin Forte Tablet\nEach tablet contalns:\nAmbroxol BP 60 MG\nLevocetirizine IP 2.5mg"
    right = {"ambroxol": 60, "levocetirizine": 2.5}
    assert label(two, [("ambroxol", 600, "mg"), ("levocetirizine", 2.5, "mg")]) == right
    assert label(two, [("levocetirizine", 2.5, "mg")]) == right  # one left out
    assert label(two, [], refuse="composition_incomplete") == right and label(two, [], refuse="unreadable") == right
    assert label("Each tablct contains: O1mesartan BP 40mg\nAmlodipine Besilate 8P Eq. to Amlodipine 5 mg", [("amlodipine", 50, "mg"), ("olmesartan", 40, "mg")]) == {"amlodipine": 5, "olmesartan": 40}
    assert label("Each tablet contains: Levocetirizine Dihydrochloride USP Eq. to Levocetirizine 5rng, Monte1ukast Sodium BP Eq. to Montelukast 10MG",
                 [("levocetirizine", 5, "mg"), ("montelukast", 10, "mg")]) == {"levocetirizine": 5, "montelukast": 10}
    missing = "Each 5 ml contains: Cefpodoxime IP\nPotassium Clavulanate IP equivalent to Clavulanic Acid 31.25 mg"
    assert label(missing, [], refuse="composition_incomplete") == "composition_incomplete"
    assert label("Each tablet contains: Ambroxol IP; Levocetirizine IP 5 mg", [("ambroxol", 10, "mg"), ("levocetirizine", 5, "mg")]) == "composition_incomplete"  # a made-up strength
    assert label("Each tablet contains: Levocetirizine IP 5 mg\nAmbroxol IP, Propylparaben IP 0.02% w/v (as preservative)", [("levocetirizine", 5, "mg")]) == "composition_incomplete"
    assert label("Each 1 ml contains:\nNepafenac IP 0.1% w/v\nSodium Chloride IP q.s.", [("nepafenac", .1, "%")], "drops", "1 ml") == {"nepafenac": .1}
    assert label("Each tablet contains: Isosorbide Dinitrate BP 5mg", [("isosorbide", 5, "mg")]) == {"isosorbide dinitrate": 5}
    cands = [("C1", {"name": "RO ON 20mg Tablet", "manufacturer": "X", "composition_text": "Rosuvastatin (20mg)"}), ("C2", {"name": "RO ON 10mg Tablet", "manufacturer": "X", "composition_text": "Rosuvastatin (10mg)"})]
    said = make_output("resolved", candidate_id="C1", form="tablet", release="plain", salts=[{"name": "rosuvastatin", "strength": 20, "unit": "mg"}], sig={"freq": "OD", "days": 5})
    assert checked3(rx_prompt("TAB ro on 20mg OD for 5 days", cands), said, names, table, {"roon"})["candidate_id"] == "C1"
