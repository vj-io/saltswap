PY ?= python
SMOKE ?= /tmp/saltswap-smoke

.PHONY: test smoke kb seeds

test:
	$(PY) -m pytest -q

# Fixture prices and FX codes are invented: smoke output is never a result.
smoke:
	rm -rf $(SMOKE)
	$(PY) scripts/01_build_kb.py --brands fixtures/brands_fixture.csv --generics fixtures/generics_fixture.csv --out $(SMOKE)/kb.json > $(SMOKE).log
	$(PY) scripts/02_make_seeds.py --kb $(SMOKE)/kb.json --train 300 --test 200 --dev 60 --out-dir $(SMOKE)/seeds >> $(SMOKE).log
	$(PY) scripts/07_baseline_rules.py --gold $(SMOKE)/seeds/test_frozen.jsonl --out $(SMOKE)/rules.jsonl >> $(SMOKE).log
	$(PY) scripts/08_score.py --gold $(SMOKE)/seeds/test_frozen.jsonl --kb $(SMOKE)/kb.json --pred rules=$(SMOKE)/rules.jsonl --out $(SMOKE)/results

kb:
	$(PY) scripts/01_build_kb.py --brands data/raw/brands.csv --generics data/raw/generics.csv --columns configs/columns.json --overrides configs/ja_overrides.csv --out data/kb/kb.json

seeds:
	$(PY) scripts/02_make_seeds.py --kb data/kb/kb.json --out-dir data/seeds
