from flask import Flask, render_template, request, jsonify
import pandas as pd
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity

app = Flask(__name__)

# グローバル変数でデータを保持
movies_df = None
ratings_df = None
user_item_matrix = None
item_similarity = None

def load_data():
    """CSVファイルからデータを読み込む"""
    global movies_df, ratings_df, user_item_matrix, item_similarity
    
    # 映画データの読み込み（パイプ区切り）
    movies_raw = pd.read_csv('movies_100k.csv', sep='|', encoding='latin-1')
    
    # ジャンル列を結合して整形
    genre_columns = ['Action', 'Adventure', 'Animation', "Children's", 'Comedy', 
                     'Crime', 'Documentary', 'Drama', 'Fantasy', 'Film-Noir', 
                     'Horror', 'Musical', 'Myster', 'Romance', 'Sci-Fi', 
                     'Thriller', 'War', 'Western']
    
    def get_genres(row):
        genres = [col for col in genre_columns if col in row.index and row[col] == 1]
        return '|'.join(genres) if genres else 'Unknown'
    
    movies_df = pd.DataFrame({
        'movieId': movies_raw['movie_id'],
        'title': movies_raw['movie_title'],
        'genres': movies_raw.apply(get_genres, axis=1)
    })
    
    # 評価データの読み込み（カンマ区切り、ヘッダーあり）
    ratings_df = pd.read_csv('ratings_100k.csv', encoding='utf-8')
    
    # ユーザー-アイテム行列の作成
    user_item_matrix = ratings_df.pivot_table(
        index='userId',
        columns='movieId', 
        values='rating'
    ).fillna(0)
    
    # アイテム間の類似度行列を計算（コサイン類似度）
    item_similarity = cosine_similarity(user_item_matrix.T)
    item_similarity_df = pd.DataFrame(
        item_similarity,
        index=user_item_matrix.columns,
        columns=user_item_matrix.columns
    )
    
    return item_similarity_df

def get_top_rated_movies(n=5):
    """
    未選択時：評価値が高い映画を返す
    平均評価×評価数の重み付けでランキング
    """
    # 各映画の平均評価と評価数を計算
    movie_stats = ratings_df.groupby('movieId').agg({
        'rating': ['mean', 'count']
    }).reset_index()
    movie_stats.columns = ['movieId', 'avg_rating', 'rating_count']
    
    # 評価数が少ない映画を除外（最低10件以上の評価）
    movie_stats = movie_stats[movie_stats['rating_count'] >= 10]
    
    # 重み付けスコア = 平均評価 × log(評価数)
    movie_stats['score'] = movie_stats['avg_rating'] * np.log1p(movie_stats['rating_count'])
    
    # スコア順にソート
    top_movies = movie_stats.nlargest(n, 'score')
    
    # 映画情報を結合
    result = top_movies.merge(movies_df, on='movieId')[['movieId', 'title', 'genres', 'avg_rating', 'rating_count']]
    
    return result.to_dict('records')

def get_collaborative_recommendations(selected_movie_ids, n=5):
    """
    選択時：協調フィルタリング（アイテムベース）でレコメンド
    選択された映画と類似度が高い映画を推薦
    """
    similarity_df = load_data()
    
    # 選択された映画との類似度スコアを計算
    similarity_scores = {}
    
    for movie_id in selected_movie_ids:
        if movie_id in similarity_df.index:
            # この映画と類似している映画のスコアを取得
            similar_movies = similarity_df[movie_id].sort_values(ascending=False)
            
            for sim_movie_id, score in similar_movies.items():
                # 選択された映画自体は除外
                if sim_movie_id not in selected_movie_ids:
                    if sim_movie_id not in similarity_scores:
                        similarity_scores[sim_movie_id] = 0
                    # 類似度スコアを累積
                    similarity_scores[sim_movie_id] += score
    
    # スコアの高い順にソート
    recommended_movie_ids = sorted(
        similarity_scores.items(),
        key=lambda x: x[1],
        reverse=True
    )[:n]
    
    # 映画情報を取得
    recommended_movies = []
    for movie_id, score in recommended_movie_ids:
        movie_info = movies_df[movies_df['movieId'] == movie_id].iloc[0]
        recommended_movies.append({
            'movieId': int(movie_id),
            'title': movie_info['title'],
            'genres': movie_info['genres'],
            'similarity_score': float(score)
        })
    
    return recommended_movies

@app.route('/')
def index():
    """映画選択画面"""
    return render_template('index.html')

@app.route('/recommend')
def recommend():
    """レコメンデーション結果画面"""
    return render_template('recommend.html')

@app.route('/api/movies')
def get_movies():
    """映画一覧を取得するAPI"""
    movies_list = movies_df.to_dict('records')
    return jsonify(movies_list)

@app.route('/api/recommend', methods=['POST'])
def api_recommend():
    """レコメンデーションを実行するAPI"""
    data = request.json
    selected_ids = data.get('selected_movies', [])
    
    if len(selected_ids) == 0:
        # 未選択時：評価値が高い映画を返す
        recommendations = get_top_rated_movies(n=5)
        algorithm = "総合評価ランキング"
    else:
        # 選択時：協調フィルタリング
        recommendations = get_collaborative_recommendations(selected_ids, n=5)
        algorithm = "協調フィルタリング（アイテムベース）"
    
    return jsonify({
        'algorithm': algorithm,
        'recommendations': recommendations,
        'selected_count': len(selected_ids)
    })

if __name__ == '__main__':
    # データを読み込み
    print("データを読み込んでいます...")
    load_data()
    print("データ読み込み完了！")
    
    # Flaskアプリケーション起動
    app.run(debug=True, host='0.0.0.0', port=5000)