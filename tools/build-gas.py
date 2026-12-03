#!/usr/bin/env python3
"""Собирает сайт из docs/ в HTML-файлы для Apps Script (сайт открывается прямо по ссылке /exec).

python3 tools/build-gas.py <папка_вывода>
Создаёт: SiteAdmin.html, SiteForm.html (страницы) и site_*.html (стили и скрипты, подключаются через inc_).
"""
import re, sys, pathlib

root = pathlib.Path(__file__).resolve().parent.parent / 'docs'
out = pathlib.Path(sys.argv[1])
out.mkdir(parents=True, exist_ok=True)

ASSETS = {
    'style.css': 'site_style', 'admin.css': 'site_admin_css',
    'api.js': 'site_api', 'import.js': 'site_import', 'reconcile.js': 'site_reconcile',
    'admin.js': 'site_admin', 'form.js': 'site_form',
}
for src, name in ASSETS.items():
    text = (root / 'assets' / src).read_text(encoding='utf-8')
    if '<?' in text or '</script' in text.lower():
        sys.exit(f'{src}: содержит «<?» или «</script» — не встраивается в шаблон Apps Script')
    tag = 'style' if src.endswith('.css') else 'script'
    (out / f'{name}.html').write_text(f'<{tag}>\n{text}\n</{tag}>\n', encoding='utf-8')

# Офис — из настроек таблицы, адрес — сам скрипт; ссылки между страницами — на /exec
BOOT = ('<script>window.TMC_GAS = true;'
        "window.OFFICES = [{ id: 'gas', name: <?!= JSON.stringify(office) ?>, api: 'gas' }];"
        'window.TMC_FORM_URL = <?!= JSON.stringify(formUrl) ?>;</script>')


def page(src, name):
    html = (root / src).read_text(encoding='utf-8')
    html = re.sub(r'<link rel="stylesheet" href="assets/([\w.]+)\?v=\w+">',
                  lambda m: f"<?!= inc_('{ASSETS[m.group(1)]}') ?>", html)
    html = re.sub(r'<script src="offices\.js\?v=\w+"></script>', BOOT, html)
    html = re.sub(r'<script src="assets/([\w.]+)\?v=\w+"></script>',
                  lambda m: f"<?!= inc_('{ASSETS[m.group(1)]}') ?>", html)
    html = re.sub(r'<!DOCTYPE html>\s*', '', html, flags=re.I)
    if re.search(r'(href|src)="(assets/|offices\.js|zayavka\.html|index\.html)', html):
        sys.exit(f'{src}: осталась относительная ссылка — допишите замену в build-gas.py')
    (out / f'{name}.html').write_text(html, encoding='utf-8')


page('index.html', 'SiteAdmin')
page('zayavka.html', 'SiteForm')
print('готово:', ', '.join(sorted(p.name for p in out.glob('Site*.html')) + sorted(p.name for p in out.glob('site_*.html'))))
