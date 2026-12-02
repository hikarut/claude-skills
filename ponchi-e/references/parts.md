# 部品の使い方（立体・つなぐ線・層の帯）

`templates/base.html` に入っている、構成図向けの部品の使い方。スライドでも図だけ（`references/figure.md`）でも使える。

## 立体（`.solid`）
正面の箱に、上面（明るい色）と右側面（暗い色）を自動で付けて、奥行きのある箱にする。色はメインカラーから作るので、`theme.css` の `--main` を変えても陰影はそのままついてくる。

```html
<div class="solid s3" style="--d:14px;height:88px;gap:18px;padding:0 26px">
  <span class="num" style="font-size:34px;opacity:.7">03</span><span class="sep"></span>
  <i class="icon" style="--i:url(https://unpkg.com/lucide-static@0.460.0/icons/sigma.svg)"></i>
  <span style="font-size:22px;font-weight:800">セマンティックレイヤー</span>
</div>
```

- 濃さは `.s1`（淡）〜`.s5`（濃）。`.s3` がメインカラーそのもの。`.gray` でグレー。
- `--d` で奥行き。上と右に `--d` の余白を自動で取るので、並べても重ならない。1枚の中では奥行きをそろえる。
- **縦に積む**と層の積み上げ（`examples/stack`）、**高さを変えて横に並べる**（親を `display:flex;align-items:flex-end`）と階段や立体の棒グラフになる。
- 濃さは意味に合わせて段階的に変える（土台ほど濃い、高い段ほど濃いなど）。主役の段を `.s3` にし、対応する説明のカードを `.card.main` にそろえる。
- 正面には**番号・アイコン・短い名前だけ**を置く。`.sep` は番号と名前の間の縦の区切り。説明は横のカードに分け、`.wire` でつなぐ。
- 立体を使うのは、積み上がり・高さ・土台など、**立体であることに意味があるとき**だけ。ただ箱を立体にするための飾りには使わない。
- 濃い背景（`.canvas.dark`）では、`.s4`・`.s5` が地に溶けやすいので、`.s1`〜`.s3` を使う。

### 段と説明のカードを線でつなぐ
立体の右側面のぶん、段を包む `div` に `id` を付け、そこから線を出す。線の高さは正面の中央にそろえる。
```html
<div id="l2"><div class="solid s3" style="--d:14px;height:88px">…</div></div>
<div id="c2" class="card main" style="margin-top:14px;height:88px">…</div>
<!-- from-at = (奥行き + 段の高さ/2) / (奥行き + 段の高さ) = (14 + 44) / 102 -->
<i class="wire" data-from="l2" data-to="c2" data-from-at="0.569" data-to-at="match" data-shape="straight"
   data-head="none" data-dot="both" data-tone="main" data-dot-tone="main" data-gap="10"></i>
```

## つなぐ線（`.wire`）
要素に `id` を付け、スライド（`.slide`）か図（`.canvas`）の中に `<i class="wire">` を置くと、読み込み時に要素の位置から線が描かれる。配置を変えても線が追従するので、座標を計算しなくてよい。`render.py` は、書き出す直前に線を描き直す。

```html
<i class="wire" data-from="goal1" data-to="layer1" data-head="none" data-dot="end"></i>        <!-- 右辺→左辺、直角に折れる線、端に丸 -->
<i class="wire" data-from="core" data-from-side="t" data-to="user" data-to-side="b" data-shape="straight" data-w="10" data-tone="light"></i>  <!-- 太い矢印 -->
<i class="wire" data-from="n1" data-to="hub" data-from-at="0.3" data-to-at="match" data-shape="straight" data-tone="main" data-label="月額 1,980円"></i>  <!-- ラベル付き、水平にそろえる -->
```

| 属性 | 意味 |
|---|---|
| `data-from-side` / `data-to-side` | `r` `l` `t` `b`（既定は右 → 左） |
| `data-from-at` / `data-to-at` | 辺のどこから出すか（0〜1、既定 0.5）。`match` で相手の端にそろえて、まっすぐにする |
| `data-shape` | `elbow`（直角に折れる・既定）`straight` `curve` |
| `data-tone` | `sub`（グレー・既定）`main` `light`（淡色）`fg`（文字色） |
| `data-w` | 太さ（既定 2。8 以上で太い矢印） |
| `data-head` | `end`（既定）`start` `both` `none` |
| `data-dot` / `data-dot-tone` | 端の丸（`start` `end` `both`）と、その色（既定 `fg`） |
| `data-gap` | 要素から離す距離（既定 4） |
| `data-label` | 線の中ほどに添える文字（`data-label-side="below"` で下に） |

- 線は直角か直線にし、交差させない。お金とサービスのように意味の違う線は色で分け、凡例を付ける（`examples/business_model`）。
- 結論につながる線だけ `main` にし、それ以外は `sub` か `light` にする。
- 要素どうしを左右に結ぶだけの短い矢印なら、今までどおり `.link` でもよい。`.wire` は、離れた要素・斜め・上下・ラベル付きの往復など、`.link` で描けない線に使う。

## 層の帯（`.tier`）と区切り線つきの並び（`.items`）
仕組みや領域の1段を淡色の帯で示す。帯の中に構成要素を区切り線つきで並べる。
```html
<div class="tier col">
  <div class="ph"><i class="icon" style="--i:url(https://unpkg.com/lucide-static@0.460.0/icons/server.svg)"></i>学習プラットフォーム</div>
  <div class="items" style="width:100%"><span>ブラウザでSQL実行</span><span>学習ログ分析</span><span>修了証</span></div>
</div>
```
- `.tier.main` で主役の帯（メインカラーの塗り）。1枚に1つまで。`.tier.col` で縦積み。
- 帯を上から下に積むと、上が利用者・価値、下が基盤の層になる（`examples/layers`）。

## そのほか
- `.card.main`：主役のカード（メインカラーの塗り）。説明のカードが並ぶ中で、主役の段や要素に対応する1枚だけに使う。
- `.chip.round`：線でつながる役割・関係者のノード（丸い形）。**線でつながっていない語句を丸で囲まない。** 見出しやラベルには使わない。
