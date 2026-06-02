# Linux Kernel Life Tree

🌳 Linux Kernel の Git 履歴を「巨大な生命体（樹）の成長」として可視化する、YouTube Shorts 向け Canvas 2D アニメーション。

🌳 A Canvas 2D animation for YouTube Shorts that visualizes the Linux Kernel's Git history as the growth of a giant living tree.

## 概要 / Overview

- **幹 = mainline**、**枝 = branch**、**幹への吸収 = merge**、**光粒 = commit**、**外周から飛来する粒子 = contributor**、**年輪 = release**。
- 時間は画面下（1991・根）から上（現在・樹冠）へ流れ、2005年の Git 採用で成長が加速する。
- 技術解説ではなく、「世界中の開発者が30年以上育て続けた共同制作物」を ASMR 的に感じさせる映像体験。

| Git element | Visual |
|---|---|
| mainline | trunk |
| branch | branch |
| merge | absorption into trunk |
| commit | glowing particle |
| contributor | energy flying in from the world rim |
| release | tree ring |

## 実行 / Run

```bash
docker compose up -d --build
# open http://localhost:8888/  (Claude Code = 8888)
```

縦長 9:16 / 1080x1920、背景は漆黒 `#000000`。Chrome 最新版で全画面表示して録画する。

## データ生成 / Build data

```bash
# blobless bare clone（約2GB, commit/tree メタのみ）
git clone --filter=blob:none --bare https://github.com/torvalds/linux.git ~/kernel-clone/linux.git
# 月次集計 JSON を生成
python3 scripts/build_kernel_data.py ~/kernel-clone/linux.git
```

## 構成 / Structure

- `src/index.html` — 本体（Canvas 2D、全演出ロジック）
- `src/data/kernel-history.json` — **実 git 集計**（月次 commits/merges/contributors・release タグ）
- `src/data/reach.json` — デバイス到達数（Android / TOP500, 外部出典）
- `scripts/build_kernel_data.py` — 前処理スクリプト
- `doc/architecture.md` — アーキテクチャ・データフロー・**データの素性**

## データについて / About the data

表示数値は **torvalds/linux の実 git 履歴**（2005-04〜2026-05, mailmap 名寄せ）の集計:
**1,446,335 commit / 109,357 merge / 38,512 人 / 109 release タグ**。
幹の太さ＝累積開発者、枝の本数＝月次 merge の縮尺、光粒＝commit のサンプリング。
1991〜2005 は git 以前のため「根」の象徴表現。最後の到達数（Android 30億台・TOP500 100%）は外部出典。
詳細は `doc/architecture.md` の「データの素性」を参照。

## ライセンス / License

Visualization code: for demonstration / educational video use.
