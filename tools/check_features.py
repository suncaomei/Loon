"""Check local tools offline. Parse their matching expressions without loading remote JS."""
import json
import re
from pathlib import Path

FEATURES = {
    'QuickSearch': ('duckduckgo.com',),
    'TestFlightRegionUnlock': ('testflight.apple.com',),
    'Node_detection_tool': (),
}
PROXY = {'TestFlightRegionUnlock': 'testflight.apple.com'}
RAW = 'https://raw.githubusercontent.com/'
EXTERNAL = {
    'https://raw.githubusercontent.com/Script-Hub-Org/Script-Hub/main/modules/script-hub.loon.plugin': 'Script-Hub',
    'https://raw.githubusercontent.com/chavyleung/scripts/master/box/rewrite/boxjs.rewrite.loon.plugin': 'BoxJS',
    RAW + 'sub-store-org/Sub-Store/master/config/Loon.plugin': 'Sub-Store',
}
NODE = RAW + 'suncaomei/Loon/main/scripts/node.js'


def check_feature(name, entries, opts):
    assert opts['enabled'] == 'true', name
    sections = {}
    for section, line in entries:
        sections.setdefault(section, []).append(line)
    hosts = FEATURES[name]
    assert sections.pop('[MitM]', []) == (['hostname = ' + ', '.join(hosts)] if hosts else [])
    if name in PROXY:
        assert opts['policy'] == '默认代理'
        assert sections.pop('[Rule]') == ['DOMAIN,' + PROXY[name] + ',PROXY']
    key = '[Rewrite]' if name in ('QuickSearch', 'TestFlightRegionUnlock') else '[Script]'
    lines = sections.pop(key)
    assert not sections
    if name == 'Node_detection_tool':
        assert (Path(__file__).resolve().parents[1]/'scripts/node.js').is_file()
        assert len(lines) == 3
        for line, mode in zip(lines, ('route', 'geo', 'services')):
            assert line.startswith(f'generic then script("{NODE}", "{mode}") with tag="')
            assert line.endswith('timeout=20')
        return
    expressions = []
    for line in lines:
        match = re.fullmatch(r'request if \$\{url\} ~= /(.+?)/i(?: as search)? then (.+)', line)
        assert match, name
        expressions.append((re.compile(match[1], re.I), match[2]))

    def actions(url):
        return [action for pattern, action in expressions if pattern.match(url)]

    for host in hosts:
        assert not actions('https://'+host+'.invalid/?q=gh+test')
    if name == 'QuickSearch':
        engines = dict(bd='www.baidu.com', bdimg='image.baidu.com', gimg='www.google.com',
                       b='www.bing.com', wk='zh.wikipedia.org', qm='www.qimai.cn',
                       gh='github.com', g='www.google.com')
        assert len(lines) == len(engines)+1
        root = 'https://duckduckgo.com/'
        for prefix, host in engines.items():
            for sep in ('+', '%20'):
                url = root+'?t=iphone&q='+prefix+sep+'a%26b+c&ia=web'
                action, = actions(url)
                assert action.startswith('redirect(302, "https://'+host+'/')
                assert '$'+'{search.1}' in action
                assert next(p.match(url)[1] for p,_ in expressions if p.match(url)) == 'a%26b+c'
        assert 'www.google.com' in actions(root+'?q=x')[0]
        assert not actions(root+'?q=') and not actions(root+'settings?q=b+x')
    elif name == 'TestFlightRegionUnlock':
        root = 'https://testflight.apple.com/v1/accounts/123/apps/456/'
        action, = actions(root+'install')
        assert len(lines) == 1 and not actions(root+'refresh') and not actions(root+'install/extra')
        body = re.fullmatch(r'request\.body\.replace\(/(.+)/, (".*")\)', action)
        assert body
        for original in ('{"storefrontId":"143465-19,29","id":7}', '{"id":7}'):
            data = json.loads(original)
            if 'storefrontId' in data:
                data['storefrontId'] = '143441-19,29'
            assert json.loads(re.sub(body[1], json.loads(body[2]), original)) == data
