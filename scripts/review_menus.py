"""Compare both reviewed menus. The only automated data write is Clam Counter's status."""
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
import sys

import watch as donairs

ROOT = Path(__file__).resolve().parents[1]
CLAMS = ROOT / 'merged/clamcounter'
sys.path.append(str(CLAMS / 'scripts'))
import watch_sources as clams


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def validate_menus():
    shops = donairs.SHOPS
    baseline = read(donairs.BASELINE)
    if (set(baseline) != set(donairs.SOURCES) or
            any(not re.fullmatch('[a-f0-9]{64}', value) for value in baseline.values())):
        raise ValueError('Donair source list and reviewed fingerprints disagree')
    for shop in shops:
        if not {shop['menu'], shop['contact']} <= set(donairs.SOURCES.values()):
            raise ValueError('Unmonitored branch menu or contact page: ' + shop['id'])
    status = read(ROOT / 'web/data/status.json')
    if (status['verified'] != min(s['checked'] for s in shops)
            or status['count'] != len(shops) or len({s['id'] for s in shops}) != len(shops)):
        raise ValueError('Check the branch count and the oldest manual review')
    configs = clams.validate_config(read(CLAMS / 'config/sources.json'))['sources']
    restaurants = read(CLAMS / 'web/data/catalogue.json')['restaurants']
    if {s['id'] for s in configs} != {s['source_id'] for s in restaurants}:
        raise ValueError('Clam source coverage differs from the restaurant catalogue')
    baseline = read(CLAMS / 'config/source-fingerprints.json')['sources']
    reviewed = {r['source_id']: r['reviewed_at'] for r in restaurants}
    if {key: item['reviewed_at'] for key, item in baseline.items()} != reviewed:
        raise ValueError('Clam fingerprints and manual restaurant reviews disagree')
    return configs


def state(items):
    flags = {item['status'] for item in items}
    if not flags or flags - {'ok', 'needs_review', 'error'}:
        raise ValueError('Missing or invalid menu check')
    return 'error' if 'error' in flags else 'needs_review' if 'needs_review' in flags else 'ok'


def validate_status(configs, previous, status, code, stamp):
    """Block publication on malformed reports, not handled per-resource failures."""
    sources = status['sources']
    expected = {s['id']: {r['id']: r['url'] for r in s['resources']} for s in configs}
    if (status['schema_version'] != 1 or len(sources) != len(expected)
            or status['source_count'] != len(expected) or {s['id'] for s in sources} != set(expected)):
        raise ValueError('Incomplete clam source coverage')
    baseline = read(CLAMS / 'config/source-fingerprints.json')['sources']
    if status['reviewed_at'] != min(item['reviewed_at'] for item in baseline.values()):
        raise ValueError('Incorrect oldest manual clam review')
    for source in sources:
        if source['reviewed_at'] != baseline[source['id']]['reviewed_at']:
            raise ValueError('Changed manual review date for ' + source['id'])
        resources = source['resources']
        urls = expected[source['id']]
        if (len(resources) != len(urls) or {r['id']: r['url'] for r in resources} != urls
                or source['status'] != state(resources)):
            raise ValueError('Incomplete resource coverage for ' + source['id'])
        for entry in (source, *resources):
            if entry['attempted_at'] != stamp or (entry['status'] != 'error' and entry['checked_at'] != stamp):
                raise ValueError('Stale source reading')
    failed = state(sources) == 'error'
    if (code != int(failed) or status['status'] != state(sources) or status['attempted_at'] != stamp
            or status['checked_at'] != (previous['checked_at'] if failed else stamp)):
        raise ValueError('Monitor outcome and status disagree')


def review_queue(status, actual, errors):
    """Emit only configured names and links. Never publish fetched text in an issue."""
    reference = read(donairs.BASELINE)
    if set(actual) | set(errors) != set(donairs.SOURCES) or set(actual) & set(errors):
        raise ValueError('Incomplete donair source coverage')
    queue = []
    for key, url in donairs.SOURCES.items():
        if key not in errors and actual[key] == reference[key]:
            continue
        places = ', '.join(s['id'] for s in donairs.SHOPS if url in (s['menu'], s['contact']))
        reason = 'read failed' if key in errors else 'source changed'
        queue.append(f'- [ ] Donairs · [{key}]({url}) · {reason} · check {places}')
    # Preserve the existing donair alert on a changed fingerprint as well as
    # both monitors' failure signals when a source cannot be checked.
    failed = bool(queue) or status['status'] == 'error'
    for shop in status['sources']:
        for resource in shop['resources']:
            if resource['status'] == 'ok':
                continue
            reason = 'read failed' if resource['status'] == 'error' else 'source changed'
            queue.append(f"- [ ] Clams · {shop['name']} (`{shop['id']}`) · "
                         f"[{resource['id']}]({resource['url']}) · {reason}")
    return queue, failed


def main():
    configs = validate_menus()
    if sys.argv[1:] == ['--validate']:
        print(f'Validated {len(donairs.SOURCES)} donair resources and {len(configs)} clam restaurants.')
        return
    if sys.argv[1:]:
        raise SystemExit('Use --validate for an offline check, or no options for both live comparisons.')
    path = CLAMS / 'web/data/status.json'
    before, previous = path.stat(), read(path)
    stamp = datetime.now(timezone.utc).isoformat(timespec='seconds').replace('+00:00', 'Z')
    status, code = clams.watch(CLAMS, now=stamp)
    after = path.stat()
    if (before.st_ino, before.st_mtime_ns) == (after.st_ino, after.st_mtime_ns) or read(path) != status:
        raise ValueError('This run did not write the reported clam status')
    validate_status(configs, previous, status, code, stamp)
    actual, errors = donairs.observations(donairs.SOURCES)
    queue, failed = review_queue(status, actual, errors)
    lines = [f"Checked {len(donairs.SOURCES)} donair resources and "
             f"{sum(len(s['resources']) for s in configs)} clam resources at {stamp}.",
             "Prices and review dates still reflect manual checks. Inspect each listed menu, portion, "
             "counter address and opening time before updating the relevant fingerprint.", "",
             *queue]
    if not queue:
        lines.append('No source changes or failures detected.')
    report = '\n'.join(lines) + '\n'
    print(report)
    if os.getenv('GITHUB_OUTPUT'):
        directory = Path(os.environ['RUNNER_TEMP']) / 'menu-review'
        directory.mkdir(exist_ok=True)
        (directory / 'menu-review.md').write_text(report)
        (directory / 'status.json').write_bytes(path.read_bytes())
        with open(os.environ['GITHUB_STEP_SUMMARY'], 'a') as summary:
            summary.write(report)
        with open(os.environ['GITHUB_OUTPUT'], 'a') as out:
            print('review_needed=' + str(bool(queue)).lower(), file=out)
            print('source_failed=' + str(failed).lower(), file=out)


if __name__ == '__main__':
    main()
