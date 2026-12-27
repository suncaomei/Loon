"""Merge all Loon lists from one immutable-in-memory QuixoticHeart snapshot."""
from collections import Counter, defaultdict
import hashlib
import io
import ipaddress
import json
import re
import time
from urllib.request import urlopen
from zipfile import ZipFile, BadZipFile

from check_rules import ROOT, rows

ARCHIVE = 'https://codeload.github.com/QuixoticHeart/rule-set/zip/refs/heads/ruleset'
BASE = 'https://raw.githubusercontent.com/QuixoticHeart/rule-set/ruleset/loon/'
ROUTES = json.loads((ROOT/'sources/quixotic.json').read_text(encoding='utf8'))
URLS = {BASE + n + '.list' for n in ROUTES}
MARK = '# QuixoticHeart/rule-set · GPL-3.0 · 自动合并，个人内容请编辑 custom/ 同名文件'
REPORT = 'Docs/QuixoticHeart.md'


def download():
    for delay in (3, 10, 0):
        try:
            with urlopen(ARCHIVE, timeout=100) as response:
                data = response.read(160_000_001)
            if len(data) > 160_000_000:
                raise ValueError('Oversized archive')
            return ZipFile(io.BytesIO(data))
        except (OSError, BadZipFile):
            if not delay:
                raise
            time.sleep(delay)


def parents(host):
    while '.' in host:
        host = host.split('.', 1)[1]
        yield host


def destination(name, value):
    if name == 'games':
        for token, group in [('steam', 'Steam'), ('valvesoftware','Steam'), ('epicgames','Epic'),
                             ('xbox','Xbox'), ('playstation','PlayStation')]:
            if any(part.startswith(token) for part in value.split('.')):
                return group
        if value.startswith(('download.', 'cdn.', 'assets.', 'patch.')):
            return 'GameDownload'
    if name in ('socialmedia','socialmedia-cn'):
        label = value.split('.')[-2] if '.' in value else value
        if label in ('wechat','weixin','weixinbridge','wechatpay'):
            return 'WeChat'
        if label.startswith(('facebook','fbcdn','instagram','whatsapp')):
            return 'Facebook'
        if label.startswith(('twitter','twimg','tweetdeck')) or value in ('x.com','t.co'):
            return 'Twitter'
    if name == 'google' and value.startswith('scholar.'):
        return 'Scholar'
    return ROUTES[name]


def merge(archive, updates, records):
    files = {item.filename.split('/')[-1][:-5]: item for item in archive.infolist()
             if re.fullmatch(r'[^/]+/loon/[a-z0-9-]+\.list', item.filename)}
    if not set(ROUTES) <= files.keys():
        raise ValueError(f'Missing Loon lists: {set(ROUTES)-files.keys()}')
    previous = json.loads((ROOT/'sources/versions.json').read_text(encoding='utf8'))
    base = {p.stem: updates.get('rules/'+p.name, p.read_text(encoding='utf8'))
            for p in sorted((ROOT/'custom/rules').glob('*.lsr'))}
    targets = {n: 'rules/'+n+'.lsr' for n in base}
    initial = {}
    exact, suffix, ancestors = set(), set(), set()
    nets, supernets = set(), set()

    def add_network(net):
        key = int(net.network_address), net.prefixlen
        parents4 = [(key[0] >> i << i, 32-i) for i in range(32-net.prefixlen, 33)]
        if key in supernets or any(k in nets for k in parents4):
            return False
        nets.add(key)
        supernets.update(parents4)
        return True

    def remember(kind, val):
        if kind.startswith('DOMAIN'):
            exact.add(val)
            ancestors.update(parents(val))
            if kind == 'DOMAIN-SUFFIX':
                suffix.add(val)
        elif kind == 'IP-CIDR':
            add_network(ipaddress.ip_network(val))
    for n, text in base.items():
        initial[n] = {r for _, r in rows(text)}
        for r in initial[n]:
            remember(*r.split(',')[:2])
    for p in sorted((ROOT/'plugins').glob('*.lpx')):
        path = 'plugins/'+p.name
        text = updates.get(path, p.read_text(encoding='utf8'))
        if p.stem in ('Block_Ads','Block_HTTPDNS'):
            targets[p.stem] = path
            base[p.stem] = text
        for section, r in rows(text):
            if section == '[Rule]':
                remember(*r.split(',')[:2])
    exclude = {}
    for n, path in targets.items():
        file = ROOT/'custom/exclude'/(path.split('/')[-1]+'.txt')
        exclude[n] = {v for _, v in rows(file.read_text(encoding='utf8'))} if file.exists() else set()
    # Shared endpoints and prior opt-outs must not be reclaimed by generic lists.
    for host in ('akadns.net','host.livekit.cloud','turn.livekit.cloud','developer.amd.com.cn','isnssdk.com',
                 'challenges.cloudflare.com','js.stripe.com','api.cloudflare.com',
                 'location.microsoft.com','cognito-identity.us-east-1.amazonaws.com','sso.amazonaws.com',
                 'atoken.m.taobao.com','ossgw.alicdn.com','hudong.alicdn.com'):
        remember('DOMAIN-SUFFIX',host)
    for group in ('Block_Ads','Block_HTTPDNS'):
        for host in exclude[group]:
            ancestors.update(parents(host))
    additions = defaultdict(list)
    matrix, summary = [], []
    for name in ROUTES:
        item = files[name]
        if item.file_size > 24_000_000:
            raise ValueError(name)
        data = archive.read(item)
        url = BASE + name + '.list'
        lines = set(data.decode('utf-8-sig').splitlines())
        if not lines or len(lines) < previous.get(url,{}).get('count',0)*0.7:
            raise ValueError('Missing or reduced input: '+name)
        records[url] = dict(sha256=hashlib.sha256(data).hexdigest(), bytes=len(data), count=len(lines))
        overlaps = [len(lines & initial[k]) for k in initial]
        matrix.append([name, *map(str, overlaps)])
        counts = Counter()
        by_group = Counter()
        for rule in sorted(lines, key=lambda s:(s.count('.'),s)):
            kind, val, *opts = rule.split(',')
            val = val.lower()
            group = destination(name, val)
            if kind in ('IP-CIDR','IP-CIDR6'):
                net = ipaddress.ip_network(val, strict=False)
                val = str(net)
                if kind == 'IP-CIDR6' or net.version != 4 or net.prefixlen < 8 or group.startswith('Block_'):
                    counts['skip'] += 1
                    continue
                if not add_network(net):
                    counts['covered'] += 1
                    continue
                rule = 'IP-CIDR,'+val+',no-resolve'
            elif kind in ('DOMAIN','DOMAIN-SUFFIX') and not opts:
                if not re.fullmatch(r'[a-z0-9-]+(?:\.[a-z0-9-]+)*',val) or val.replace('.','').isdigit() or len(val)>253:
                    counts['skip'] += 1
                    continue
                if '.' not in val and (name != 'tld-proxy' or len(val)<2):
                    counts['skip'] += 1
                    continue
                if group.startswith('Block_') and any(val.endswith('.'+h) for h in exclude[group]):
                    counts['skip'] += 1
                    continue
                if val in exact or any(p in suffix for p in parents(val)):
                    counts['covered'] += 1
                    continue
                if ((kind == 'DOMAIN-SUFFIX' and val in ancestors) or val in exclude[group]
                        or (group == 'TikTok' and any(p in exclude[group] for p in parents(val)))):
                    counts['skip'] += 1
                    continue
                remember(kind,val)
                rule = kind+','+val+(',REJECT' if group.startswith('Block_') else '')
            else:
                counts['skip'] += 1
                continue
            additions[group].append(rule)
            by_group[group] += 1
        if not any(l.startswith(('DOMAIN,','DOMAIN-SUFFIX,','IP-CIDR,')) for l in lines):
            raise ValueError('Invalid list: '+name)
        summary.append(f"| [{name}]({url}) | {ROUTES[name]} | {len(lines)} | {sum(overlaps)} | {counts['covered']} | {counts['skip']} | {sum(by_group.values())} | " +
                       '、'.join(f'{n} {c}' for n,c in sorted(by_group.items()))+' |')
    for n, text in base.items():
        if n == 'China':
            assert text.rstrip().endswith('GEOIP,CN')
            text = text.rstrip().removesuffix('GEOIP,CN')
        text = text.rstrip()+'\n'
        if additions[n]:
            text += '\n'+MARK+'\n'+'\n'.join(sorted(additions[n]))+'\n'
        if n == 'China':
            text += 'GEOIP,CN\n'
        updates[targets[n]] = text
    header = ['来源', *initial]
    updates['Docs/QuixoticHeart.csv'] = '\n'.join(','.join(row) for row in [header,*matrix])+'\n'
    table = [f'| [{n}](../{targets[n]}) | {len(initial[n])} | {len(additions[n])} | {len(initial[n])+len(additions[n])} |'
             for n in initial]
    updates[REPORT] = """# QuixoticHeart 分流对照

[55 × 29 交叉对照表](QuixoticHeart.csv) 按规则全文相同计算交集。基线包含个人条目与独立专项源。每次同步从同一份上游压缩包生成，按下表顺序处理。默认去向之外，游戏、社交与学术域名按服务细分。没有净新增的清单仍参与每日比较。

已覆盖包括个人条目、已有父域及前面已接收的相同条目。过滤包括排除项、会扩大既有子域范围的后缀、关键词、进程、通配符及未采用的 IP 类型。交集是独立对照值，不参与合计。数量不代表已通过设备测试。

| 上游 | 默认去向 | 输入 | 与基线交集 | 已覆盖 | 过滤 | 净新增 | 新增分配 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | --- |
""" + '\n'.join(summary) + """

## 本仓库业务规则集

| 文件 | 基线 | 净新增 | 合计 |
| --- | ---: | ---: | ---: |
""" + '\n'.join(table)+'\n'
