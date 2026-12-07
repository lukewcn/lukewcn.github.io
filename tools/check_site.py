#!/usr/bin/env python3
"""Checks the static site and published paths without browser or network access."""

from __future__ import annotations

from html.parser import HTMLParser
from pathlib import Path
import re
import sys
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
APPS = ('bestrar', 'wordtree')
APP_PAGES = ('index', 'privacy', 'terms', 'support')
VOID_TAGS = frozenset({'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta', 'param', 'source', 'track', 'wbr'})


class Page(HTMLParser):
    """Collects local references and checks the structure of one HTML page."""

    def __init__(self, path: Path) -> None:
        super().__init__(convert_charrefs=True)
        self.path = path
        self.references: list[str] = []
        self.styles: list[str] = []
        self.scripts: list[str] = []
        self.ids: set[str] = set()
        self.stack: list[str] = []
        self.headings = 0
        self.language = ''
        self.has_title = False

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        """Records navigation, resources and document structure."""
        attributes = dict(attrs)
        if tag not in VOID_TAGS:
            self.stack.append(tag)
        if tag == 'html':
            self.language = attributes.get('lang') or ''
        if tag == 'title':
            self.has_title = True
        if tag == 'h1':
            self.headings += 1
        identifier = attributes.get('id')
        if identifier:
            assert identifier not in self.ids, f'{self.path}: duplicate id {identifier}'
            self.ids.add(identifier)
        for name in ('href', 'src'):
            if name in attributes:
                value = attributes[name]
                assert value, f'{self.path}: empty {name}'
                self.references.append(value)
        if tag == 'link' and attributes.get('rel') == 'stylesheet':
            self.styles.append(attributes.get('href') or '')
        if tag == 'script':
            source = attributes.get('src')
            assert source, f'{self.path}: inline script should use a shared file'
            self.scripts.append(source)
        if tag == 'meta' and attributes.get('name') == 'viewport':
            assert 'user-scalable=no' not in (attributes.get('content') or ''), f'{self.path}: zoom disabled'

    def handle_endtag(self, tag: str) -> None:
        """Rejects mismatched or unclosed markup in the static source."""
        assert self.stack and self.stack.pop() == tag, f'{self.path}: mismatched </{tag}>'


def local_target(source: Path, reference: str) -> Path | None:
    """Resolves a site reference and checks email addresses without making requests."""
    parsed = urlsplit(reference)
    if parsed.scheme in ('https', 'http') or parsed.netloc:
        return None
    if parsed.scheme == 'mailto':
        assert re.fullmatch(r'[^\s@{}]+@[^\s@{}]+\.[^\s@{}]+', unquote(parsed.path)), f'{source}: invalid email'
        return None
    assert not parsed.scheme, f'{source}: unsupported URL scheme {parsed.scheme}'
    value = unquote(parsed.path)
    target = (ROOT / value.lstrip('/') if value.startswith('/') else source.parent / value).resolve() if value else source
    assert target.is_relative_to(ROOT), f'{source}: reference leaves the site: {reference}'
    if target.is_dir():
        target /= 'index.html'
    assert target.is_file(), f'{source}: missing resource {reference}'
    return target


def main() -> int:
    """Checks every page, resource and legacy BestRAR compatibility entry."""
    pages: dict[Path, Page] = {}
    for path in sorted(ROOT.rglob('*.html')):
        page = Page(path)
        page.feed(path.read_text(encoding='utf-8'))
        page.close()
        assert not page.stack, f'{path}: unclosed HTML elements'
        assert page.language and page.has_title and page.headings == 1, f'{path}: missing document metadata or heading'
        expected_css = 'assets/site.css' if path.parent == ROOT else '../assets/site.css'
        assert page.styles == [expected_css], f'{path}: use the shared stylesheet'
        if 'bestrar' in path.relative_to(ROOT).parts:
            assert page.scripts == ['../assets/analytics.js'], f'{path}: BestRAR analytics entry changed'
        else:
            assert not page.scripts, f'{path}: analytics must stay off the directory and WordTree'
        pages[path] = page

    expected_pages = [ROOT / 'index.html'] + [ROOT / app / f'{page}.html' for app in APPS for page in APP_PAGES]
    assert all(path in pages for path in expected_pages), 'A published page is missing'
    assert (ROOT / '.nojekyll').is_file(), 'Missing .nojekyll for direct static publishing'
    assert (ROOT / 'bestrar/app-ads.txt').is_file(), 'Existing BestRAR app-ads.txt is missing'

    for path, page in pages.items():
        for reference in page.references:
            target = local_target(path, reference)
            fragment = unquote(urlsplit(reference).fragment)
            if target in pages and fragment:
                assert fragment in pages[target].ids, f'{path}: missing anchor {reference}'
        if path.parent != ROOT:
            assert '../index.html' in page.references, f'{path}: missing directory navigation'
            assert all(f'{name}.html' in page.references for name in APP_PAGES), f'{path}: missing app navigation'
        print(f'OK {path.relative_to(ROOT)}')

    for stylesheet in ROOT.rglob('*.css'):
        for reference in re.findall(r'url\([\'"]?([^\'"\)]+)[\'"]?\)', stylesheet.read_text()):
            if not reference.startswith('data:'):
                local_target(stylesheet, reference)
    for page in APP_PAGES:
        legacy = ROOT / 'bestrar' / f'{page}_files'
        assert (legacy / 'style.css').read_text().count('@import') == 1, f'{legacy}: missing CSS compatibility entry'
        script = legacy / 'hm.js'
        assert '../../assets/analytics.js' in script.read_text(), f'{script}: missing JS compatibility entry'
        local_target(script, '../../assets/analytics.js')
    print(f'Passed: {len(pages)} pages, local references, anchors, email, shared assets and legacy BestRAR paths.')
    return 0


if __name__ == '__main__':
    try:
        sys.exit(main())
    except (AssertionError, OSError, ValueError) as error:
        print(f'FAIL: {error}', file=sys.stderr)
        sys.exit(1)
