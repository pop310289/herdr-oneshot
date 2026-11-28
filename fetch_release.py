#!/usr/bin/env python3
"""fetch_release.py [VERSION]: download the official herdr Linux binaries and license of a release into vendor/,
record their official SHA-256 (from the GitHub release metadata) in vendor/assets.txt, and verify each download.
Uses the GitHub REST API without a token. Then run make_installer.py (after setting VERSION there)."""
import hashlib
import json
import os
import sys
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
API = 'https://api.github.com/repos/herdrdev/herdr'


def get(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'herdr-oneshot-fetch', 'Accept': 'application/vnd.github+json'})
    with urllib.request.urlopen(req, timeout=120) as r:
        return r.read()


def main(argv):
    tag = 'v' + argv[0].lstrip('v') if argv else None
    rel = json.loads(get('%s/releases/%s' % (API, 'tags/' + tag if tag else 'latest')))
    out = os.path.join(HERE, 'vendor')
    os.makedirs(out, exist_ok=True)
    lines = []
    for a in sorted(rel['assets'], key=lambda a: a['name']):
        if not a['name'].startswith('herdr-linux-'):
            continue
        digest = a.get('digest') or ''
        if not digest.startswith('sha256:'):
            sys.exit('fetch_release: the release does not record a sha256 for %s; refusing' % a['name'])
        data = get(a['browser_download_url'])
        got = hashlib.sha256(data).hexdigest()
        if got != digest.split(':', 1)[1]:
            sys.exit('fetch_release: %s sha256 %s does not match the release (%s)' % (a['name'], got, digest))
        open(os.path.join(out, a['name']), 'wb').write(data)
        lines.append('%s %s %s' % (a['name'], digest, a['browser_download_url']))
        print('ok', a['name'], got)
    lic = json.loads(get('%s/contents/LICENSE?ref=%s' % (API, rel['tag_name'])))
    import base64
    open(os.path.join(out, 'LICENSE.herdr'), 'wb').write(base64.b64decode(lic['content']))
    open(os.path.join(out, 'assets.txt'), 'w', encoding='utf-8').write('\n'.join(lines) + '\n')
    print('release', rel['tag_name'], '->', out)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
