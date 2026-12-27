"""Check opt-in tools offline. Parse their matching expressions without loading remote JS."""
import json
import re
from pathlib import Path

FEATURES = {
    'QuickSearch': ('duckduckgo.com',),
    'Script-Hub': ('script.hub',),
    'BoxJs': ('boxjs.com', 'boxjs.net'),
    'TestFlightRegionUnlock': ('testflight.apple.com',),
    'Node_detection_tool': (),
}
PROXY = {'Script-Hub': 'scripthub.vercel.app', 'BoxJs': 'cdn.jsdelivr.net',
         'TestFlightRegionUnlock': 'testflight.apple.com'}
RAW = 'https://raw.githubusercontent.com/'
HUB = RAW + 'Script-Hub-Org/Script-Hub/a9c513f46a40df5a4e08351d150dbabb73d037a5/'
BOX = RAW + 'chavyleung/scripts/66140b44be9cfbecabfa96e6a24c65d60b88c73a/box/chavy.boxjs.js'
NODE = RAW + 'suncaomei/Loon/main/scripts/node.js'


def check_feature(name, entries, opts):
    assert opts['enabled'] == 'false', name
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
    else:
        if name == 'BoxJs':
            fixtures = {'https://boxjs.com/': BOX, 'https://boxjs.net/api': BOX}
            assert len(lines) == 1 and not actions('https://sub.boxjs.com/')
        else:
            root = 'http://script.hub/'
            source = '_start_/https://example.org/demo/_end_/demo.txt?type='
            fixtures = {root: HUB+'script-hub.js', root+'edit/': HUB+'script-hub.js',
                        root+'file/'+source+'rule-set': HUB+'rule-parser.js',
                        root+'file/'+source+'loon-plugin&target=surge-module': HUB+'Rewrite-Parser.js',
                        root+'convert/'+source+'qx-script': HUB+'script-converter.js'}
            assert len(lines) == 4
        for url, script in fixtures.items():
            action, = actions(url)
            assert action.startswith('script("'+script+'") with tag="'), url
