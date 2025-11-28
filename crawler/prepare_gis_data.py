import json
from collections import Counter
import os

# ===================== 核心配置 =====================
# 原始爬虫数据路径（movies_data.json所在位置）
RAW_DATA_PATH = "movies_data.json"
# GIS数据输出路径（保存到gis-visual根目录）
GIS_DATA_OUTPUT_PATH = "../gis-visual/movie_gis_data.json"
# 国家/地区-经纬度映射表（覆盖主流国家，经纬度精准）
COUNTRY_COORDS = {
    '中国': {'lat': 35.8617, 'lng': 104.1954},  # 中国地理中心
    '美国': {'lat': 37.0902, 'lng': -95.7129},  # 美国地理中心
    '日本': {'lat': 36.2048, 'lng': 138.2529},  # 日本地理中心
    '韩国': {'lat': 35.9078, 'lng': 127.7669},  # 韩国首尔
    '英国': {'lat': 55.3781, 'lng': -3.4360},  # 英国伦敦
    '法国': {'lat': 46.2276, 'lng': 2.2137},  # 法国巴黎
    '德国': {'lat': 51.1657, 'lng': 10.4515},  # 德国柏林
    '意大利': {'lat': 41.8719, 'lng': 12.5674},  # 意大利罗马
    '印度': {'lat': 20.5937, 'lng': 78.9629},  # 印度新德里
    '加拿大': {'lat': 56.1304, 'lng': -106.3468},  # 加拿大地理中心
    '俄罗斯': {'lat': 61.5240, 'lng': 105.3188},  # 新增：俄罗斯
    '澳大利亚': {'lat': -25.2744, 'lng': 133.7751}  # 新增：澳大利亚
}


def load_raw_data(file_path):
    """加载原始爬虫数据（带异常处理）"""
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"原始数据文件不存在：{file_path}\n请先运行爬虫生成movies_data.json")

    with open(file_path, 'r', encoding='utf-8') as f:
        try:
            data = json.load(f)
        except json.JSONDecodeError:
            raise ValueError(f"原始数据文件格式错误：{file_path}\n请检查JSON是否合法")

    if not isinstance(data, list) or len(data) == 0:
        raise ValueError(f"原始数据为空或格式错误：{file_path}\n需为非空列表")

    print(f"✅ 成功加载原始数据：共{len(data)}部电影")
    return data


def process_country_data(raw_data):
    """统计各国家电影数量+平均评分"""
    country_movies = {}

    for idx, movie in enumerate(raw_data):
        # 提取制片国家（兼容空值/异常值）
        country_str = movie.get('制片国家地区', '').strip()
        if not country_str:
            print(f"⚠️  第{idx + 1}部电影无制片国家信息，跳过")
            continue

        # 拆分多国家（兼容 /、|、空格 分隔）
        separators = ['/', '|', ' ']
        countries = [country_str]
        for sep in separators:
            if sep in country_str:
                countries = [c.strip() for c in country_str.split(sep)]
                break

        # 匹配到预设国家
        for country in countries:
            match_country = None
            for preset_country in COUNTRY_COORDS.keys():
                if preset_country in country:  # 模糊匹配（如"中国大陆"→"中国"）
                    match_country = preset_country
                    break

            if not match_country:
                # print(f"⚠️  未匹配到预设国家：{country}，跳过")
                continue

            # 初始化国家数据
            if match_country not in country_movies:
                country_movies[match_country] = {
                    'count': 0,
                    'ratings': [],
                    'lat': COUNTRY_COORDS[match_country]['lat'],
                    'lng': COUNTRY_COORDS[match_country]['lng']
                }

            # 累加数量和评分（兼容无评分数据）
            country_movies[match_country]['count'] += 1
            rating = movie.get('评分', 0)
            if isinstance(rating, (int, float)) and rating > 0:
                country_movies[match_country]['ratings'].append(rating)

    # 计算平均评分（保留2位小数）
    for country, info in country_movies.items():
        ratings = info['ratings']
        if len(ratings) > 0:
            avg_rating = round(sum(ratings) / len(ratings), 2)
        else:
            avg_rating = 0.0
        country_movies[country]['avg_rating'] = avg_rating

    print(f"✅ 成功统计国家数据：共{len(country_movies)}个国家")
    return country_movies


def convert_to_gis_format(country_data):
    """转换为高德/ArcGIS兼容的GIS格式"""
    gis_data = []
    for country, info in country_data.items():
        gis_item = {
            'attributes': {
                'country': country,
                'movie_count': info['count'],
                'avg_rating': info['avg_rating']
            },
            'geometry': {
                'x': info['lng'],  # 经度（高德/ArcGIS统一用x=经度，y=纬度）
                'y': info['lat']  # 纬度
            }
        }
        gis_data.append(gis_item)

    # 按电影数量降序排序
    gis_data.sort(key=lambda x: x['attributes']['movie_count'], reverse=True)
    return gis_data


def save_gis_data(gis_data, output_path):
    """保存GIS数据到指定路径（创建目录+异常处理）"""
    # 确保输出目录存在
    output_dir = os.path.dirname(output_path)
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        print(f"✅ 创建输出目录：{output_dir}")

    # 保存JSON（格式化+中文不转义）
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(gis_data, f, ensure_ascii=False, indent=4)

    print(f"✅ GIS数据已生成：{os.path.abspath(output_path)}")
    # 打印生成结果预览
    print("\n📊 数据预览（前5个国家）：")
    for item in gis_data[:5]:
        print(
            f"  {item['attributes']['country']}：{item['attributes']['movie_count']}部 | 平均分{item['attributes']['avg_rating']}")


if __name__ == "__main__":
    try:
        # 1. 加载原始数据
        raw_data = load_raw_data(RAW_DATA_PATH)

        # 2. 统计国家数据
        country_data = process_country_data(raw_data)

        # 3. 转换为GIS格式
        gis_data = convert_to_gis_format(country_data)

        # 4. 保存到gis-visual根目录
        save_gis_data(gis_data, GIS_DATA_OUTPUT_PATH)

        print("\n🎉 全部处理完成！")

    except Exception as e:
        print(f"\n❌ 处理失败：{str(e)}")
        exit(1)