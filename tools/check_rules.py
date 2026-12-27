"""Check the published Loon resources and export a local routing preview."""
import ipaddress
import re
from pathlib import Path
from check_apps import CASES, check_app
from mirrors import HOSTS, validate_plugin
from check_features import FEATURES, check_feature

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
    app_checks = set()
    restricted = {}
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
            entries = list(rows(src))
            name = Path(path).stem
            if name in HOSTS:
                validate_plugin(name, src, BASE)
                assert opt['policy'] == ('兜底后备策略' if name == 'Sub-Store' else '默认代理')
                continue
            if name in FEATURES:
                check_feature(name, entries, opt)
                continue
            if name.startswith('Clean_') or name in ('Block_HTTPDNS_IP', 'Block_Ads_Enhanced', 'ASN_CN'):
                assert enabled, path
            if any(part in ('[MitM]', '[Rewrite]') for part, _ in entries):
                assert enabled and name.startswith('Clean_')
                check_app(name[6:], entries)
                app_checks.add(name[6:])
                continue
            for part, rule in entries:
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
                if name.startswith('Clean_') or name in ('Block_HTTPDNS_IP', 'Block_Ads_Enhanced', 'ASN_CN'):
                    restricted.setdefault(name, []).append((kind, value, policy))
                ordered.append((0, ','.join([kind,value,*rest]), policy, enabled))
        else:
            assert section == '[Remote Rule]' and opt['policy'] in groups | {'DIRECT','REJECT'}
            for _, rule in rows(src):
                ordered.append((1, rule, opt['policy'], enabled))
    assert paths == {p.relative_to(ROOT).as_posix() for pattern in ('rules/*.lsr','plugins/*.lpx') for p in ROOT.glob(pattern)} | {p for p in (overrides or {}) if p.endswith(('.lsr', '.lpx'))}
    assert app_checks == set(CASES)
    assert all('plugins/'+name+'.lpx' in paths for name in FEATURES)
    for name, entries in restricted.items():
        for kind, value, action in entries:
            if name == 'ASN_CN':
                assert kind == 'IP-ASN' and action == 'DIRECT'
            elif name == 'Block_HTTPDNS_IP':
                network = ipaddress.ip_network(value)
                assert kind == 'IP-CIDR' and action == 'REJECT' and network.prefixlen == 32
                assert network.is_global and str(network.network_address) not in {
                    '223.5.5.5','223.6.6.6','119.29.29.29','1.12.12.12','120.53.53.53'}
            else:
                assert kind == 'DOMAIN' and action == 'REJECT', name
    for key, line in hosts.items():
        if key.startswith('*.'):
            assert line[2:] == hosts[key[2:]], key
        elif not line.endswith('server:system'):
            assert '*.'+key in hosts, key
    inline, domains, suffixes = [], {}, set()
    for _, rule, policy, enabled in sorted(ordered, key=lambda x:x[0]):
        kind, value = validate(rule)
        assert (kind,value) not in seen, rule
        seen.add((kind,value))
        if not enabled:
            continue
        if kind.startswith('DOMAIN'):
            parts = value.split('.')
            assert not any('.'.join(parts[i:]) in suffixes for i in range(len(parts))), rule
            if kind == 'DOMAIN-SUFFIX':
                suffixes.add(value)
            domains[value] = policy
        inline.append(','.join([kind,value,policy]+rule.split(',')[2:]))
    assert inline[-1]=='GEOIP,CN,DIRECT'
    tests = {
        'api.push.apple.com':'默认代理', 'www.apple.com':'DIRECT',
        'download.epicgames.com':'DIRECT', 'store.epicgames.com':'默认代理',
        'assets1.xboxlive.com':'DIRECT','www.xbox.com':'默认代理',
        'gemini.google.com':'美国时延优选','copilot.microsoft.com':'美国时延优选',
        'login.microsoftonline.com':'DIRECT','api.telegram.org':'默认代理',
        'www.tiktok.com':'新国时延优选','httpdns.bilivideo.com':'REJECT',
        'www.bilivideo.com':'DIRECT','dns.alidns.com':'DIRECT','doh.pub':'DIRECT',
        'dns.weixin.qq.com':'REJECT','weixin.qq.com':'DIRECT',
        'test.invalid':None,
        'arxiv.org':'默认代理','ads.youtube.com':'REJECT','www.youtube.com':'默认代理',
        'www.routerlogin.net':'DIRECT', 'routerlogin.net':'DIRECT', 'tplinkwifi.net':'DIRECT',
        'gs2.ww.prod.dl.playstation.net':'DIRECT','store.playstation.com':'默认代理',
        'developer.amd.com.cn':'DIRECT','host.livekit.cloud':None,'isnssdk.com':None,
        'dns.jd.com':'REJECT','pay.jd.com':'DIRECT','login-service.mobile-bank.psbc.com':'DIRECT',
        'mobile.12306.cn':'DIRECT','mp.weixin.qq.com':'DIRECT','login.taobao.com':'DIRECT',
        'mobads.baidu.com':'REJECT','www.baidu.com':'DIRECT','dsp-x.jd.com':'REJECT',
        'stat.y.qq.com':'REJECT','www.github.com':'默认代理','chatgpt.com':'美国时延优选',
        'store.steampowered.com':'默认代理','cdn.steamcontent.com':'DIRECT',
        'www.netflix.com':'默认代理','www.disneyplus.com':'默认代理','max.com':'默认代理',
        'www.mytvsuper.com':'香港时延优选','www.gamer.com.tw':'台湾时延优选',
        'www.instagram.com':'默认代理','x.com':'默认代理','www.reddit.com':'默认代理',
        'scholar.google.com':'默认代理','www.google.com':'默认代理','www.speedtest.net':None,
        'www.coinbase.com':None,
    }
    for key, line in hosts.items():
        if not key.startswith('*.'):
            tests[key] = 'DIRECT'
    for domain, expected in tests.items():
        parts = domain.split('.')
        actual = domains.get(domain)
        for i in range(1, len(parts)):
            parent = '.'.join(parts[i:])
            if actual is None and parent in suffixes:
                actual = domains[parent]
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
        if line.startswith(BASE) and Path(line.split(',')[0]).stem not in HOSTS:
            continue
        if line.startswith('FINAL,'):
            result.extend(inline)
        result.append(line)
        if line == '[Host]':
            result.extend(hosts.values())
    preview = ROOT / 'private/Loon.preview.lcf'
    preview.parent.mkdir(exist_ok=True)
    preview.write_text('\n'.join(result)+'\n', encoding='utf-8')
    print(f'{len(paths)} resources, {len(inline)} active rules, {len(hosts)} host mappings, {len(tests)} domain checks, {len(app_checks)} rewrite plugins passed')


if __name__ == '__main__':
    main()
