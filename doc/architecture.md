# Linux Kernel Life Tree — アーキテクチャ

Linux Kernel の **実 Git 履歴**を「巨大な生命体（樹）の成長」として可視化する、YouTube Shorts 向け Canvas 2D アニメーション。

## 1. ディレクトリ構成

```text
linux-kernel-life-tree/
├── PROMPT.md / README.md / CONVERSATION.md
├── Dockerfile / docker-compose.yml / nginx.conf / .gitignore
├── scripts/
│   └── build_kernel_data.py    # 実 git clone → 月次集計 JSON 生成
├── doc/
│   └── architecture.md         # 本ファイル
└── src/
    ├── index.html              # 本体（Canvas 2D・全演出）
    ├── summary.html            # 補助/確認用
    ├── narration-script.json   # ナレーション（/narration で生成）
    └── data/
        ├── kernel-history.json # 実 git 由来（月次・release）
        └── reach.json          # デバイス到達数（外部出典）
```

## 2. 使用ライブラリ一覧

| 種別 | 名称 | 用途 |
|------|------|------|
| 描画 | Canvas 2D API (ブラウザ標準) | 幹・枝・光粒・年輪・ECG |
| 配信 | nginx:alpine | 静的配信 |
| 実行基盤 | Docker / docker-compose | ポート **8888**（Claude Code） |
| 前処理 | Python 3 標準ライブラリ + `git` | git 履歴の月次集計 |

外部 JS フレームワーク・CDN は不使用（録画安定性・オフライン動作のため）。

## 3. データパイプライン（実データ）

```mermaid
flowchart LR
    Clone["torvalds/linux\n(blobless bare clone)"] -->|git log --use-mailmap| Build["build_kernel_data.py"]
    Build -->|月次集計 + tags| KH["kernel-history.json"]
    Ext["外部出典\nGoogle I/O / TOP500"] -->|手作業・出典付き| RJ["reach.json"]
    KH --> App["index.html (Canvas 2D)"]
    RJ --> App
```

- 取得元: `git clone --filter=blob:none --bare https://github.com/torvalds/linux.git`（ファイル中身は落とさず commit/tree メタのみ、約2GB）。
- `build_kernel_data.py` が `git log --use-mailmap` を1パスで集計し、**2005-04〜2026-05** にフィルタ（著者時計の壊れたコミットを除外）。
- 再実行可能: `python3 scripts/build_kernel_data.py [path-to-linux.git]`。

## 4. コンテナレベルのデータフロー

```mermaid
flowchart LR
    Browser["Chrome (録画)"] -->|GET /| Nginx["nginx:alpine\nport 8888"]
    Nginx -->|index.html| Browser
    Browser -->|GET /data/*.json| Nginx
    Nginx -->|kernel-history / reach| Browser
    Browser -->|Canvas 2D| Screen["1080x1920 生命樹アニメ"]
```

## 5. モジュールレベルのデータフロー

```mermaid
flowchart TD
    KH["kernel-history.json\nmonths[] / releases[]"] --> Build["build()"]
    Build --> Trunk["幹: 太さ=累積contributor"]
    Build --> Branch["branches[] 4色bucket\n本数=月次merge÷45"]
    Build --> Era["era注釈(2008/2013/2020)"]

    Clock["rAF  t = elapsed % 36s"] --> TL["frontAt(t)\n成長フロント(月index 0..253)"]
    TL --> Frame["frame() 描画"]
    Trunk --> Frame
    Branch --> Frame
    KH --> Frame
    RJ["reach.json"] --> Frame

    Frame --> R1["drawTrunk / drawBranches（直線・batch発光）"]
    Frame --> R2["particles 光粒/血流/contributor"]
    Frame --> R3["rings 年輪 + drawVersionTags（幹横にv3.0…v7.0）"]
    Frame --> R4["ECG 月間コミット脈動"]
    Frame --> R5["HUD / hook / intro / era / reach / CTA"]
```

## 6. 実データ → 表現のマッピング

「**数値は実データ、絵はスケール/サンプリング**」の原則。

| 実データ（正確） | 表現 |
|---|---|
| 累積 contributor（0→38,512） | **幹の太さ**（7→89px, 単調肥大）＋ HUD 実数 |
| 累積 commit（0→1,446,335） | HUD 実数 ＋ 光粒の放出レート |
| **月次 commit 密度** | **幹の色 = 緑(低)→黄→赤(高)**（最大月9,259で正規化）＋ ECG 波形の高さ |
| 月次 merge（中央値467） | **レーン型 git graph**：feature枝（計約307本）が幹から曲線でpeel off → 自分の**平行な縦レーン**を走り（commitドット付き）→ 曲線で幹へmerge。レーンは実 git のようにスロット再利用で割当て。**12色パレットを枝ごとに循環**（バージョン非依存） |
| 月次 active contributor | 外周から飛来する contributor 粒子のレート |
| release タグ（実日付） | 年輪リング ＋ 幹横のバージョンタグ（major: v3.0/4.0/5.0/6.0/7.0） |

- 枝の分岐月は実 merge 数に比例（縮尺）、**マージまでの月数（枝の長さ）は合成値**（hotfix=短/feature=長）。各枝はマージ月で幹へ吸収され、吸収時に光が散る。

## 7. タイムライン（1ループ = 39秒）・カメラ構成

**最初から全体を見せず、ズームインして成長フロント（カオス）を追い続け、最後に引いて全体像**を見せる。

```mermaid
gantt
    dateFormat s
    axisFormat %Ss
    section 構成
    フック(誕生closeup+巨大テロップ)      :0, 3s
    イントロ(commit=光粒…/世界の核)       :3, 3s
    成長・カメラ追従(2005-04→2026-05)     :0, 25s
    ズームアウト→全体像公開               :25, 4s
    到達(世界を動かす:30億台/TOP500)      :30, 4s
    CTA(次はどのOSS?/最新v7.0)           :34, 5s
```

- 縦軸は **2005-04〜2026-05 を254ヶ月で等間隔分割**。フロント（front）が 0→253 を線形に上昇。
- **カメラ（`computeCamera`）**: ズーム≈2.3で前線を追従。
    - 序盤は **根元を画面下(0.80H)に固定**し木が上へ伸びる（`ty=max(基準下端固定, 前線を上端維持)`）。
    - 木が画面を超えると **前線を上端(0.16H)に保ちながら上へスクロール**＝カオスを追う。
    - 25.5〜29秒で **z→1・ty→0 に補間してズームアウト**し、根から樹冠までの**全体像**を公開。
- バージョンタグは `cam` でスクリーン座標に投影し、ズーム中も幹に追従。
- 到達フェーズで Android アクティブ端末 30億台＋／スパコン TOP500 100% を提示（reach.json）。

## 8. データの素性（重要）

### git 由来（kernel-history.json）— 実データ

| 値 | 実測 |
|---|---|
| 総コミット | 1,446,335 |
| 総マージ | 109,357（7.6%） |
| ユニーク開発者（mailmap名寄せ） | 38,512 |
| 対象期間 | 2005-04〜2026-05（254ヶ月） |
| release タグ | 109（v2.6.12〜v7.0、実日付） |

- 月次の commits/merges/active/cumulative はすべて実 git ログ集計（mailmap 適用）。
- **1991〜2005 は git に存在しない**（git import は 2005-04-16）ため「根」として象徴表現。
- **枝の本数・形状、光粒・粒子の数は実 merge/commit 数からの“縮尺・サンプリング”**であり、130万コミットの実 DAG トポロジそのものではない。

### 外部出典（reach.json）— git 非由来

| 指標 | 値 | 出典 |
|---|---|---|
| Android アクティブ端末 | 10億(2014)→20億(2017)→30億(2021) | Google I/O 発表 |
| スパコン TOP500 Linux 率 | 2017年以降 100% | top500.org |

- 「世界の総 Linux 搭載台数」の権威ある時系列は存在しないため、Android（=Linux カーネル）と TOP500 を錨にする。組込み/IoT は断定しない。
- Android / Cloud / AI 時代は「時代の変化」演出に留め、Linux Kernel 増加の**直接因果は断定しない**。

出典 URL は `reach.json` の `meta.sources` に格納。
