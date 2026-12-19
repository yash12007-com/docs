.PHONY: build serve

build:
	@if [ -x ../.venv/bin/python ]; then ../.venv/bin/python scripts/build_translations.py; elif [ -x .venv/bin/python ]; then .venv/bin/python scripts/build_translations.py; else python3 scripts/build_translations.py; fi

serve:
	@if [ -x ../.venv/bin/python ]; then ../.venv/bin/python scripts/build_translations.py; elif [ -x .venv/bin/python ]; then .venv/bin/python scripts/build_translations.py; else python3 scripts/build_translations.py; fi
	python3 -m http.server 4000 --directory _site
