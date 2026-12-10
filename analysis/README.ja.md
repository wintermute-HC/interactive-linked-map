# 2D・3D共通の文脈解析

Python 3.10以降と標準ライブラリで動作します。論述の読み取りを原稿の根拠と照合し、2D・3D共通の解析JSONを作ります。概念、文の割り当て、論述の解釈は、読解担当者が入力するか、AIの支援で作成して著者が確認します。スクリプトは根拠の照合と地図の組み立てを担当します。

## 架空論文で再現する

[v1.2.0の見本ZIP](https://github.com/wintermute-HC/interactive-linked-map/releases/download/v1.2.0/Interactive_Linked_Map_v1.2.0.zip) をダウンロードし、展開せずに `analysis/` フォルダに置きます。そのフォルダから次を実行します。

```sh
mkdir -p build
python3 step1_group_units_20261209.py --data example/sentence_units.json --concepts example/concepts.json --manuscript example/manuscript.txt --out build/concepts.json --sentences build/sentences.json
python3 step2_assign_sentences_20261209.py --data build/concepts.json --sentences build/sentences.json --assign example/assign.json --manuscript example/manuscript.txt --out build/source_map.json --context-input-out build/context_evidence.json --coverage-out build/coverage.json --read-out build/read.json --uncovered-out build/uncovered.json
python3 analyze_context_20261209.py --data build/source_map.json --evidence build/context_evidence.json --out build/context_map.json
python3 render_views.py --data build/context_map.json --templates Interactive_Linked_Map_v1.2.0.zip --out build/linked_map.zip
```

`build/linked_map.zip` を展開し、どちらかのHTMLをブラウザで開きます。見本は24の概念と36本の線を生成します。そのうち3件の論述のつながりは、順序・役割・根拠の原文行を共通JSONに記録します。

自分の原稿を使う場合は、`example/` の入力4ファイルを見本に、[解析手順と入力形式](analysis_steps_20261209.ja.md)を参照してください。生成HTMLには地図に含めた原文が埋め込まれます。原稿、割り当て、途中の根拠データ、生成物は公開範囲に応じて管理してください。任意の手順3は線を減らすため、削除候補を確認したうえで使います。
