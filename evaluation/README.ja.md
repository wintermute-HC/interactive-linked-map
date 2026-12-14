# 評価:試験の出力とスクリプト

© 2026 Hiroshi Chitose + Interscale Inc. All rights reserved

[English](README.md)

このフォルダには、Interactive Linked Map の論文の評価(第8節)の材料を収める。外部の言語モデルが試験で返した6つの出力と、それを数え、誤りを入れて試し、公開したファイルを点検するスクリプトである。どれも架空の練習用論文『小さな中庭の朝の光』(`sample/`)だけを使う。未発表の論文は含まない。

## 試験の出力(`trials/`)

外部のモデルは、OpenAI の ChatGPT、モデル GPT-6.2 Astra、設定「高」である。モデルには、AI への指示書と日本語の練習用の原稿(`sample/manuscript.ja.txt`)だけを渡した。ファイルは、モデルが返した答えそのままで、手を加えていない。

| ファイル | 回 | 日付(日本時間) | 当時の指示書 |
|---|---|---|---|
| `run1_model_output_20261206.txt` | 1 | 2026年12月6日 | 地図のデータだけを求めた版(答えは文字の地図のデータ) |
| `run2_linked_map_20261206.html` | 2 | 2026年12月6日 | 地図のファイル。「関係を見直す」の手順の前 |
| `run3_linked_map_20261206.html` | 3 | 2026年12月6日 | 「関係を見直す」を加えた版 |
| `run4_linked_map_20261206.html` | 4 | 2026年12月6日 | 隣り合う文の規則を加えた版 |
| `run5_linked_map_20261207.html` | 5 | 2026年12月7日 | 関係を2種類にした版(v1.1.0) |
| `run6_linked_map_20261214.html` | 6 | 2026年12月14日 | v1.2.1(12月14日の追記を含む) |

`scripts/recount_trials_20261214.py` で数えた結果:

| 回 | 単位 | 関係(述べられた関係+構成による関係) | 引用 | 文献 | 照合した項目 | 線のない単位 | 線が1本の単位 |
|---|---|---|---|---|---|---|---|
| 1 | 19 | 13(13+0) | 37 | 3 | 40 | 2 | 10 |
| 2 | 19 | 16(16+0) | 40 | 3 | 43 | 2 | 8 |
| 3 | 19 | 18(18+0) | 43 | 3 | 46 | 1 | 6 |
| 4 | 19 | 20(20+0) | 46 | 3 | 49 | 0 | 6 |
| 5 | 18 | 20(17+3) | 48 | 3 | 51 | 0 | 6 |
| 6 | 19 | 21(18+3) | 48 | 3 | 51 | 0 | 6 |

どの回でも、モデルは照合の記録を書いていない。2回目について、導入の手引きは線が1本の単位を9つと記録しているが、返ってきたファイルを数えると8つである。6回目の地図を v1.2.1 の組み立ての道具で照合すると、原稿の3行目の2文がどの単位にも入っておらず、赤が2件になる。

## スクリプト(`scripts/`)

Python 3.10 以降と、Python 用の Playwright が要る(`pip install playwright` のあと、`python3 -m playwright install chromium`)。スクリプトは Chromium を動かす。入っている Google Chrome を使うときは、環境変数 `CHROME` にその場所を入れる。リポジトリの一番上の階層で実行する。

| スクリプト | 何をするか | 実行のしかた |
|---|---|---|
| `recount_trials_20261214.py` | 6つの試験の出力を数える | `python3 evaluation/scripts/recount_trials_20261214.py evaluation/trials` |
| `run_builder_20261214.py` | 原稿と地図のデータの組について、組み立ての道具の照合を画面なしで動かし、赤・黄・緑を書き出す | `python3 evaluation/scripts/run_builder_20261214.py builder/builder.html "sample/manuscript.ja.txt::sample/map_data.ja.json::ja"` |
| `faults_20261214.py` | 練習用データに誤りを1つずつ入れた17種類を作り、組み立ての道具がそれぞれを想定どおりに判定するかを確かめる | `python3 evaluation/scripts/faults_20261214.py . builder/builder.html /tmp/faults` |
| `faults_v1.2.0_20261214.py` | 最初の8種類を、リリース v1.2.0(タグ v1.2.0、コミット 3ef6558)の組み立ての道具で試す | `mkdir -p /tmp/v1.2.0 && git archive v1.2.0 \| tar -x -C /tmp/v1.2.0` のあと `python3 evaluation/scripts/faults_v1.2.0_20261214.py /tmp/v1.2.0 /tmp/v1.2.0/builder/builder.html /tmp/faults_v120` |
| `check_release_20261214.py` | リリースの 2D.html と 3D.html を開き、ページのエラーの有無、すべての引用が原稿にあるか、すべての文がどれかの単位に入っているかを確かめる | `Interactive_Linked_Map_v1.2.0.zip` をフォルダに展開し、`python3 evaluation/scripts/check_release_20261214.py <フォルダ> sample/manuscript.ja.txt analysis` |

2026年12月14日の結果:コミット 43a94ad の組み立ての道具で、17種類すべてが想定どおり。v1.2.0 の組み立ての道具で、8種類すべてが赤。v1.2.0 で公開した2つのファイルは、どちらもページのエラーなく開き、24の単位、36本の線、3つの読解のつながりを持つ。99の引用はすべて原稿に見つかり、27文のうちどの単位にも入っていない文はない。
