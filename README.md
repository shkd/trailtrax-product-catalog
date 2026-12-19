# Trailtrax Product Catalog

商品カタログ（補給定番テンプレート）をアプリが取り込むための公開レポジトリです。

- 商品データの更新は PR ベースで行い、アプリ上で「商品カタログを更新」から明示的に反映します。
- 新版は `catalog/v2/manifest.json`、旧ロガーは `catalog/v1/products.json` を使用します。

## v2 の公開

1. `python3 -m pip install jsonschema` を実行し、`catalog/v2/products.json` の版と内容を更新します。既存の UUID と旧名称は保持します。
2. メーカー表示またはパッケージの栄養成分表示を確認し、出典と確認日を記入します。範囲表示のみの栄養素は単一値に変換しません。
3. `python3 scripts/validate_catalog.py --release` でバージョン別ファイルと manifest を生成します。既存の版は上書きできません。
4. 旧ロガーにも更新を配る場合は `python3 scripts/export_v1.py` と `python3 scripts/validate_catalog.py --update-v1-manifest` を順に実行します。
5. 差分と PFC 換算差の注記をレビューし、PR の検証を通します。データは CC0-1.0 です。商標や参照先の写真には適用されません。

## 旧ロガーのデータ形式

- `category` は `meal / trailFood / water / electrolyte / emergency / other`
- `unit` は `piece / serving / pack / milliliter`
- `status` は `active` または `discontinued`
- 実在商品にはメーカー公式ページの `sourceUrl` を必須とします。
- `imageUrl` は任意です。権利と継続利用を確認できる HTTPS 画像だけを指定します。
- `productName` と `flavor` は表示名を `ブランド / 製品 / フレーバー` に分ける任意項目です。
- `name` は取り込み済み商品との照合に使うため、表示項目の追加時も変更しません。
- 推測値や未確認の商品は登録しません。
- アプリは自動更新せず、利用者が更新操作を行ったときだけ端末キャッシュを置き換えます。

## 開発時チェック

```bash
env PYTHONUNBUFFERED=1 python scripts/validate_catalog.py
```
