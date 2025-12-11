# 映画レコメンデーションシステム

Flask（Python）とHTML/CSS/JavaScriptで構築した映画レコメンデーションシステムです。

## 📋 目次
- [採用したレコメンデーションアルゴリズム](#採用したレコメンデーションアルゴリズム)
- [処理ロジックの詳細](#処理ロジックの詳細)
- [起動手順](#起動手順)
- [プロジェクト構成](#プロジェクト構成)

---

## 🎯 採用したレコメンデーションアルゴリズム

### 1. 選択時：協調フィルタリング（アイテムベース）

**アルゴリズム名：Item-Based Collaborative Filtering**

**選定理由：**
- ユーザーが選択した映画と**類似性の高い映画**を推薦することで、ユーザーの好みに合った映画を提案できる
- アイテム間の類似度は事前計算できるため、リアルタイムでのレスポンスが高速
- ユーザーの選択パターンから傾向を学習するため、精度が高い
- MovieLensデータセットのような評価データが豊富な環境で効果的

**具体的な仕組み：**
1. 全ユーザーの評価データから「ユーザー×映画」の行列を作成
2. コサイン類似度を使用して、映画間の類似度を計算
3. 選択された3つの映画それぞれについて、類似度の高い映画を抽出
4. 類似度スコアを累積して、最もスコアが高い5つの映画を推薦

**数式：**
```
類似度(A, B) = cos(θ) = (A・B) / (||A|| × ||B||)
```

---

### 2. 未選択時：総合評価ランキング

**アルゴリズム名：Weighted Rating System**

**選定理由：**
- ユーザーの好みが不明な場合、**一般的に評価が高い映画**を提案することで、満足度を高められる
- 単純な平均評価だけでなく、評価数も考慮することで、信頼性の高いレコメンドが可能
- コールドスタート問題（新規ユーザー）への対応として最適

**具体的な仕組み：**
1. 各映画の平均評価と評価数を集計
2. 評価数が10件未満の映画は除外（信頼性確保）
3. 重み付けスコア = 平均評価 × log(評価数 + 1) で計算
4. スコアの高い順に上位5つを推薦

**重み付けの意図：**
- 高評価でも評価数が少ない映画は過大評価されないようにする
- 対数を使用することで、評価数の影響を適度に抑える

---

## 🔄 処理ロジックの詳細

### ボタン押下からオススメ映画表示までの流れ

#### 1. **フロントエンド：ユーザーの映画選択**
```javascript
// index.html
- ユーザーが映画カードをクリック
- selectedMovies配列に映画情報を追加/削除
- 視覚的にフィードバック（カードの色変更）
```

#### 2. **APIリクエスト送信**
```javascript
// 「オススメ映画を表示」ボタン押下時
document.getElementById('recommendBtn').addEventListener('click', async () => {
    // 選択された映画のIDだけを抽出
    const selectedIds = selectedMovies.map(m => m.movieId);
    
    // バックエンドにPOSTリクエスト
    const response = await fetch('/api/recommend', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ selected_movies: selectedIds })
    });
});
```

**送信データの例：**
```json
{
  "selected_movies": [1, 50, 296]
}
```

#### 3. **バックエンド：レコメンデーション処理**

##### 3-1. 選択された映画情報の受け取り
```python
# app.py
@app.route('/api/recommend', methods=['POST'])
def api_recommend():
    data = request.json
    selected_ids = data.get('selected_movies', [])
```

##### 3-2. 分岐処理
```python
if len(selected_ids) == 0:
    # 未選択時の処理
    recommendations = get_top_rated_movies(n=5)
else:
    # 選択時の処理
    recommendations = get_collaborative_recommendations(selected_ids, n=5)
```

##### 3-3-A. 選択時の処理（協調フィルタリング）

**重要ポイント：3つの好きな映画の情報をどう扱ったか**

```python
def get_collaborative_recommendations(selected_movie_ids, n=5):
    similarity_scores = {}
    
    # 選択された映画ごとに処理
    for movie_id in selected_movie_ids:
        # この映画と類似している映画のスコアを取得
        similar_movies = similarity_df[movie_id].sort_values(ascending=False)
        
        for sim_movie_id, score in similar_movies.items():
            # 選択された映画自体は除外
            if sim_movie_id not in selected_movie_ids:
                # 類似度スコアを累積加算★これが重要★
                if sim_movie_id not in similarity_scores:
                    similarity_scores[sim_movie_id] = 0
                similarity_scores[sim_movie_id] += score
    
    # スコアの高い順にソート
    recommended_movie_ids = sorted(
        similarity_scores.items(),
        key=lambda x: x[1],
        reverse=True
    )[:n]
```

**★3つの映画情報の扱い方（重要）★**
1. 選択された映画A、B、Cそれぞれについて、類似映画を取得
2. 各候補映画について、A、B、Cとの類似度スコアを**累積加算**
3. これにより「3つの選択映画すべてと似ている映画」が高スコアになる
4. ユーザーの好みの「共通要素」を捉えたレコメンドが可能

**例：**
```
選択: 映画A, B, C

候補映画X: Aとの類似度0.8 + Bとの類似度0.7 + Cとの類似度0.6 = 2.1
候補映画Y: Aとの類似度0.9 + Bとの類似度0.2 + Cとの類似度0.3 = 1.4

→ 映画Xの方が全体的にバランスよく似ているため推薦される
```

##### 3-3-B. 未選択時の処理（総合評価）

```python
def get_top_rated_movies(n=5):
    # 各映画の平均評価と評価数を計算
    movie_stats = ratings_df.groupby('movieId').agg({
        'rating': ['mean', 'count']
    })
    
    # 評価数が10件以上の映画のみ
    movie_stats = movie_stats[movie_stats['rating_count'] >= 10]
    
    # 重み付けスコア = 平均評価 × log(評価数)
    movie_stats['score'] = movie_stats['avg_rating'] * np.log1p(movie_stats['rating_count'])
    
    # 上位5件を返す
    return movie_stats.nlargest(n, 'score')
```

#### 4. **レスポンス返却**
```python
return jsonify({
    'algorithm': algorithm,  # 使用したアルゴリズム名
    'recommendations': recommendations,  # 推薦映画リスト
    'selected_count': len(selected_ids)  # 選択された映画数
})
```

**レスポンスデータの例（選択時）：**
```json
{
  "algorithm": "協調フィルタリング（アイテムベース）",
  "recommendations": [
    {
      "movieId": 318,
      "title": "Shawshank Redemption, The (1994)",
      "genres": "Crime|Drama",
      "similarity_score": 2.456
    },
    ...
  ],
  "selected_count": 3
}
```

#### 5. **フロントエンド：結果表示**
```javascript
// 結果をセッションストレージに保存
sessionStorage.setItem('recommendResult', JSON.stringify(result));
sessionStorage.setItem('selectedMovies', JSON.stringify(selectedMovies));

// recommend.htmlに遷移
window.location.href = '/recommend';
```

#### 6. **結果画面でのレンダリング**
```javascript
// recommend.html
const resultData = JSON.parse(sessionStorage.getItem('recommendResult'));

// 動的にHTMLを生成して表示
displayResults(resultData, selectedMovies);
```

---

## 🚀 起動手順

### 前提条件
- Python 3.8以上がインストールされていること
- `movies_100k.csv`と`ratings_100k.csv`がプロジェクトルートにあること

### 1. 仮想環境の作成（推奨）
```bash
# Windowsの場合
python -m venv venv
venv\Scripts\activate

# macOS/Linuxの場合
python3 -m venv venv
source venv/bin/activate
```

### 2. 必要なパッケージのインストール
```bash
pip install -r requirements.txt
```

### 3. アプリケーションの起動
```bash
python app.py
```

### 4. ブラウザでアクセス
```
http://127.0.0.1:5000/
```

### 5. 終了方法
- ターミナルで `Ctrl + C` を押す
- 仮想環境を終了する場合は `deactivate` を実行

---

## 📁 プロジェクト構成

```
movie-recommendation-system/
│
├── app.py                      # Flaskアプリケーション（バックエンド）
├── requirements.txt            # 必要なPythonパッケージ
├── movies_100k.csv            # 映画データ（配布ファイル）
├── ratings_100k.csv           # 評価データ（配布ファイル）
│
├── templates/                  # HTMLテンプレート
│   ├── index.html             # 映画選択画面
│   └── recommend.html         # レコメンド結果画面
│
└── static/                     # 静的ファイル
    └── style.css              # スタイルシート
```

---

## 🛠 使用技術

### バックエンド
- **Flask** 3.0.0：Webフレームワーク
- **pandas** 2.1.4：データ処理
- **numpy** 1.26.2：数値計算
- **scikit-learn** 1.3.2：類似度計算（コサイン類似度）

### フロントエンド
- **HTML5**：マークアップ
- **CSS3**：スタイリング
- **JavaScript (ES6+)**：インタラクション、API通信

---

## 📊 データフロー図

```
[ユーザー] 
    ↓ 映画選択
[index.html] 
    ↓ POST /api/recommend {selected_movies: [1, 50, 296]}
[app.py] 
    ↓ 
[協調フィルタリング / 総合評価ランキング]
    ↓
[類似度計算 / 評価集計]
    ↓
[JSON レスポンス]
    ↓
[recommend.html] 
    ↓
[ユーザーにオススメ表示]
```

---

## 💡 工夫した点

1. **UIの使いやすさ**
   - 選択した映画が視覚的にわかりやすい
   - 検索機能で目的の映画を素早く見つけられる
   - レスポンシブデザインでスマホでも利用可能

2. **アルゴリズムの精度**
   - 複数の選択映画から共通の好みを抽出
   - 評価数が少ない映画を除外して信頼性向上
   - 重み付けスコアで公平な評価

3. **パフォーマンス**
   - 類似度行列を事前計算
   - セッションストレージで画面遷移を高速化

---

## 📝 ライセンス
This project is created for educational purposes.

---

## 👤 作成者
[あなたの名前]

GitHubリポジトリ: [URLを記載]
