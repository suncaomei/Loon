"""Merge selected public Loon rule facts. Never execute upstream code."""
import argparse
import re
from pathlib import Path
import json

from check_rules import ROOT, main as check
from upstream import SOURCES, SETTINGS, collect

MARK = "# 以下为上游同步内容，个人规则请编辑 custom/ 下的同名文件。"
DOMAIN = re.compile(r"(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,63}")


def parse(text, url, output):
    if re.search(r"<(?:!doctype|html|body)\b", text, re.I):
        raise ValueError("HTML: " + url)
    plugin = url.endswith(".lpx")
    active = not plugin
    result = set()
    for line in text.splitlines():
        line = line.split("//")[0].split("#")[0].strip()
        if line.startswith("["):
            active = plugin and line.lower() == "[rule]"
        if not active or not line:
            continue
        fields = [x.strip() for x in line.split(",")]
        if len(fields) < 2:
            continue
        kind, value, *opts = fields
        value = value.lower()
        if kind == "IP-ASN" and output == "rules/Telegram.lsr":
            if opts == ["no-resolve"] and re.fullmatch("[1-9][0-9]{0,9}", value):
                result.add(f"IP-ASN,{value},no-resolve")
            continue
        if not DOMAIN.fullmatch(value) or len(value) > 253:
            continue
        if output.endswith(".lpx"):
            if kind != "DOMAIN" or opts != (["REJECT"] if plugin else []):
                continue
            if "HTTPDNS" in output and "httpdns" not in value:
                continue
            if "Ads" in output and not re.search(r"^(?:ads?|adtrack|adservice|adserver|adlog|adapi|adx)[.-]", value):
                continue
            result.add(f"DOMAIN,{value},REJECT")
        elif not opts and kind in ("DOMAIN", "DOMAIN-SUFFIX"):
            result.add(f"{kind},{value}")
    return result


def generate(fetch):
    updates = {}
    for path, sources in SOURCES.items():
        name = Path(path).name
        if Path(path).parts not in (('rules', name), ('plugins', name)):
            raise ValueError(path)
        original = (ROOT/path).read_text(encoding="utf-8")
        manual = (ROOT/'custom'/path).read_text(encoding="utf-8")
        previous = original.partition(MARK)[2]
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
        for rule in sorted(entries, key=lambda r: (r.count("."), r)):
            kind, value, *_ = rule.split(",")
            if value in fixed | excluded or any(value.endswith("."+s) for s in suffixes):
                continue
            if kind == "DOMAIN-SUFFIX":
                suffixes.add(value)
            added.append(rule)
        old = set(previous.strip().splitlines())
        if len(old) >= 5 and len(added) < len(old)*(1-SETTINGS['max_drop_percent']/100):
            raise ValueError("Generated rules dropped by over 30%: " + path)
        print(path, "+", len(set(added)-old), "-", len(old-set(added)))
        updates[path] = manual.rstrip()+"\n"
        if added:
            updates[path] += "\n"+MARK+"\n"+"\n".join(sorted(added))+"\n"
    check(updates, preview_enabled=False)
    return updates


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true", help="write after all checks pass")
    args = parser.parse_args()
    records, texts = collect()
    updates = generate(texts.__getitem__)
    lock = 'sources/versions.json'
    previous = json.loads((ROOT/lock).read_text(encoding='utf8')) if (ROOT/lock).exists() else {}
    for url, version in records.items():
        if previous.get(url) != version:
            print('Upstream changed:', url)
    updates[lock] = json.dumps(records, indent=2, sort_keys=True)+'\n'
    for path, content in updates.items():
        if args.write:
            (ROOT/path).write_text(content, encoding="utf-8", newline="\n")
