"""Reviewable snapshots of Loon plugins and their declared entry scripts."""
import hashlib
import re
from pathlib import Path

HOSTS = {
    'BoxJS': {'boxjs.com', 'boxjs.net', '*.boxjs.com', '*.boxjs.net'},
    'Script-Hub': {'script.hub', '*.script.hub'},
    'Sub-Store': {'sub.store'},
}
PARSER = 'scripts/vendor/sub-store-parser.loon.min.js'
RELEASE = 'https://github.com/sub-store-org/Sub-Store/releases/latest/download/'


def digest(text):
    return hashlib.sha256(text.replace('\r\n', '\n').encode()).hexdigest()


def validate_plugin(name, text, base):
    sections = re.findall(r'^\[([^\]]+)\]', text, re.M)
    expected = ['Rule', 'Script', 'MITM']
    if name == 'Sub-Store':
        expected.append('Argument')
    assert sorted(sections) == sorted(expected), name
    hosts, = re.findall(r'^hostname\s*=\s*(.+)$', text, re.M)
    assert {h.strip() for h in hosts.split(',')} == HOSTS[name], name
    assert '#!icon=' + base + 'icon/Other_icon/120px/' + name + '.png' in text
    assert '#!author=' in text and '#!name=' in text
    scripts = re.findall(r'(?:script-path=|script\(")([^",\s)]+)', text)
    assert len(scripts) == {'Sub-Store': 3, 'BoxJS': 1, 'Script-Hub': 4}[name]
    assert all(url.startswith(base + 'scripts/vendor/') for url in scripts)
    return {url[len(base):] for url in scripts}


def render(manifest, texts, base):
    result = {}
    used = {PARSER}
    for path, url in manifest.items():
        text = texts[url].replace('\r\n', '\n')
        if path.endswith('.js'):
            assert re.fullmatch(r'scripts/vendor/[\w.-]+\.js', path)
            assert path.split('/')[-1] == url.split('/')[-1]
            assert len(text) > 1000 and 'function' in text
        else:
            name = Path(path).stem
            assert name in HOSTS and path == f'plugins/{name}.lpx'
            text = re.sub(r'^#!icon=.*$', '#!icon=' + base + 'icon/Other_icon/120px/' + name + '.png', text, flags=re.M)
            for dest, src in manifest.items():
                if dest.endswith('.js'):
                    text = text.replace(src, base + dest)
                    if '/Sub-Store/release/' in src:
                        text = text.replace(RELEASE + Path(dest).name, base + dest)
            text = '\n'.join(line.rstrip() for line in text.splitlines()).rstrip() + '\n'
            used.update(validate_plugin(name, text, base))
        result[path] = text
    assert used == {path for path in manifest if path.endswith('.js')}
    assert set(result) == used | {f'plugins/{name}.lpx' for name in HOSTS}
    return result
