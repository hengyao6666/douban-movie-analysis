# 说明

## 1.打开目录命令行输入

```pip install -r requirements.txt```

## 2.登录豆瓣复制cookie替换14行cookie中单引号内的内容（我的在里面，爬太多次已被反爬虫或者可能过几天会失效）

登录豆瓣-进入首页-右键检查-网路/Network-找到www.douban.com-点击-出现header/请求标头-有个cookie-复制后面的值-替换crawler/douban_spider.py的14行

调整16行页数

## 3.运行爬虫

```cd crawler```

```python douban_spider.py```

爬取完成后会生成movies_data.json文件，包含所有电影数据,豆瓣排行榜250

## 4.分布图可视化

```cd ..```

```cd visualization```

```python movie_visual.py```

## 5.ArcGIS JS GIS 可视化准备

```cd ..```

```cd crawler```

```python prepare_gis_data.py```

## 6.运行可视化(可选)（我的高德API的Key在里面过几天可能会失效）

先注册搞得开发者账号
参考<https://blog.csdn.net/qq_22841387/article/details/127221064>
替换第八行gis-visual/index.html中第八行
```<script type="text/javascript" src="https://webapi.amap.com/maps?v=2.0&key=你的高德key"></script>```

```cd ..```

```cd gis-visual```

```python -m http.server 8000```

浏览器输入
```http://localhost:8000```
