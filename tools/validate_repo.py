"""Offline repository checks. Never print credential values."""
import json
import re
import subprocess
from pathlib import Path
from urllib.parse import unquote

from mirrors import HOSTS, PARSER, digest, validate_plugin
from check_rules import BASE, CONFIG, ROOT, rows
from sync import MARK, SOURCES
import quixotic
from upstream import MIRRORS, MONITOR, TARGETS, allowed


def check_private(files):
    secret = re.compile(
        r'-----BEGIN (?:[A-Z0-9 ]+ )?PRIVATE KEY-----|github_pat_[\w]{20,}|gh[pousr]_\w{30,}'
        r'|^\s*ca-(?:p12|passphrase)\s*=\s*\S|[?&](?:access_token|token|api_key)=[^&\s]{12,}'
        r'|https?://cdn\.zenithgrid\.co/\?', re.I | re.M)
    for name in files:
        path = ROOT / name
        if (name.lower().startswith('private/') or path.suffix.lower() in {'.p12','.pfx','.pem','.key','.conf'}
                or path.name == '.env' or path.name.startswith('.env.')):
            raise ValueError(f'Private file tracked: {name}')
        if path.suffix != '.png' and secret.search(path.read_text(encoding='utf8')):
            raise ValueError(f'Possible credential in {name}')
    for section, line in rows(CONFIG.read_text(encoding='utf8')):
        if section == '[Proxy]' or (section == '[Remote Proxy]' and
                not ('https://example.com/' in line and 'enabled=false' in line)):
            raise ValueError('Unexpected node or subscription in public configuration')


def check_extensions(config):
    """Keep the shared template free of device-specific scripts and CA data."""
    sections = re.findall(r'^\s*\[([^\]\n]+)\]\s*$', config.lower(), re.M)
    reserved = {'rewrite', 'host', 'script', 'remote script'}
    for name in reserved | {'plugin', 'mitm'}:
        assert sections.count(name) == 1, name
    groups = {line.split('=', 1)[0].strip() for sec, line in rows(config)
              if sec == '[Proxy Group]'}
    plugins, mitm = set(), {}
    decrypt = set()
    for sec, line in rows(config):
        name = sec.strip('[]').lower()
        assert name not in reserved, f'Unexpected active entry in {sec}'
        if name == 'mitm':
            key, value = (x.strip() for x in line.split('=', 1))
            assert key not in mitm, 'Duplicate MITM setting'
            mitm[key] = value
        if name != 'plugin':
            continue
        url, *args = (x.strip() for x in line.split(','))
        opts = dict(x.split('=', 1) for x in args)
        assert url not in plugins and len(args) == len(opts), 'Duplicate plugin or setting'
        plugins.add(url)
        assert opts.get('enabled') == 'true'
        assert opts.get('pin', 'false') in ('true', 'false')
        if 'policy' in opts:
            assert opts['policy'] in groups | {'DIRECT', 'REJECT'}
        mirror = Path(url).stem in HOSTS
        assert url.startswith(BASE+'plugins/') and url.endswith('.lpx'), 'Review external plugin'
        for part, entry in rows((ROOT/url[len(BASE):]).read_text(encoding='utf8')):
            if part.lower() == '[mitm]':
                key, hosts = entry.split('=', 1)
                assert key.strip() == 'hostname'
                for host in hosts.lower().split(','):
                    host = host.strip()
                    assert re.fullmatch(r'[a-z0-9-]+(?:\.[a-z0-9-]+)+', host) or (mirror and host in HOSTS[Path(url).stem]), host
                    assert host not in decrypt, f'Duplicate MitM host: {host}'
                    decrypt.add(host)
    assert {BASE+'plugins/'+name+'.lpx' for name in HOSTS} <= plugins
    assert re.findall(r'^resource-parser *= *(.+)$', config, re.M) == [BASE + PARSER]
    assert mitm == {'hostname': '', 'skip-server-cert-verify': 'false'}, 'Check MITM defaults'
    print(f'{len(plugins)} plugin entries, {len(decrypt)} local plugin MitM hosts checked')


def check_config(files):
    items = list(rows(CONFIG.read_text(encoding='utf8')))
    targets = {'DIRECT', 'REJECT'}
    for section, line in items:
        if section in ('[Remote Filter]', '[Proxy Group]'):
            name = line.split('=',1)[0].strip()
            assert name not in targets, name
            targets.add(name)
    for section, line in items:
        if section == '[Proxy Group]':
            choices = [v.strip() for v in line.split('=',1)[1].split(',')[1:] if '=' not in v]
            assert choices and set(choices) <= targets, line.split('=')[0]
    icons = json.loads((ROOT/'icon/icons.json').read_text(encoding='utf8'))['icons']
    urls = {i['url'] for i in icons}
    assert len(icons) == len(urls) > 0
    for path in [CONFIG, *ROOT.glob('plugins/*.lpx')]:
        for url in re.findall(r'https://[^\s,]+\.png', path.read_text(encoding='utf8')):
            assert url in urls, path.name
    for url in urls:
        assert url.startswith('https://')
        if url.startswith(BASE):
            assert unquote(url[len(BASE):]) in files, url
    print(f'{len(icons)} icon entries checked')


def check_examples():
    """Compare each guide sample with the first matching rule, including opt-in lists."""
    examples = re.findall(r'^\| ([A-Za-z0-9]+) \| ([a-z0-9.-]+) \| (.+?) \|$',
                          (ROOT/'Docs/实机验收.md').read_text(encoding='utf8'), re.M)
    rules = {}
    for section, line in rows(CONFIG.read_text(encoding='utf8')):
        if section != '[Remote Rule]' or not line.startswith(BASE):
            continue
        url, *args = line.split(',')
        options = dict(a.split('=',1) for a in args)
        path = ROOT / url[len(BASE):]
        expected = ('' if options['enabled'] == 'true' else '仅开启后为') + options['policy']
        rules[path.stem] = (expected, [r.split(',')[:2] for _, r in rows(path.read_text(encoding='utf8'))])
    assert len(examples) == len(rules) and {x[0] for x in examples} == set(rules)
    for name, host, policy in examples:
        first = next((key for key, (_, entries) in rules.items() for kind, value in entries
                      if host == value or (kind == 'DOMAIN-SUFFIX' and host.endswith('.'+value))), None)
        assert first == name and rules[name][0] == policy, (name, host, first, policy)
    print(f'{len(examples)} device checklist examples checked')


def check_custom():
    tracked = set(MIRRORS.values()) | set(TARGETS) | set(MONITOR.values())
    assert all(map(allowed, tracked))
    versions = json.loads((ROOT/'sources/versions.json').read_text(encoding='utf8'))
    assert set(versions) == tracked | quixotic.URLS, 'Source and version lists differ'
    used = {PARSER}
    for path, url in MIRRORS.items():
        text = (ROOT/path).read_text(encoding='utf8')
        assert versions[url]['published_sha256'] == digest(text), path
        if path.endswith('.lpx'):
            used.update(validate_plugin(Path(path).stem, text, BASE))
    assert used == {p for p in MIRRORS if p.endswith('.js')}
    report = (ROOT/'Docs/QuixoticHeart.csv').read_text(encoding='utf8').splitlines()
    header = report[0].split(',')[1:]
    assert len(header) == 29 and set(header) == {p.stem for p in (ROOT/'rules').glob('*.lsr')}
    assert len(report) == 56 and {r.split(',')[0] for r in report[1:]} == set(quixotic.ROUTES)
    assert all(len(r.split(',')) == 30 for r in report)
    for name in header:
        rel = f'rules/{name}.lsr'
        if rel in SOURCES:
            continue
        custom = (ROOT/'custom'/rel).read_text(encoding='utf8').rstrip()
        active = (ROOT/rel).read_text(encoding='utf8').partition(quixotic.MARK)[0].rstrip()
        assert active == custom.removesuffix('GEOIP,CN').rstrip() or active == custom, rel
    for path in SOURCES:
        manual = (ROOT/'custom'/path).read_text(encoding='utf8').rstrip()
        result = (ROOT/path).read_text(encoding='utf8')
        before, _, tail = result.partition(MARK)
        assert manual and before.rstrip() == manual, f'Personal content changed in {path}'
        exclude_file = ROOT/'custom/exclude'/(Path(path).name+'.txt')
        excluded = {line.lower() for _, line in rows(exclude_file.read_text(encoding='utf8'))}
        for _, rule in rows(tail):
            assert rule.split(',')[1].lower() not in excluded, f'Excluded entry in {path}'
    print('55 x 29 upstream comparison and personal sections checked')


if __name__ == '__main__':
    files = set(subprocess.check_output(['git', 'ls-files', '-z'], cwd=ROOT).decode().split('\0')) - {''}
    check_private(files)
    check_extensions(CONFIG.read_text(encoding='utf8'))
    check_config(files)
    check_custom()
    check_examples()
