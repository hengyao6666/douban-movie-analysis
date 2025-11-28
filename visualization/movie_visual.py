import json
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
from collections import Counter

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['SimHei']  # 黑体
plt.rcParams['axes.unicode_minus'] = False  # 解决负号显示问题

# 加载爬取的数据
with open('../crawler/movies_data.json', 'r', encoding='utf-8') as f:
    data = json.load(f)
df = pd.DataFrame(data)


# ========== 1. 电影类型分布柱状图 ==========
def plot_genre_distribution():
    # 拆分类型（一部电影可能有多个类型）
    genres = []
    for genre_str in df['类型'].dropna():
        genres.extend([g.strip() for g in genre_str.split('/')])
    genre_count = Counter(genres)

    # 取前10个热门类型
    top_genres = dict(genre_count.most_common(10))

    # 绘制柱状图
    plt.figure(figsize=(12, 6))
    bars = plt.bar(top_genres.keys(), top_genres.values(), color='#4CAF50')

    # 添加数值标签
    for bar in bars:
        height = bar.get_height()
        plt.text(bar.get_x() + bar.get_width() / 2., height + 1,
                 f'{int(height)}', ha='center', va='bottom', fontsize=10)

    plt.title('豆瓣Top250电影类型分布（前10）', fontsize=14, pad=20)
    plt.xlabel('电影类型', fontsize=12)
    plt.ylabel('电影数量', fontsize=12)
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.savefig('genre_distribution.png', dpi=300)
    plt.show()


# ========== 2. 电影评分区间分布柱状图 ==========
def plot_rating_distribution():
    # 划分评分区间
    bins = [8.0, 8.2, 8.4, 8.6, 8.8, 9.0, 9.2, 9.4]
    labels = ['8.0-8.2', '8.2-8.4', '8.4-8.6', '8.6-8.8', '8.8-9.0', '9.0-9.2', '9.2-9.4']
    df['评分区间'] = pd.cut(df['评分'], bins=bins, labels=labels, include_lowest=True)

    # 统计各区间数量
    rating_count = df['评分区间'].value_counts().sort_index()

    # 绘制柱状图
    plt.figure(figsize=(10, 6))
    bars = plt.bar(rating_count.index, rating_count.values, color='#2196F3')

    # 添加数值标签
    for bar in bars:
        height = bar.get_height()
        plt.text(bar.get_x() + bar.get_width() / 2., height + 1,
                 f'{int(height)}', ha='center', va='bottom', fontsize=10)

    plt.title('豆瓣Top250电影评分区间分布', fontsize=14, pad=20)
    plt.xlabel('评分区间', fontsize=12)
    plt.ylabel('电影数量', fontsize=12)
    plt.tight_layout()
    plt.savefig('rating_distribution.png', dpi=300)
    plt.show()


# ========== 3. 热门国家电影评分雷达图 ==========
def plot_country_rating_radar():
    # 提取主要制片国家（拆分多个国家）
    countries = []
    for country_str in df['制片国家地区'].dropna():
        countries.extend([c.strip() for c in country_str.split('/')])
    top_countries = [c[0] for c in Counter(countries).most_common(6)]  # 前6个国家

    # 计算每个国家的平均评分
    country_ratings = []
    for country in top_countries:
        # 筛选包含该国家的电影
        mask = df['制片国家地区'].str.contains(country, na=False)
        avg_rating = df[mask]['评分'].mean()
        country_ratings.append(round(avg_rating, 2))

    # 绘制雷达图
    angles = np.linspace(0, 2 * np.pi, len(top_countries), endpoint=False).tolist()
    country_ratings += country_ratings[:1]  # 闭合雷达图
    angles += angles[:1]

    plt.figure(figsize=(8, 8))
    ax = plt.subplot(111, polar=True)
    ax.plot(angles, country_ratings, 'o-', linewidth=2, color='#FF9800', label='平均评分')
    ax.fill(angles, country_ratings, alpha=0.25, color='#FF9800')

    # 设置标签
    ax.set_xticks(angles[:-1])
    ax.set_xticklabels(top_countries)
    ax.set_ylim(8.0, 9.0)
    ax.set_title('主要制片国家电影平均评分雷达图', fontsize=14, pad=30)
    ax.grid(True)

    # 添加数值标签
    for angle, rating, country in zip(angles[:-1], country_ratings[:-1], top_countries):
        ax.text(angle, rating + 0.05, f'{rating}', ha='center', va='center', fontsize=10)

    plt.legend(loc='upper right')
    plt.tight_layout()
    plt.savefig('country_rating_radar.png', dpi=300)
    plt.show()


if __name__ == "__main__":
    # 执行所有可视化
    plot_genre_distribution()
    plot_rating_distribution()
    plot_country_rating_radar()