"""Public inputs only. Hash files without running code or storing remote payloads."""
import hashlib
import json
import time
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urlparse
from urllib.request import Request, urlopen

from check_rules import ROOT


def load(name):
    return json.loads((ROOT/'sources'/f'{name}.json').read_text(encoding='utf8'))


SETTINGS = load('settings')
MONITOR = load('monitor')
SOURCES = {f'{folder}/{name}': [(item['url'], item['minimum']) for item in items]
           for folder in ('rules', 'plugins') for name, items in load(folder).items()}
TARGETS = {url: path for path, sources in SOURCES.items() for url, _ in sources}
RULE_URLS = {
    'https://raw.githubusercontent.com/VPSDance/ai-proxy-rules/main/rules/loon/global.list',
    'https://raw.githubusercontent.com/ACL4SSR/ACL4SSR/master/Clash/BanAD.list',
}
MIRRORS = load('mirrors')
MIRROR_URLS = set(MIRRORS.values())
SCRIPT_URLS = {url for path, url in MIRRORS.items() if path.endswith('.js')}
PREFIXES = (
    'Script-Hub-Org/Script-Hub/main/', 'chavyleung/scripts/master/box/',
    'sub-store-org/Sub-Store/master/config/', 'sub-store-org/Sub-Store/release/',
)


def allowed(url):
    u = urlparse(url)
    if u.scheme != 'https' or u.query or u.fragment:
        return False
    if url in MIRROR_URLS:
        return (u.netloc == 'raw.githubusercontent.com' and '..' not in u.path
                and u.path[1:].startswith(PREFIXES))
    return url in RULE_URLS or url.startswith(
        'https://raw.githubusercontent.com/VirgilClyne/GetSomeFries/main/')


def download(url):
    if not allowed(url):
        raise ValueError('Unexpected source')
    with urlopen(Request(url), timeout=35) as res:
        if res.status != 200 or not allowed(res.url):
            raise ValueError(url)
        data = res.read(2_000_001)
    if not data.strip() or len(data) > 2_000_000:
        raise ValueError(url)
    text = data.decode('utf-8-sig').strip()
    if text.startswith('<') or (url.endswith('.lpx') and '[Rule]' not in text):
        raise ValueError('Invalid response: '+url)
    if url in SCRIPT_URLS:
        if len(data) < 1000 or 'function' not in text:
            raise ValueError('Unexpected JavaScript response: '+url)
        return data
    if url in MONITOR.values() and (len(data) < 1000 or
            ('[Host]' if url.endswith('.plugin') else 'IP-ASN,') not in text):
        raise ValueError('Unexpected DNS/ASN format: '+url)
    return data


def collect():
    def read(url):
        delays = (3, 8, 16, 32)
        for attempt in range(len(delays) + 1):
            try:
                data = download(url)
                break
            except (OSError, ValueError) as exc:
                if attempt == len(delays):
                    raise RuntimeError(f'Download failed: {url}') from exc
                print(f'Retrying {url} in {delays[attempt]}s: {exc}', flush=True)
                time.sleep(delays[attempt])
        print('OK', url, len(data), flush=True)
        record = {'sha256': hashlib.sha256(data).hexdigest(), 'bytes': len(data)}
        return url, record, data.decode('utf-8-sig') if url in TARGETS or url in MIRROR_URLS else None

    records, texts = {}, {}
    with ThreadPoolExecutor(max_workers=2) as pool:
        for url, record, text in pool.map(read, sorted(set(TARGETS) | set(MONITOR.values()) | MIRROR_URLS)):
            records[url] = record
            if text is not None:
                texts[url] = text
    return records, texts
