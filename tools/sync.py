"""Merge selected public Loon rule facts. Never execute upstream code."""
import argparse
import quixotic
import re
from pathlib import Path
import json

from mirrors import render, digest
from check_rules import BASE, ROOT, main as check
from upstream import MIRRORS, SOURCES, SETTINGS, collect

MARK = "# 以下为上游同步内容，个人规则请编辑 custom/ 下的同名文件。"
DOMAIN = re.compile(r"(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,63}")


def parse(text, url, output):
    if re.search(r"<(?:!doctype|html|body)\b", text, re.I):
        raise ValueError("HTML: " + url)
    result = set()
    for line in text.splitlines():
        fields = [x.strip() for x in line.split("//")[0].split("#")[0].split(",")]
        if len(fields) != 2 or fields[0] not in ("DOMAIN", "DOMAIN-SUFFIX"):
            continue
        kind, value = fields[0], fields[1].lower()
        if not DOMAIN.fullmatch(value) or len(value) > 253:
            continue
        if output == "plugins/Block_HTTPDNS.lpx" and kind != "DOMAIN":
            continue
        action = ",REJECT" if output.endswith(".lpx") else ""
        result.add(f"{kind},{value}{action}")
    return result


def generate(fetch):
    updates = {}
    for path, sources in SOURCES.items():
        name = Path(path).name
        if Path(path).parts not in (('rules', name), ('plugins', name)):
            raise ValueError(path)
        original = (ROOT/path).read_text(encoding="utf-8")
        manual = (ROOT/'custom'/path).read_text(encoding="utf-8")
        previous = original.partition(quixotic.MARK)[0].partition(MARK)[2]
        exclusions = (ROOT/'custom/exclude'/f'{name}.txt').read_text(encoding='utf8')
        excluded = {s.strip().lower() for s in exclusions.splitlines()
                    if s.strip() and not s.lstrip().startswith('#')}
        entries = set()
        for url, minimum in sources:
            selected = parse(fetch(url), url, path)
            print(url, len(selected), flush=True)
            if len(selected) < minimum:
                raise ValueError("Too few eligible rules: " + url)
            entries.update(selected)
        fixed = {line.split(",")[1] for line in manual.splitlines()
                 if line.startswith(("DOMAIN,", "DOMAIN-SUFFIX,", "IP-ASN,"))}
        suffixes = {line.split(",")[1] for line in manual.splitlines()
                    if line.startswith("DOMAIN-SUFFIX,")}
        added = []
        # Never broaden a manual or excluded host into an upstream suffix.
        protected = fixed | excluded
        for rule in sorted(entries, key=lambda r: (r.count("."), r)):
            kind, value, *_ = rule.split(",")
            if value in fixed | excluded or any(value.endswith("."+s) for s in suffixes):
                continue
            if kind == "DOMAIN-SUFFIX":
                if any(host.endswith("." + value) for host in protected):
                    continue
                suffixes.add(value)
            added.append(rule)
        old = set(previous.strip().splitlines())
        if len(old) >= 5 and len(added) < len(old)*(1-SETTINGS['max_drop_percent']/100):
            raise ValueError("Generated rules dropped by over 30%: " + path)
        print(path, "+", len(set(added)-old), "-", len(old-set(added)))
        updates[path] = manual.rstrip()+"\n"
        if added:
            updates[path] += "\n"+MARK+"\n"+"\n".join(sorted(added))+"\n"
    return updates


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true", help="write after all checks pass")
    args = parser.parse_args()
    records, texts = collect()
    updates = generate(texts.__getitem__)
    with quixotic.download() as archive:
        quixotic.merge(archive, updates, records)
    snapshots = render(MIRRORS, texts, BASE)
    updates.update(snapshots)
    for path, text in snapshots.items():
        records[MIRRORS[path]]['published_sha256'] = digest(text)
    check(updates, preview_enabled=False)
    lock = 'sources/versions.json'
    previous = json.loads((ROOT/lock).read_text(encoding='utf8')) if (ROOT/lock).exists() else {}
    for url, version in records.items():
        if previous.get(url) != version:
            print('Upstream changed:', url)
    updates[lock] = json.dumps(records, indent=2, sort_keys=True)+'\n'
    for path, content in updates.items():
        if args.write:
            (ROOT/path).parent.mkdir(parents=True, exist_ok=True)
            (ROOT/path).write_text(content, encoding="utf-8", newline="\n")
