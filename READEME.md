\# 🎬 映画レコメンデーションシステム

&nbsp;

AI開発応用 2025 - 課題3: レコメンデーションアルゴリズムを使って推薦技術を学ぼう

&nbsp;

\## 📝 概要

&nbsp;

協調フィルタリング（アイテムベース）を使用した映画レコメンデーションWebアプリケーションです。

&nbsp;

ユーザーが好きな映画を選択すると、類似した映画を推薦します。

&nbsp;

\## 🎯 主な機能

&nbsp;

\- ✅ 好きな映画を最大3つ選択可能

&nbsp;

\- ✅ 選択された映画に基づいてオススメ映画トップ5を表示

&nbsp;

\- ✅ 映画未選択時は総合ランキング（評価数・評価値が高い映画）を表示

&nbsp;

\- ✅ レスポンシブデザイン対応

&nbsp;

\## 🛠️ 技術スタック

&nbsp;

\- \*\*バックエンド\*\*: Python 3.13, Flask

&nbsp;

\- \*\*フロントエンド\*\*: HTML5, CSS3, JavaScript

&nbsp;

\- \*\*データ処理\*\*: Pandas, NumPy

&nbsp;

\- \*\*機械学習\*\*: scikit-learn (Cosine Similarity)

&nbsp;

\- \*\*データセット\*\*: MovieLens 100K

&nbsp;

\## 📂 プロジェクト構成

&nbsp;

movie-recommend/

&nbsp;

├── app.py # Flaskアプリケーション

&nbsp;

├── requirements.txt # 依存パッケージ

&nbsp;

├── README.md # このファイル

&nbsp;

├── .gitignore # Git除外設定

&nbsp;

├── data/

&nbsp;

│ ├── movies\_100k.csv # 映画データ（1682件）

&nbsp;

│ └── ratings\_100k.csv # 評価データ（100000件）

&nbsp;

├── static/

&nbsp;

│ ├── style.css # スタイルシート

&nbsp;

│ └── script.js # JavaScript

&nbsp;

└── templates/

&nbsp;

└── index.html # HTMLテンプレート

&nbsp;

\## 🚀 セットアップ手順

&nbsp;

\### 1. リポジトリをクローン

&nbsp;

```bash

&nbsp;

git clone https://github.com/FumiyaSano238/movie-recommend.git

&nbsp;

cd movie-recommend

&nbsp;

2\. 仮想環境の作成と有効化

&nbsp;

bash

&nbsp;

\# Windows

&nbsp;

python -m venv venv

&nbsp;

venv\\Scripts\\activate

&nbsp;

\# macOS/Linux

&nbsp;

python3 -m venv venv

&nbsp;

source venv/bin/activate

&nbsp;

3\. 依存パッケージのインストール

&nbsp;

bash

&nbsp;

pip install -r requirements.txt

&nbsp;

4\. データファイルの配置

&nbsp;

data/ フォルダに以下のファイルを配置してください：

&nbsp;

movies\_100k.csv (映画データ)

&nbsp;

ratings\_100k.csv (評価データ)

&nbsp;

5\. アプリケーションの起動

&nbsp;

bash

&nbsp;

python app.py

&nbsp;

ブラウザで http://localhost:5000 にアクセスしてください。

&nbsp;

🧠 レコメンデーションアルゴリズム

&nbsp;

アイテムベース協調フィルタリング

&nbsp;

ユーザー-映画の評価行列を作成

&nbsp;

943ユーザー × 1682映画のマトリックス

&nbsp;

コサイン類似度で映画間の類似度を計算

&nbsp;

類似度(映画A, 映画B) = cos(θ) = (A・B) / (||A|| × ||B||)

&nbsp;

選択された映画と類似度の高い映画を推薦

&nbsp;

類似度スコアの合計が高い順に上位5件を表示

&nbsp;

総合ランキング（未選択時）

&nbsp;

評価数と評価値を考慮した加重スコアで算出：

&nbsp;

加重スコア = 平均評価 × log(評価数 + 1)

&nbsp;

📊 システム全体図

&nbsp;

┌─────────────┐ ┌─────────────┐ ┌─────────────┐

&nbsp;

│ フロントエンド │ ←→ │ バックエンド │ ←→ │ CSVデータ │

&nbsp;

│ HTML/CSS/JS │ │ Python/Flask│ │ 映画・評価 │

&nbsp;

└─────────────┘ └─────────────┘ └─────────────┘

