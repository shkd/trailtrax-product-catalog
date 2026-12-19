"""Project v2 onto the logger format, preserving its legacy product names."""
from pathlib import Path
import json

base = Path(__file__).resolve().parent.parent / 'catalog'
catalog = json.loads((base / 'v2/products.json').read_bytes())
path = base / 'v1/products.json'
old = {item['id']: item for item in json.loads(path.read_bytes())['products']}
products = []
for item in catalog['products']:
    entry = old.get(item['id'], {})
    entry.update({key: item[key] for key in ('id', 'manufacturer', 'brand', 'productName',
                                             'category', 'recommendedQuantity', 'status')})
    if item.get('flavor'):
        entry['flavor'] = item['flavor']
    else:
        entry.pop('flavor', None)
    package = item['defaultUnit'] == 'package'
    factor = item['package']['servings'] if package else 1
    entry.update(name=item.get('legacyName') or ' '.join(filter(None, (item['brand'], item['productName'], item.get('flavor')))),
                 unit=entry.get('unit', 'pack' if package else 'piece'),
                 unitWeightGrams=item['package']['netGrams'] if package else item['serving']['grams'],
                 caloriesPerUnit=item['nutritionPerServing']['kcal'] * factor,
                 sourceUrl=item['source']['url'])
    products.append(entry)
output = dict(version=catalog['version'], updatedAt=catalog['updatedAt'], products=products)
path.write_text(json.dumps(output, ensure_ascii=False, indent=2) + '\n')
