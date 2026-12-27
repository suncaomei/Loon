"""Offline checks for optional plugins. Do not contact app or bank endpoints."""
import re

# Positive fixture and neighbouring legitimate request.
CASES = {
    'WeChat': ('/mp/getappmsgad', '/mp/profile_ext?action=home'),
    'Bilibili': ('/x/v2/splash/list', '/x/v2/feed/index'),
    'Amap': ('/ws/aos/alimama/splash_screen', '/ws/aos/navigation'),
    'Goofish': ('/gw/mtop.taobao.idle.splash.ads/1.0/', '/gw/mtop.trade.order/1.0/'),
    'Taobao': ('/gw/mtop.alibaba.advertisementservice.getadv/1.0/', '/gw/mtop.user.login/1.0/'),
    'BaiduMap': ('/client/phpui2/?qt=ads', '/client/phpui2/?qt=route'),
    'PSBC': ('/sn00/api/public/v1/getStartUpAdvPicture/T020078', '/sn00/api/public/v1/login'),
    'CITIC': ('/cloud/banner_1.png?width=1080&height=1920', '/cloud/logo.png?width=80&height=80'),
}


def check_app(name, entries):
    good, normal = CASES[name]
    (section, line), (mitm, declaration) = entries
    assert (section, mitm) == ('[Rewrite]', '[MitM]')
    prefix = 'request if $'+'{url} ~= /'
    assert line.startswith(prefix) and declaration.startswith('hostname = ')
    pattern, action = line[len(prefix):].split('/ then ')
    assert action in ('reject_dict(200)', 'reject(204, "")', 'reject(403, "")')
    assert pattern.startswith('^') and pattern.endswith('$')
    match = re.compile(pattern).match
    hosts = declaration.split(' = ')[1].split(', ')
    if name == 'CITIC':
        assert hosts == ['autoload.bank.ecitic.com', 'imcs.citicbank.com']
    if name == 'PSBC':
        assert hosts == ['login-service.mobile-bank.psbc.com']
        assert not match('http://' + hosts[0] + good)
    for host in hosts:
        assert re.fullmatch(r'[a-z0-9.-]+', host)
        origin = 'https://' + host
        if name == 'CITIC':
            prefix = '/imcslego' if host == hosts[0] else ''
            assert not match(origin + ('' if prefix else '/imcslego') + good)
            origin += prefix
            assert match('http://' + host + prefix + good)
            assert match(origin + good + '&v=1')
            for w, h in [(1,1500),(999,1999),(1000,2000),(1299,2600),(1300,2699),
                         (0,1500),(1301,1500),(1,1499),(1,2700),(1,15000)]:
                url = f'{origin}/cloud/abc.png?width={w}&height={h}'
                assert bool(match(url)) == (1 <= w <= 1300 and 1500 <= h <= 2699), url
            assert not match('https://' + host + '.example.org' + prefix + good)
            assert not match(origin + normal)
            continue
        assert match(origin + good), name
        assert match(origin + ':443' + good + ('&' if '?' in good else '?') + 'v=1')
        for url in [origin + normal, origin + good + 'other',
                    origin + '.example.org' + good, origin + ':8443' + good]:
            assert not match(url), (name, url)
