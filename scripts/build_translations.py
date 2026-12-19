#!/usr/bin/env python3
"""Build Jekyll and generate Argos Translate locale variants."""

from __future__ import annotations

import html
import json
import shutil
import subprocess
import sys
from html.parser import HTMLParser
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "_site"
SOURCE_LANG = "en"
LANGUAGES = {
    "hi": ("hi", "Hindi"),
    "ja": ("ja", "Japanese"),
    "fr": ("fr", "French"),
    "de": ("de", "German"),
    "es": ("es", "Spanish"),
    "pt": ("pt", "Portuguese"),
    "zh-CN": ("zh", "Chinese (Simplified)"),
    "ko": ("ko", "Korean"),
}
SKIPPED_TAGS = {"code", "pre", "script", "style", "kbd", "samp", "textarea"}
TRANSLATED_ATTRIBUTES = {"title", "alt", "aria-label", "placeholder", "content"}


def build_jekyll() -> None:
    subprocess.run(["bundle", "exec", "jekyll", "build"], cwd=ROOT, check=True)


def ensure_argos_package(from_code: str, to_code: str) -> bool:
    import argostranslate.package

    for installed in argostranslate.package.get_installed_packages():
        if installed.from_code == from_code and installed.to_code == to_code:
            return True

    argostranslate.package.update_package_index()
    available = argostranslate.package.get_available_packages()
    candidates = [
        package
        for package in available
        if package.from_code == from_code and package.to_code == to_code
    ]
    if not candidates:
        return False

    download_path = candidates[0].download()
    argostranslate.package.install_from_path(download_path)
    return True


class TranslatedHTML(HTMLParser):
    def __init__(self, locale: str, translate_text, base_url: str) -> None:
        super().__init__(convert_charrefs=True)
        self.locale = locale
        self.translate_text = translate_text
        self.base_url = base_url
        self.output: list[str] = []
        self.skipped = 0
        self.do_not_translate = False

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        skip = self.skipped > 0 or tag in SKIPPED_TAGS
        if skip:
            self.skipped += 1

        attrs_dict = dict(attrs)
        translated_attrs: list[tuple[str, str | None]] = []
        for name, value in attrs:
            if value is None:
                translated_attrs.append((name, None))
                continue

            if name == "lang" and tag == "html":
                value = self.locale
            elif name in {"href", "src"} and "data-language-link" not in attrs_dict:
                value = self._rewrite_locale_url(name, value)
            elif name in TRANSLATED_ATTRIBUTES and not skip and "translate" not in dict(attrs):
                value = self.translate_text(value)

            translated_attrs.append((name, value))

        attrs_text = "".join(
            f' {name}' if value is None else f' {name}="{html.escape(value, quote=True)}"'
            for name, value in translated_attrs
        )
        self.output.append(f"<{tag}{attrs_text}>")

    def handle_startendtag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self.handle_starttag(tag, attrs)
        self.output[-1] = self.output[-1].removesuffix(">") + " />"

    def handle_endtag(self, tag: str) -> None:
        self.output.append(f"</{tag}>")
        if self.skipped > 0:
            self.skipped -= 1

    def handle_data(self, data: str) -> None:
        if self.skipped > 0 or not data.strip():
            self.output.append(data)
            return

        translated = self.translate_text(data)
        self.output.append(translated)

    def handle_entityref(self, name: str) -> None:
        self.output.append(f"&{name};")

    def handle_charref(self, name: str) -> None:
        self.output.append(f"&#{name};")

    def _rewrite_locale_url(self, attribute: str, value: str) -> str:
        if attribute == "href" and value.startswith("/") and not value.startswith("//"):
            if value.startswith(f"/{self.locale}/"):
                return value
            if value == "/" or value.startswith("/"):
                if value.startswith("/assets/") or value.startswith("/manifest.json"):
                    return value
                return f"/{self.locale}{value}"
        return value


def translate_html(source: str, locale: str, translate_text) -> str:
    parser = TranslatedHTML(locale, translate_text, "")
    parser.feed(source)
    parser.close()
    rendered = "".join(parser.output)

    rendered = rendered.replace(
        '<meta name="robots"', '<meta name="robots"', 1
    )
    alternate_links = [
        '<link rel="alternate" hreflang="en" href="https://docs.yash12007.com/">'
    ]
    for code in LANGUAGES:
        alternate_links.append(
            f'<link rel="alternate" hreflang="{code}" '
            f'href="https://docs.yash12007.com/{code}/">'
        )
    insertion = "\n".join(alternate_links)
    if "</head>" in rendered:
        rendered = rendered.replace("</head>", f"{insertion}\n</head>", 1)
    return rendered


def main() -> int:
    if not shutil.which("bundle"):
        print("Error: Bundler is not installed.", file=sys.stderr)
        return 1

    try:
        build_jekyll()
        import argostranslate.translate
    except subprocess.CalledProcessError as error:
        print(f"Jekyll build failed: {error}", file=sys.stderr)
        return error.returncode
    except ImportError:
        print(
            "Argos Translate is not installed. Run: python3 -m pip install -r requirements.txt",
            file=sys.stderr,
        )
        return 1

    cache: dict[str, str] = {}

    for locale, (argos_code, display_name) in LANGUAGES.items():
        print(f"Preparing {display_name} ({locale})...")
        package_available = ensure_argos_package(SOURCE_LANG, argos_code)
        if not package_available:
            print(
                f"  No Argos Translate package is available for en -> {argos_code}; "
                "publishing a clearly marked untranslated fallback.",
                file=sys.stderr,
            )

        def translate_text(text: str) -> str:
            if not package_available:
                return text
            if not text.strip() or not any(character.isalnum() for character in text):
                return text
            key = json.dumps([locale, text], ensure_ascii=False)
            if key not in cache:
                cache[key] = argostranslate.translate.translate(text, SOURCE_LANG, argos_code)
            return cache[key]

        locale_root = SITE / locale
        for html_file in SITE.rglob("*.html"):
            relative = html_file.relative_to(SITE)
            if relative.parts[0] in LANGUAGES:
                continue

            output_file = locale_root / relative
            output_file.parent.mkdir(parents=True, exist_ok=True)
            source = html_file.read_text(encoding="utf-8")
            output_file.write_text(
                translate_html(source, locale, translate_text),
                encoding="utf-8",
            )

        if not package_available:
            (locale_root / "_translation-status.json").write_text(
                json.dumps(
                    {
                        "locale": locale,
                        "sourceLanguage": SOURCE_LANG,
                        "status": "untranslated-fallback",
                        "reason": f"No Argos Translate package is currently available for en -> {argos_code}",
                    },
                    ensure_ascii=False,
                    indent=2,
                ),
                encoding="utf-8",
            )

        print(f"  wrote {locale_root}")

    print("Translated Jekyll build completed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
