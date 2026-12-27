"""Render the Loon catalogue and record changes to distributed resources, offline."""
import argparse
from datetime import datetime, timedelta, timezone
import hashlib
import json
from pathlib import Path
import re
from urllib.parse import quote, urlsplit

from check_rules import BASE, ROOT, rows

STATS = 'Docs/stats.json'
LOG = 'CHANGELOG.md'
START, END = '<!-- catalog:start -->', '<!-- catalog:end -->'
HISTORY = '<!-- updates -->'


def read(path):
    return (ROOT / path).read_text(encoding='utf-8')


def fingerprint(text):
    return hashlib.sha256(text.encode('utf-8')).hexdigest()


def links(url, kind):
    deep = 'https://www.nsloon.com/openloon/import?' + kind + '=' + quote(url, safe='')
    return f'[导入]({deep}) · [原文]({url})'


def inventory():
    config = read('Config/Loon.lcf')
    items = list(rows(config))
    rules, plugins = [], []
    counts = dict(groups=sum(s == '[Proxy Group]' for s, _ in items),
                  filters=sum(s == '[Remote Filter]' for s, _ in items),
                  icons=len(json.loads(read('icon/icons.json'))['icons']),
                  rule_sets=0, enabled_sets=0, local_plugins=0, external_plugins=0,
                  enabled_plugins=0, active_rules=0, active_hosts=0, mitm_hosts=0)
    files = {}
    hosts = set()
    for path in ('Config/Loon.lcf', 'icon/icons.json', *sorted(ROOT.glob('scripts/*.js'))):
        key = path if isinstance(path, str) else path.relative_to(ROOT).as_posix()
        files[key] = fingerprint(read(key))
    for section, line in items:
        if section not in ('[Plugin]', '[Remote Rule]'):
            continue
        url, *args = line.split(',')
        opts = dict(item.strip().split('=', 1) for item in args)
        enabled = opts['enabled'] == 'true'
        state = '开' if enabled else '关'
        local = url.startswith(BASE)
        if local:
            path = url[len(BASE):]
            text = read(path)
            entries = list(rows(text))
            files[path] = fingerprint(text)
        if section == '[Remote Rule]':
            assert local
            counts['rule_sets'] += 1
            counts['enabled_sets'] += enabled
            if enabled:
                counts['active_rules'] += len(entries)
            rules.append(f"| [{opts['tag']}]({path}) | {len(entries)} | {opts['policy']} | {state} | {links(url, 'rules')} |")
            continue
        counts['enabled_plugins'] += enabled
        if local:
            counts['local_plugins'] += 1
            name = re.search(r'^#!name=(.+)$', text, re.M)[1].strip()
            name = f'[{name}]({path})'
            mitm = any(sec.lower() == '[mitm]' for sec, _ in entries)
            for sec, entry in entries:
                if sec.lower() == '[mitm]':
                    hosts.update(h.strip() for h in entry.split('=',1)[1].split(','))
                if enabled and sec == '[Rule]':
                    counts['active_rules'] += 1
                if enabled and sec == '[Host]':
                    counts['active_hosts'] += 1
        else:
            assert url.endswith('/Sub-Store/master/config/Loon.plugin')
            counts['external_plugins'] += 1
            name, mitm = 'Sub-Store 官方版', True
        plugins.append(f"| {name} | {state} | {'需要' if mitm else '无需'} | {opts.get('policy','—')} | {links(url,'plugin')} |")
    counts['mitm_hosts'] = len(hosts)
    versions = json.loads(read('sources/versions.json'))
    counts['upstreams'] = len(versions)
    return {'counts': counts, 'files': files, 'sources': {k: v['sha256'] for k,v in versions.items()}}, rules, plugins


def render(stats, rules, plugins):
    lines = """## 资源概览

| 规则集 | 生效规则 | 策略组 | 插件 | DNS 映射 | 图标 |
| --- | ---: | ---: | --- | ---: | ---: |
| {enabled_sets} / {rule_sets} 开启 | {active_rules} | {groups} | {local_plugins} 个仓库插件 + {external_plugins} 个外部插件，合计开启 {enabled_plugins} 个 | {active_hosts} | {icons} |

统计依据为主配置的默认开关。生效规则只计已启用的远程规则集和仓库插件中的分流条目，不含 FINAL、重写、Host 或外部插件的内部规则。共跟踪 {upstreams} 个上游文件。

<details>
<summary>分流规则 · 按主配置顺序查看 {rule_sets} 个规则集</summary>

单独导入后，在 Loon 中按表格选择策略。若缺少对应地区的节点，先改用可用策略。

| 规则集 | 条数 | 策略 | 默认 | 订阅 |
| --- | ---: | --- | --- | --- |""".format(**stats['counts']).splitlines()
    lines += rules + ['', '</details>', '', '<details>',
        f'<summary>插件 · 查看 {len(plugins)} 项的开关、解密要求和安装链接</summary>', '',
        '单独安装时请核对 PROXY 映射。需要 MitM 的插件会解密其声明主机上的流量。', '',
        '| 插件 | 默认 | MitM | PROXY 映射 | 安装 |', '| --- | --- | --- | --- | --- |']
    return '\n'.join(lines + plugins + ['', '</details>'])


def delta(old, new, key):
    a, b = old[key], new[key]
    return [f"{'新增' if k not in a else '移除' if k not in b else '更新'} "
            + (k if key == 'files' else urlsplit(k).path.rsplit('/', 1)[-1])
            for k in sorted(a.keys() | b.keys()) if a.get(k) != b.get(k)]


def history(log, old, new):
    if log.count(HISTORY) != 1:
        raise ValueError('Missing or duplicate CHANGELOG marker')
    digest = fingerprint(json.dumps(new, sort_keys=True))
    stamp = f'<!-- inventory {digest} -->'
    if old == new:
        if not log.split(HISTORY)[1].lstrip().startswith(stamp):
            raise ValueError('CHANGELOG does not match the latest inventory')
        return log
    date = datetime.now(timezone(timedelta(hours=8))).date()
    lines = [stamp, f"### {date} · {'资源变更' if old else '首次统计'}", '']
    if old:
        for key, title in [('files','仓库文件'),('sources','上游文件')]:
            changes = delta(old, new, key)
            if changes:
                lines.append('- '+title+'：'+'、'.join(changes)+'。')
        diff = [f'{label} {old["counts"][k]} → {v}' for k, label in
                [('rule_sets','规则集'),('active_rules','启用规则'),('local_plugins','仓库插件'),
                 ('enabled_plugins','启用插件'),('active_hosts','DNS 映射'),('icons','图标')]
                if (v := new['counts'][k]) != old['counts'][k]]
        if diff:
            lines.append('- '+'，'.join(diff)+'。')
        if len(lines) == 3:
            lines.append('- 资源数量或默认开关有调整，详见统计清单。')
    else:
        lines.append('- {rule_sets} 个规则集，{active_rules} 条生效规则，{local_plugins} 个仓库插件，{active_hosts} 条 DNS 映射。'.format(**new['counts']))
    return log.replace(HISTORY, HISTORY+'\n\n'+'\n'.join(lines), 1)


def main():
    cli = argparse.ArgumentParser()
    cli.add_argument('--write', action='store_true', help='refresh tracked statistics and changelog')
    args = cli.parse_args()
    readme = read('README.md')
    if readme.count(START) != 1 or readme.count(END) != 1 or readme.index(START) >= readme.index(END):
        raise ValueError('Check README catalogue markers')
    data, rules, plugins = inventory()
    old = json.loads(read(STATS)) if (ROOT/STATS).exists() else None
    result = {LOG: history(read(LOG), old, data),
              'README.md': readme.split(START)[0]+START+'\n'+render(data,rules,plugins)+'\n'+END+readme.split(END)[1],
              STATS: json.dumps(data, sort_keys=True, ensure_ascii=False, indent=2)+'\n'}
    changed = [p for p, text in result.items() if not (ROOT/p).exists() or read(p) != text]
    if changed and not args.write:
        raise SystemExit('Run python tools/catalog.py --write to refresh '+', '.join(changed))
    for path in changed:
        (ROOT/path).write_text(result[path], encoding='utf8', newline='\n')
    print('Updated '+', '.join(changed) if changed else 'Catalogue is current')


if __name__ == '__main__':
    main()
