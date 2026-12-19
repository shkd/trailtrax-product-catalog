import hashlib
import json
import sys
import uuid
from pathlib import Path
from urllib.parse import urlparse

from jsonschema import Draft202012Validator, FormatChecker


def check(condition, reason):
    if not condition:
        raise SystemExit(reason)


def legacy_name(item):
    return item.get('legacyName') or ' '.join(filter(None, (
        item['brand'], item['productName'], item.get('flavor'))))


def verify(base, legacy):
    folder = base / 'catalog/v2'
    data = (folder / 'products.json').read_bytes()
    catalog = json.loads(data)
    schema = json.loads((base / 'schema/product-catalog-v2.schema.json').read_text())
    Draft202012Validator(schema, format_checker=FormatChecker()).validate(catalog)
    identities = {}
    codes = set()
    items = catalog['products']
    for item in items:
        key = item['id']
        ident = str(uuid.UUID(item['uuid']))
        check(key not in identities and ident not in identities.values(), '重複した商品 ' + key)
        identities[key] = ident
        source = item['source']
        host = urlparse(source['url']).hostname
        allowed = {'www.morinaga.co.jp', 'www.otsuka.co.jp', 'www.ajinomoto.co.jp', 'mag-on.net'}
        if source['kind'] == 'label':
            allowed.add('cloudinary.images-iherb.com')
        check(host in allowed, 'メーカーまたは包装表示の出典を確認してください ' + key)
        for code in item.get('gtin', []):
            check(code not in codes, 'JAN 重複 ' + code)
            codes.add(code)
            check(sum(int(c) * (3 if i % 2 else 1) for i, c in enumerate(reversed(code))) % 10 == 0,
                  'JAN 検査数字 ' + code)
        n = item['nutritionPerServing']
        if all(k in n for k in ('proteinG', 'fatG', 'carbsG')):
            estimate = 4 * (n['proteinG'] + n['carbsG']) + 9 * n['fatG']
            if abs(estimate - n['kcal']) > n['kcal'] * .15:
                print('PFC換算差', key)
                check(item.get('notes'), '表示値との差について注記してください')
    index = {p['id']: p for p in items}
    for old in legacy['products']:
        check(legacy_name(index[old['id']]) == old['name'], '旧名称を保持してください')
    version = catalog['version']
    release = folder / 'releases' / (version + '.json')
    for path in release.parent.glob('*.json'):
        for old in json.loads(path.read_bytes())['products']:
            check(identities.get(old['id']) == str(uuid.UUID(old['uuid'])), '公開済みID変更 ' + old['id'])
    manifest = {k: catalog[k] for k in ('version', 'schemaVersion', 'updatedAt')}
    manifest.update(path=str(release.relative_to(base)), bytes=len(data),
                    sha256=hashlib.sha256(data).hexdigest(), productCount=len(items))
    path = folder / 'manifest.json'
    if '--release' in sys.argv:
        if not release.exists():
            release.write_bytes(data)
        check(release.read_bytes() == data, '公開済みの版は変更できません')
        path.write_text(json.dumps(manifest, indent=2) + '\n')
    check(release.read_bytes() == data and json.loads(path.read_bytes()) == manifest, '公開版とmanifestを更新してください')
    print('v2', version, len(items), manifest['sha256'])
