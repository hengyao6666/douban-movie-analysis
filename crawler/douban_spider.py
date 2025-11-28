import requests
import json
import time
from fake_useragent import UserAgent
from bs4 import BeautifulSoup
from urllib.parse import urljoin

# 配置项
BASE_URL = "https://movie.douban.com/top250"
HEADERS = {
    "User-Agent": UserAgent().random,
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
    "Cookie":'ll="108297"; bid=43MDHsCOjTg; __utmc=30149280; __utmz=30149280.1764304381.1.1.utmcsr=cn.bing.com|utmccn=(referral)|utmcmd=referral|utmcct=/; push_noty_num=0; push_doumail_num=0; __utmv=30149280.29245; __utma=30149280.1651730567.1764304381.1764309029.1764316922.3; ap_v=0,6.0; __utmt=1; __utmb=30149280.3.10.1764316922'
}
MAX_PAGE = 1  # 爬取前10页（250部电影）//为了方便测试调整为1页
MOVIES_DATA = []


def get_movie_detail(detail_url):
    """爬取电影详情页数据"""
    try:
        response = requests.get(detail_url, headers=HEADERS, timeout=10)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, 'lxml')

        # 基础信息提取
        info_div = soup.find('div', class_='info')
        full_name = soup.find('span', property='v:itemreviewed').text if soup.find('span',
                                                                                   property='v:itemreviewed') else ''
        rating = soup.find('strong', class_='ll rating_num').text if soup.find('strong', class_='ll rating_num') else 0

        # 详细信息提取（导演、编剧、主演等）
        info_list = soup.find('div', id='info').text.strip().split('\n') if soup.find('div', id='info') else []
        info_dict = {}
        for info in info_list:
            info = info.strip()
            if ':' in info:
                key, value = info.split(':', 1)
                info_dict[key.strip()] = value.strip()

        # 字段映射
        director = info_dict.get('导演', '')
        screenwriter = info_dict.get('编剧', '')
        actors = info_dict.get('主演', '')
        release_date = info_dict.get('上映日期', '')
        runtime = info_dict.get('片长', '')
        genre = info_dict.get('类型', '')
        country = info_dict.get('制片国家/地区', '')

        # 评分人数和短评数量
        rating_people = soup.find('span', property='v:votes').text if soup.find('span', property='v:votes') else 0
        short_comment_count = 0
        comment_tag = soup.find('a', href='#comments')
        if comment_tag:
            short_comment_count = comment_tag.text.strip().replace('条短评', '')

        return {
            "标题": soup.find('span', property='v:itemreviewed').text.split('/')[0].strip() if soup.find('span',
                                                                                                         property='v:itemreviewed') else '',
            "详情链接": detail_url,
            "图片链接": soup.find('img', rel='v:image')['src'] if soup.find('img', rel='v:image') else '',
            "上映年份": release_date.split('(')[0].strip()[-4:] if release_date else '',
            "制片国家地区": country,
            "类型": genre,
            "评分": float(rating) if rating else 0.0,
            "全名": full_name,
            "导演": director,
            "编剧": screenwriter,
            "主演": actors,
            "上映日期": release_date,
            "片长": runtime,
            "评分人数": int(rating_people) if rating_people else 0,
            "短评数量": int(short_comment_count) if short_comment_count else 0
        }
    except Exception as e:
        print(f"爬取详情页失败 {detail_url}: {e}")
        return None


def crawl_top250():
    """爬取豆瓣Top250电影列表"""
    for page in range(MAX_PAGE):
        offset = page * 25
        url = f"{BASE_URL}?start={offset}&filter="
        try:
            response = requests.get(url, headers=HEADERS, timeout=10)
            response.raise_for_status()
            soup = BeautifulSoup(response.text, 'lxml')

            # 提取列表页电影信息
            movie_items = soup.find_all('div', class_='item')
            for item in movie_items:
                # 基础信息
                title = item.find('span', class_='title').text if item.find('span', class_='title') else ''
                detail_url = item.find('a')['href'] if item.find('a') else ''
                img_url = item.find('img')['src'] if item.find('img') else ''
                rating = item.find('span', class_='rating_num').text if item.find('span', class_='rating_num') else 0

                # 爬取详情页完整信息
                print(f"正在爬取: {title}")
                detail_data = get_movie_detail(detail_url)
                if detail_data:
                    MOVIES_DATA.append(detail_data)

                # 反爬延迟
                time.sleep(1)

            print(f"第{page + 1}页爬取完成，已爬取{len(MOVIES_DATA)}部电影")
            time.sleep(2)  # 页面间延迟

        except Exception as e:
            print(f"爬取列表页失败 第{page + 1}页: {e}")
            continue

    # 保存数据到JSON文件
    with open('movies_data.json', 'w', encoding='utf-8') as f:
        json.dump(MOVIES_DATA, f, ensure_ascii=False, indent=4)
    print(f"爬取完成！共获取{len(MOVIES_DATA)}部电影数据，已保存到movies_data.json")


if __name__ == "__main__":
    crawl_top250()