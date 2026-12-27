"""Check the published Loon resources and export a local routing preview."""
import ipaddress
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = 'https://raw.githubusercontent.com/suncaomei/Loon/main/'
CONFIG = ROOT / 'Config/Loon.lcf'


def rows(text):
    section = ''
    for line in text.splitlines():
        line = line.strip()
        if line.startswith('['):
            section = line
        elif line and not line.startswith('#'):
            yield section, line


def validate(r):
    kind, value, *options = r.split(',')
    if kind in ('IP-CIDR', 'IP-CIDR6', 'IP-ASN'):
        assert options == ['no-resolve'], r
        if kind == 'IP-ASN':
            assert 0 < int(value) < 2**32
        else:
            assert ipaddress.ip_network(value).version == (6 if kind.endswith('6') else 4)
    else:
        assert not options, r
        if kind == 'GEOIP':
            assert value == 'CN'
        else:
            assert kind in ('DOMAIN', 'DOMAIN-SUFFIX') and re.fullmatch(r'[a-z0-9.-]+', value), r
    return kind, value


def main(overrides=None, preview_enabled=True):
    config = CONFIG.read_text(encoding='utf-8')
    groups = {line.split('=')[0].strip() for s, line in rows(config) if s == '[Proxy Group]'}
    assert '最终兜底' in groups and 'FINAL,最终兜底' in config.splitlines()
    paths = set()
    ordered = []
    hosts = {}
    seen = set()
    for section, line in rows(config):
        if not line.startswith(BASE):
            continue
        url, *args = line.split(',')
        opt = dict(a.split('=', 1) for a in args)
        path = url[len(BASE):]
        assert path not in paths and opt['enabled'] in ('true','false')
        paths.add(path)
        enabled = opt['enabled'] == 'true'
        src = (overrides or {}).get(path) or (ROOT / path).read_text(encoding='utf-8')
        if section == '[Plugin]':
            icon = re.search(r'^#!icon=(.+)$', src, re.M)[1]
            assert icon.startswith("https://raw.githubusercontent.com/Orz-3/mini/0e2bab71d8dbe512db9b5e7a9000a5661dd0e327/Color/") or (icon.startswith(BASE) and (ROOT / icon[len(BASE):]).is_file())
            for part, rule in rows(src):
                if part == '[Host]':
                    key, val = rule.split(' = ')
                    assert key not in hosts and val in ('server:system','server:https://doh.pub/dns-query','server:https://dns.alidns.com/dns-query')
                    assert key not in ('dns.alidns.com','doh.pub')
                    if enabled:
                        hosts[key] = rule
                    continue
                assert part == '[Rule]', part
                kind, value, policy, *rest = rule.split(',')
                assert policy in ('DIRECT','REJECT')
                ordered.append((0, ','.join([kind,value,*rest]), policy, enabled))
        else:
            assert section == '[Remote Rule]' and opt['policy'] in groups | {'DIRECT','REJECT'}
            for _, rule in rows(src):
                ordered.append((1, rule, opt['policy'], enabled))
    assert paths == {p.relative_to(ROOT).as_posix() for pattern in ('rules/*.lsr','plugins/*.lpx') for p in ROOT.glob(pattern)}
    inline, domains = [], []
    for _, rule, policy, enabled in sorted(ordered, key=lambda x:x[0]):
        kind, value = validate(rule)
        assert (kind,value) not in seen, rule
        seen.add((kind,value))
        if not enabled:
            continue
        if kind.startswith('DOMAIN'):
            for k, suffix, _ in domains:
                assert not (k=='DOMAIN-SUFFIX' and (value==suffix or value.endswith('.'+suffix))), rule
            domains.append((kind,value,policy))
        inline.append(','.join([kind,value,policy]+rule.split(',')[2:]))
    assert inline[-1]=='GEOIP,CN,DIRECT'
    tests = {
        'api.push.apple.com':'默认代理', 'www.apple.com':'DIRECT',
        'download.epicgames.com':'DIRECT', 'store.epicgames.com':'默认代理',
        'assets1.xboxlive.com':'DIRECT','www.xbox.com':'默认代理',
        'gemini.google.com':'美国时延优选','copilot.microsoft.com':'美国时延优选',
        'login.microsoftonline.com':'DIRECT','api.telegram.org':'默认代理',
        'www.tiktok.com':'新国时延优选','httpdns.bilivideo.com':'REJECT',
        'www.bilivideo.com':'DIRECT','dns.alidns.com':None,'doh.pub':None,
        'dns.weixin.qq.com':'REJECT','weixin.qq.com':'DIRECT',
        'test.invalid':None,
        'arxiv.org':'默认代理','ads.youtube.com':'REJECT','www.youtube.com':'默认代理',
    }
    for domain, expected in tests.items():
        actual = next((p for k,v,p in domains if domain==v or (k=='DOMAIN-SUFFIX' and domain.endswith('.'+v))),None)
        assert actual == expected, (domain,actual,expected)

    for address, expected in [('192.168.1.1','DIRECT'), ('149.154.160.1','默认代理')]:
        actual = next((line.split(',')[2] for line in inline if line.startswith('IP-CIDR,')
                       and ipaddress.ip_address(address) in ipaddress.ip_network(line.split(',')[1])), None)
        assert actual == expected, address
    assert 'IP-ASN,62014,默认代理,no-resolve' in inline

    if not preview_enabled:
        return
    # Embed our resources without changing the user's real subscription settings.
    result = ['# 本地预览：自有规则与插件已内联，修改主配置后重新生成。']
    for line in config.splitlines():
        if line.startswith(BASE):
            continue
        if line.startswith('FINAL,'):
            result.extend(inline)
        result.append(line)
        if line == '[Host]':
            result.extend(hosts.values())
    preview = ROOT / 'private/Loon.preview.lcf'
    preview.parent.mkdir(exist_ok=True)
    preview.write_text('\n'.join(result)+'\n', encoding='utf-8')
    print(f'{len(paths)} resources, {len(inline)} active rules, {len(hosts)} host mappings, {len(tests)} domain checks passed')


if __name__ == '__main__':
    main()
