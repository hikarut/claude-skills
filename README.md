# claude-skills

Claude Code で使う自作スキル集。

### スキル一覧

| スキル | 概要 |
|---|---|
| [ponchi-e](ponchi-e/SKILL.md) | 戦略コンサルが作成したような洗練されたポンチ絵を 16:9 の画像（PNG）で作成する |
| [image-creator](image-creator/SKILL.md) | スライドの一部に貼る図（グラフ・構成図・イラスト）を、内容に合ったサイズの PNG で作る。色はテーマカラー1色で、あとから変えられる |
| [biz-research](biz-research/SKILL.md) | 企業・業界のビジネスモデル図、組織図（企業のみ）、KPIツリー、直近のニュースを調べ、ポンチ絵と HTML レポートにまとめる |
| [pptx-export](pptx-export/SKILL.md) | スライドの画像を、見た目に忠実で編集しやすいパワポ（.pptx）に作り直す（Mac では Keynote も可） |
| [x-post](x-post/SKILL.md) | テーマの参考記事（または貼った URL の記事）を読み、過去の投稿と同じ言い回しで X の投稿文を作る（280ウェイト以内） |

### セットアップ

```bash
git clone git@github.com:hikarut/claude-skills.git ~/github/claude-skills
ln -s ~/github/claude-skills/ponchi-e ~/.claude/skills/ponchi-e
ln -s ~/github/claude-skills/image-creator ~/.claude/skills/image-creator
ln -s ~/github/claude-skills/biz-research ~/.claude/skills/biz-research
ln -s ~/github/claude-skills/x-post ~/.claude/skills/x-post
ln -s ~/github/claude-skills/pptx-export ~/.claude/skills/pptx-export
pip install playwright && playwright install chromium
pip install python-pptx pillow   # pptx-export で使う
```

`~/.claude/skills/` にシンボリックリンクを置くので、リポジトリ側でスキルを修正すると Claude Code にもそのまま反映される。最新版への更新は `git pull` で行う。

# ponchi-e

戦略コンサルタントが時間をかけて作ったような、洗練されたポンチ絵（1枚で概念や全体像を伝える図解スライド）を、16:9 の PNG 画像として作成するスキル。1枚に1つの図を大きく置き、余白とコントラストで伝える。

「スライドを作って」「ポンチ絵にして」「1枚にまとめて」と頼むか、`/ponchi-e` で呼び出す。

### スライドの構成
1. **スライドタイトル**：左寄せの大きな太字。章ラベルは付けない
2. **キーメッセージ**：そのページの結論を1〜2行の文で書く（太字にしない）
3. **コンテンツ**：内容に合った図を1つ置く（お手本の放射図・流れ図・レベル図・タイムライン・比較表・事例カード・3つの理由・目標と施策・詳細ロードマップ・短期・中長期のプランは仕上がりの目安で、形はこれらに限らない）
4. **フッター**：右下にコピーライト（ページ番号は付けない）、数値を載せた場合は左下に出所

### デザインの特徴
- メインカラー（既定は `#3b5af4`）は主役だけに使い、それ以外はチャコール・グレー・メインカラーの淡色で描いて強弱をつける
- 主役の図は1つに絞り、各要素の短い説明や下段の補足（データ・活用シーン・効果・成果物など）で具体性を出す
- 余白を活かし、主要な説明は16〜18px、補足は14〜15pxで大きさに差をつける
- [Lucide](https://lucide.dev/icons) のアイコンをグレーの細線で使い、必要なときだけ [unDraw](https://undraw.co/illustrations) のイラストをメインカラーに色を変えて添える
- 情報の詰め込み、グラデーション、影、絵文字など、野暮ったく見える表現は使わない

### ファイル構成
```
ponchi-e/
├── SKILL.md              # 構成・パターン・デザインルール・手順
├── theme.css             # メインカラーの指定（ここだけ変えれば色が変わる）
├── templates/base.html   # スライドの雛形と部品の CSS（1280×720）
├── examples/             # 仕上がりの目安となるお手本（HTML と完成画像。画像だけのものもある）
│   ├── hub.*             #   放射図
│   ├── flow.*            #   流れ図
│   ├── levels.*          #   レベル図
│   ├── phases.*          #   タイムライン
│   ├── compare.*         #   比較表
│   ├── cases.*           #   事例カード
│   └── reasons.*         #   3つの理由
├── references/           # 資料で使う図解・グラフ24選（向いている内容・描き方と、見た目の画像）
│   ├── charts.md
│   └── charts_1〜3.*     #   見本の画像と、その元の HTML（SVG）
└── scripts/
    ├── render.py         # HTML を PNG（2560×1440）に書き出す
    └── undraw.py         # unDraw イラストの検索・取得と色の置き換え（recolor で保存済みの SVG も置き換え）
```

### 必要な環境
- Python 3 と Playwright（Chromium）
- curl（unDraw からのイラスト取得に使用）
- インターネット接続（Lucide のアイコンを CDN から読み込む）
- 日本語フォント：ヒラギノ角ゴシック（macOS 標準）

### メインカラーの変え方
- **依頼ごとに変える**：「メインカラーは #0a7d5a で」のように頼む。出力先にコピーされた `theme.css` だけが書き換わり、スキル本体はそのまま
- **既定の色を変える**：`ponchi-e/theme.css` の `--main` を書き換える。淡い面や強調用の濃い色は、メインカラーから自動で作られる

# image-creator

スライドの一部に貼る1枚の図を、PNG 画像で作るスキル。単純なグラフ・図形・イラストから、要素・階層・関係を1枚で見せる構成図（全体像・ビジネスモデル・施策の体系・業務の流れなど）まで、コンサルの資料にそのまま入る図を目指す。スライドのタイトルやキーメッセージは入れない（スライド全体を作るときは ponchi-e を使う）。

「〇〇を図にして」「スライドに貼る画像を作って」と頼むか、`/image-creator` で呼び出す。

### 特徴
- **決まった型に当てはめない**：要素の関係から骨格（層の対応・積み上げ・ビジネスモデル図・ハブ＆スポーク・工程の列・ビフォー→アフター・ロジックツリー・マトリクス・グラフ＋注釈など）を選び、組み合わせて組む。24種の図解・グラフは参考で、そのどれかにする必要はない
- **部品を組み合わせる**：帯・カード・ノード・区切り線つきの並び・立体の箱（層の積み上げ・階段）・[Lucide](https://lucide.dev/icons) のアイコン・グラフ（SVG）・[unDraw](https://undraw.co/illustrations) のイラストを使う。要素どうしをつなぐ線は、要素の位置から自動で描く（配置を変えても追従する）
- **サイズは内容と貼る場所に合わせる**：1280×720 のスライドに実寸で貼る大きさで作る（横長 1200×560、横帯 1200×300、16:9 の 800×450、正方形 560×560 など。自由な比率も可）。書き出しは2倍の解像度
- **テーマカラー1色**（既定は `#3b5af4`）とその濃淡、グレー・白だけで描く。主役の要素だけを塗り、それ以外は淡色・白・グレーにして強弱をつける。文字を意味なく丸で囲まず、文字の羅列にしない（形で見せ、説明は横のカードに分ける）
- **濃い背景モード**：地をテーマカラーの濃色に切り替えられる（`--dark`）。背景の透明化もできる（`--transparent`）
- **書き出し時の自動チェック**：小さい文字（14px 未満）、文字の重なり、はみ出し、図のまわりの大きな空き、色を直接書いた SVG、線の相手が見つからない、アイコン・画像の読み込みの失敗を警告する

### ファイル構成
```
image-creator/
├── SKILL.md              # 手順・構成図の組み立て方・デザインのルール・部品・サイズ
├── theme.css             # テーマカラーの指定（ここだけ変えれば色が変わる）
├── templates/base.html   # キャンバスと部品の CSS、つなぐ線を描く仕組み
├── examples/             # 構成図のお手本（HTML と完成画像）
│   ├── layers.*          #   目的の柱と仕組みの層の対応（layers_dark.png は濃い背景モード）
│   ├── business_model.*  #   ビジネスモデル図
│   └── stack_3d.*        #   立体の層の積み上げと説明のカード
├── references/           # 図解・グラフ24種（向いている内容・描き方と、見本の画像・元の SVG）
│   ├── charts.md
│   └── charts_1〜3.*
├── assets/il_*.svg       # unDraw に接続できないときの予備のイラスト
└── scripts/
    ├── render.py         # HTML の図を PNG に書き出し、仕上がりをチェックする
    └── undraw.py         # unDraw イラストの検索・取得
```

### 必要な環境
- Python 3 と Playwright（Chromium）
- curl（unDraw からのイラスト取得に使用）
- インターネット接続（Lucide のアイコンを CDN から読み込む）
- 日本語フォント：ヒラギノ角ゴシック（macOS 標準）

### テーマカラーの変え方
- **依頼ごとに変える**：「テーマカラーは #12a37f で」のように頼む。出力先にコピーされた `theme.css` だけが書き換わり、スキル本体はそのまま
- **HTML を変えずに試す**：`render.py figure.html figure.png --color "#12a37f"`
- **既定の色を変える**：`image-creator/theme.css` の `--main` を書き換える。淡い色・濃い色、線、イラストの色もテーマカラーから自動で作られる

# biz-research

指定した企業や業界のビジネスモデルを調査し、次の項目をポンチ絵（PNG）にして、1つの HTML レポート（`report.html`）にまとめるスキル。

- **ビジネスモデル図**：[図解総研のビズグラム](https://note.com/bizgram/n/n5bde4d5402d1)のルール（3×3のマス目、主体・矢印・補足、モノ・情報・カネ・行為・包含の5種類の矢印）で描く
- **組織図**：企業の場合のみ。ガバナンス・経営陣・事業部門・主な子会社の体制を、担当事業や人数とあわせて描く
- **KPIツリー**：売上（業界なら市場規模）を頂点に、具体的な数値付きでできるだけ深く分解する。推計値は計算式をレポートに書く
- **直近のニュース**：直近3か月を中心に、日付・出所・示唆を付けてまとめる

「〇〇社のビジネスモデルを調べて」「〇〇業界を調査して」と頼むか、`/biz-research` で呼び出す。ポンチ絵は ponchi-e スキルで作る（ponchi-e がなければ、図をレポートの中に HTML で直接描く）。

### ファイル構成
```
biz-research/
├── SKILL.md               # 調査の進め方・図のルール・レポートの構成・手順
├── templates/report.html  # まとめの HTML レポートの雛形
└── examples/              # 仕上がりの目安となるお手本（ponchi-e の base.html に入れて使う HTML と完成画像）
    ├── bizgram.*          #   ビジネスモデル図（ビズグラム）
    └── kpi-tree.*         #   KPIツリー
```

# pptx-export

スライドの画像（PNG・JPG）を、図形・文字・線を1つずつ置いた編集できるパワポ（.pptx）に作り直すスキル。Mac では Keynote（.key）でも出力できる。画像をそのまま貼るのではなく、文字や色を直接直せるファイルにする。

- **出力の形式**：既定はパワポ。Mac で「Keynote で」と指定すれば Keynote にする
- **ponchi-e の画像**：同じフォルダにある HTML を描画して、位置・色・文字・改行位置をそのまま読み取る
- **それ以外の画像**：画像に目盛りを重ねて位置と大きさを読み、色を取り、アイコンや写真は切り出して置く
- **画像がない場合**：ponchi-e があれば、内容からポンチ絵を作ってから書き出す
- **確認**：書き出したファイルを画像にし、元の画像と並べて見比べて直す

「この画像をパワポにして」「Keynote にして」「ポンチ絵をパワポで作って」と頼むか、`/pptx-export` で呼び出す。

### ファイル構成
```
pptx-export/
├── SKILL.md                  # 進め方・編集しやすくするルール・スライドの定義（JSON）の書き方・手順
└── scripts/
    ├── build.py              # スライドの定義（JSON）からパワポを作り、必要なら Keynote に変換する
    ├── measure.py            # ponchi-e の HTML を描画して、スライドの定義の下書きを作る
    ├── inspect_image.py      # 画像に目盛りを重ねる・色を取る・部分を切り出す
    └── preview.py            # 書き出したファイルを画像にし、元の画像と並べた比較画像を作る
```

### 必要な環境
- Python 3、python-pptx、Pillow
- ponchi-e の HTML から読み取るときは Playwright（Chromium）
- Keynote への変換と確認用の書き出しは Mac の Keynote（Windows での確認は PowerPoint）。初回は、ターミナルから Keynote を操作する許可を求められることがある

# x-post

テーマを指定すると、参考記事を探して中身を読み、過去の自分の投稿と同じ言い回しで X の投稿文を作るスキル。選んだ投稿文は、投稿を管理しているスプレッドシートの C 列に追加する。

- **過去の投稿を踏まえる**：過去の投稿と反応のデータから、言い回し・投稿の型・伸びる記事の種類を踏まえて書く
- **参考記事**：過去に伸びた出所や切り口に近い記事を探し、中身を読んでから書く。紹介済みの記事は除く
- **文字数**：X の 280ウェイト（半角1・全角2・URL 23）以内で、目安は 230〜280。`scripts/count.py` で数える
- **スプレッドシートへの追加**：選んだ投稿文を、Google Sheets API で C 列の次の空き行に追加する

「〇〇でXの投稿文を考えて」と頼むか、`/x-post` で呼び出す。記事の URL を貼ると、その記事を読んで投稿文を作る。

### ファイル構成
```
x-post/
├── SKILL.md                 # 手順・文字数の制限・出力の形・データの更新
├── references/style.md      # 過去の投稿の分析（言い回し・投稿の型・反応の傾向・お手本）
├── data/posts.csv           # 過去の投稿と反応（git には入れない）
├── config.example.json      # スプレッドシートの設定の雛形（config.json にコピーして使う。config.json は git に入れない）
└── scripts/
    ├── count.py             # 投稿文のウェイトを数える
    ├── append_sheet.py      # 投稿文をスプレッドシートの C 列に追加する
    └── update_posts.py      # 過去の投稿データを、スプレッドシートから作り直す
```

### 過去の投稿データの更新
`data/posts.csv` は git に入れていないので、次を実行して作る。スプレッドシートの「ツイートリスト_」で始まるシートをすべて Google Sheets API で読み、毎回作り直す（下の「スプレッドシートの設定」が必要）。
```bash
python3 ~/.claude/skills/x-post/scripts/update_posts.py
```

### スプレッドシートの設定（追加・データの更新に使う）
1. Google Cloud でプロジェクトを作り、Google Sheets API を有効にする
2. サービスアカウントを作り、鍵（JSON）を作成して `~/.config/x-post/service_account.json` に保存する
3. スプレッドシートを、サービスアカウントのメールアドレス（`〜@〜.iam.gserviceaccount.com`）に「編集者」として共有する
4. `config.example.json` を `config.json` にコピーし、スプレッドシートの ID と追加先のシートの gid を書く
5. ライブラリを入れる：`pip install google-auth requests`
6. 書き込まずに確認する：`echo test | python3 ~/.claude/skills/x-post/scripts/append_sheet.py --dry-run`
