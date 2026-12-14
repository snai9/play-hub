# -*- coding: utf-8 -*-
# @Author  : Doubebly
# @Time    : 2025/5/29 22:07


import sys
import hashlib
import time
import requests
import re
import json
sys.path.append('..')
from base.spider import Spider


class Spider(Spider):
    def getName(self):
        return "Aidianying"

    def init(self, extend):
        self.home_url = 'https://www.gs4x7nq4.com'
        self.ua = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36"
        self.error_url = "https://sf1-cdn-tos.huoshanstatic.com/obj/media-fe/xgplayer_doc_video/mp4/xgplayer-demo-720p.mp4"

    def getDependence(self):
        return []

    def isVideoFormat(self, url):
        pass

    def manualVideoCheck(self):
        pass

    def homeContent(self, filter):
        return {
            'class': [{'type_id': '1', 'type_name': '电影'},
          {'type_id': '2', 'type_name': '电视剧'},
          {'type_id': '3', 'type_name': '综艺'},
          {'type_id': '4', 'type_name': '动漫'}],
            'filters': {
    '1': [
        {'key': 'type',
         'name': '类型',
         'value': [{'n': '全部', 'v': ''},
                   {'n': '喜剧', 'v': '/type/22'},
                   {'n': '动作', 'v': '/type/23'},
                   {'n': '科幻', 'v': '/type/30'},
                   {'n': '爱情', 'v': '/type/26'},
                   {'n': '悬疑', 'v': '/type/27'},
                   {'n': '奇幻', 'v': '/type/87'},
                   {'n': '剧情', 'v': '/type/37'},
                   {'n': '恐怖', 'v': '/type/36'},
                   {'n': '犯罪', 'v': '/type/35'},
                   {'n': '动画', 'v': '/type/33'},
                   {'n': '惊悚', 'v': '/type/34'},
                   {'n': '战争', 'v': '/type/25'},
                   {'n': '冒险', 'v': '/type/31'},
                   {'n': '灾难', 'v': '/type/81'},
                   {'n': '伦理', 'v': '/type/83'},
                   {'n': '其他', 'v': '/type/43'}]},
        {'key': 'area',
         'name': '地区',
         'value': [{'n': '全部', 'v': ''},
                   {'n': '中国大陆', 'v': '/area/中国大陆'},
                   {'n': '中国香港', 'v': '/area/中国香港'},
                   {'n': '中国台湾', 'v': '/area/中国台湾'},
                   {'n': '美国', 'v': '/area/美国'},
                   {'n': '日本', 'v': '/area/日本'},
                   {'n': '韩国', 'v': '/area/韩国'},
                   {'n': '印度', 'v': '/area/印度'},
                   {'n': '泰国', 'v': '/area/泰国'},
                   {'n': '其他', 'v': '/area/其他'}]},
        {'key': 'year',
         'name': '年份',
         'value': [{'n': '全部', 'v': ''},
                   {'n': '2024', 'v': '/year/2024'},
                   {'n': '2023', 'v': '/year/2023'},
                   {'n': '2022', 'v': '/year/2022'},
                   {'n': '2021', 'v': '/year/2021'},
                   {'n': '2020', 'v': '/year/2020'},
                   {'n': '2019', 'v': '/year/2019'},
                   {'n': '2018', 'v': '/year/2018'},
                   {'n': '2017', 'v': '/year/2017'},
                   {'n': '2016', 'v': '/year/2016'},
                   {'n': '2015', 'v': '/year/2015'},
                   {'n': '2014', 'v': '/year/2014'},
                   {'n': '2013', 'v': '/year/2013'},
                   {'n': '2012', 'v': '/year/2012'},
                   {'n': '2011', 'v': '/year/2011'},
                   {'n': '2010', 'v': '/year/2010'},
                   {'n': '2009~2000', 'v': '/year/2009~2000'}]},
        {'key': 'lang',
         'name': '语言',
         'value': [{'n': '全部', 'v': ''},
                   {'n': '国语', 'v': '/lang/国语'},
                   {'n': '英语', 'v': '/lang/英语'},
                   {'n': '粤语', 'v': '/lang/粤语'},
                   {'n': '韩语', 'v': '/lang/韩语'},
                   {'n': '日语', 'v': '/lang/日语'},
                   {'n': '其他', 'v': '/lang/其他'}]},
        {'key': 'by',
         'name': '排序',
         'value': [{'n': '上映时间', 'v': '/sortType/1/sortOrder/0'},
                   {'n': '人气高低', 'v': '/sortType/3/sortOrder/0'},
                   {'n': '评分高低', 'v': '/sortType/4/sortOrder/0'}]}
    ],
    '2': [
        {'key': 'type',
         'name': '类型',
         'value': [{'n': '全部', 'v': ''},
                   {'n': '国产剧', 'v': '/type/14'},
                   {'n': '欧美剧', 'v': '/type/15'},
                   {'n': '港台剧', 'v': '/type/16'},
                   {'n': '日韩剧', 'v': '/type/62'},
                   {'n': '其他剧', 'v': '/type/68'}]},
        {'key': 'class',
         'name': '剧情',
         'value': [{'n': '全部', 'v': ''},
                   {'n': '古装', 'v': '/class/古装'},
                   {'n': '战争', 'v': '/class/战争'},
                   {'n': '喜剧', 'v': '/class/喜剧'},
                   {'n': '家庭', 'v': '/class/家庭'},
                   {'n': '犯罪', 'v': '/class/犯罪'},
                   {'n': '动作', 'v': '/class/动作'},
                   {'n': '奇幻', 'v': '/class/奇幻'},
                   {'n': '剧情', 'v': '/class/剧情'},
                   {'n': '历史', 'v': '/class/历史'},
                   {'n': '短片', 'v': '/class/短片'}]},
        {'key': 'area',
         'name': '地区',
         'value': [{'n': '全部', 'v': ''},
                   {'n': '中国大陆', 'v': '/area/中国大陆'},
                   {'n': '中国香港', 'v': '/area/中国香港'},
                   {'n': '中国台湾', 'v': '/area/中国台湾'},
                   {'n': '日本', 'v': '/area/日本'},
                   {'n': '韩国', 'v': '/area/韩国'},
                   {'n': '美国', 'v': '/area/美国'},
                   {'n': '泰国', 'v': '/area/泰国'},
                   {'n': '其他', 'v': '/area/其他'}]},
        {'key': 'year',
         'name': '时间',
         'value': [{'n': '全部', 'v': ''},
                   {'n': '2024', 'v': '/year/2024'},
                   {'n': '2023', 'v': '/year/2023'},
                   {'n': '2022', 'v': '/year/2022'},
                   {'n': '2021', 'v': '/year/2021'},
                   {'n': '2020', 'v': '/year/2020'},
                   {'n': '2019', 'v': '/year/2019'},
                   {'n': '2018', 'v': '/year/2018'},
                   {'n': '2017', 'v': '/year/2017'},
                   {'n': '2016', 'v': '/year/2016'},
                   {'n': '2015', 'v': '/year/2015'},
                   {'n': '2014', 'v': '/year/2014'},
                   {'n': '2013', 'v': '/year/2013'},
                   {'n': '2012', 'v': '/year/2012'},
                   {'n': '2011', 'v': '/year/2011'},
                   {'n': '2010', 'v': '/year/2010'}]},
        {'key': 'lang',
         'name': '语言',
         'value': [{'n': '全部', 'v': ''},
                   {'n': '普通话', 'v': '/lang/普通话'},
                   {'n': '英语', 'v': '/lang/英语'},
                   {'n': '粤语', 'v': '/lang/粤语'},
                   {'n': '韩语', 'v': '/lang/韩语'},
                   {'n': '日语', 'v': '/lang/日语'},
                   {'n': '泰语', 'v': '/lang/泰语'},
                   {'n': '其他', 'v': '/lang/其他'}, ]},
        {'key': 'by',
         'name': '排序',
         'value': [{'n': '最近更新', 'v': '/sortType/1/sortOrder/0'},
                   {'n': '添加时间', 'v': '/sortType/2/sortOrder/0'},
                   {'n': '人气高低', 'v': '/sortType/3/sortOrder/0'},
                   {'n': '评分高低', 'v': '/sortType/4/sortOrder/0'}]}
    ],
    '3': [
        {'key': 'type',
         'name': '类型',
         'value': [{'n': '全部', 'v': ''},
                   {'n': '国产综艺', 'v': '/type/69'},
                   {'n': '港台综艺', 'v': '/type/70'},
                   {'n': '日韩综艺', 'v': '/type/72'},
                   {'n': '欧美综艺', 'v': '/type/73'}]},
        {'key': 'class',
         'name': '剧情',
         'value': [{'n': '全部', 'v': ''},
                   {'n': '真人秀', 'v': '/class/真人秀'},
                   {'n': '音乐', 'v': '/class/音乐'},
                   {'n': '脱口秀', 'v': '/class/脱口秀'}]},
        {'key': 'area',
         'name': '地区',
         'value': [{'n': '全部', 'v': ''},
                   {'n': '中国大陆', 'v': '/area/中国大陆'},
                   {'n': '中国香港', 'v': '/area/中国香港'},
                   {'n': '中国台湾', 'v': '/area/中国台湾'},
                   {'n': '日本', 'v': '/area/日本'},
                   {'n': '韩国', 'v': '/area/韩国'},
                   {'n': '美国', 'v': '/area/美国'},
                   {'n': '其他', 'v': '/area/其他'}]},
        {'key': 'year',
         'name': '时间',
         'value': [{'n': '全部', 'v': ''},
                   {'n': '2024', 'v': '/year/2024'},
                   {'n': '2023', 'v': '/year/2023'},
                   {'n': '2022', 'v': '/year/2022'},
                   {'n': '2021', 'v': '/year/2021'},
                   {'n': '2020', 'v': '/year/2020'}]},
        {'key': 'lang',
         'name': '语言',
         'value': [{'n': '全部', 'v': ''},
                   {'n': '国语', 'v': '/lang/国语'},
                   {'n': '英语', 'v': '/lang/英语'},
                   {'n': '粤语', 'v': '/lang/粤语'},
                   {'n': '韩语', 'v': '/lang/韩语'},
                   {'n': '日语', 'v': '/lang/日语'},
                   {'n': '其他', 'v': '/lang/其他'}, ]},
        {'key': 'by',
         'name': '排序',
         'value': [{'n': '最近更新', 'v': '/sortType/1/sortOrder/0'},
                   {'n': '添加时间', 'v': '/sortType/2/sortOrder/0'},
                   {'n': '人气高低', 'v': '/sortType/3/sortOrder/0'},
                   {'n': '评分高低', 'v': '/sortType/4/sortOrder/0'}]}
    ],
    '4': [
        {'key': 'type',
         'name': '类型',
         'value': [{'n': '全部', 'v': ''},
                   {'n': '国产动漫', 'v': '/type/75'},
                   {'n': '日韩动漫', 'v': '/type/76'},
                   {'n': '欧美动漫', 'v': '/type/77'}]},
        {'key': 'class',
         'name': '剧情',
         'value': [{'n': '全部', 'v': ''},
                   {'n': '喜剧', 'v': '/class/喜剧'},
                   {'n': '科幻', 'v': '/class/科幻'},
                   {'n': '热血', 'v': '/class/热血'},
                   {'n': '冒险', 'v': '/class/冒险'},
                   {'n': '动作', 'v': '/class/动作'},
                   {'n': '运动', 'v': '/class/运动'},
                   {'n': '战争', 'v': '/class/战争'},
                   {'n': '儿童', 'v': '/class/儿童'}]},
        {'key': 'area',
         'name': '地区',
         'value': [{'n': '全部', 'v': ''},
                   {'n': '中国大陆', 'v': '/area/中国大陆'},
                   {'n': '日本', 'v': '/area/日本'},
                   {'n': '美国', 'v': '/area/美国'},
                   {'n': '其他', 'v': '/area/其他'}]},
        {'key': 'year',
         'name': '时间',
         'value': [{'n': '全部', 'v': ''},
                   {'n': '2024', 'v': '/year/2024'},
                   {'n': '2023', 'v': '/year/2023'},
                   {'n': '2022', 'v': '/year/2022'},
                   {'n': '2021', 'v': '/year/2021'},
                   {'n': '2020', 'v': '/year/2020'},
                   {'n': '2019', 'v': '/year/2019'},
                   {'n': '2018', 'v': '/year/2018'},
                   {'n': '2017', 'v': '/year/2017'},
                   {'n': '2016', 'v': '/year/2016'},
                   {'n': '2015', 'v': '/year/2015'},
                   {'n': '2014', 'v': '/year/2014'},
                   {'n': '2013', 'v': '/year/2013'},
                   {'n': '2012', 'v': '/year/2012'},
                   {'n': '2011', 'v': '/year/2011'},
                   {'n': '2010', 'v': '/year/2010'}]},
        {'key': 'lang',
         'name': '语言',
         'value': [{'n': '全部', 'v': ''},
                   {'n': '国语', 'v': '/lang/国语'},
                   {'n': '英语', 'v': '/lang/英语'},
                   {'n': '日语', 'v': '/lang/日语'},
                   {'n': '其他', 'v': '/lang/其他'}]},
        {'key': 'by',
         'name': '排序',
         'value': [{'n': '最近更新', 'v': '/sortType/1/sortOrder/0'},
                   {'n': '添加时间', 'v': '/sortType/2/sortOrder/0'},
                   {'n': '人气高低', 'v': '/sortType/3/sortOrder/0'},
                   {'n': '评分高低', 'v': '/sortType/4/sortOrder/0'}]}
    ]
}
        }

    def homeVideoContent(self):
        video_list = []
        t = str(int(time.time() * 1000))
        # t = '1723292093234'
        data = f'key=cb808529bae6b6be45ecfab29a4889bc&t={t}'
        data_md5 = hashlib.md5(data.encode()).hexdigest()
        data_sha1 = hashlib.sha1(data_md5.encode()).hexdigest()
        h = {
            "User-Agent": self.ua,
            'referer': self.home_url, 't': t, 'sign': data_sha1}
        try:
            res = requests.get(f'{self.home_url}/api/mw-movie/anonymous/home/hotSearch', headers=h)
            data_list = res.json()['data']
            for i in data_list:
                video_list.append(
                    {
                        'vod_id': i['vodId'],
                        'vod_name': i['vodName'],
                        'vod_pic': i['vodPic'],
                        'vod_remarks': i['vodVersion'] if i['typeId1'] == 1 else i['vodRemarks']
                    }
                )
        except requests.RequestException as e:
            return {
                'list': [],
                'parse': 0,
                'jx': 0
            }

        return {
            'list': video_list,
            'parse': 0,
            'jx': 0
        }

    def categoryContent(self, cid, page, filter, ext):
        t = cid
        _type = ext.get('type') if ext.get('type') else ''
        __class = ext.get('class') if ext.get('class') else ''
        _area = ext.get('area') if ext.get('area') else ''
        _year = ext.get('year') if ext.get('year') else ''
        _lang = ext.get('lang') if ext.get('lang') else ''
        _by = ext.get('by') if ext.get('by') else ''
        video_list = []
        h = {
            "User-Agent": self.ua,
            'referer': self.home_url,
        }
        try:
            res = requests.get(
                f'{self.home_url}/vod/show/id/{t}{_type}{__class}{_area}{_year}{_lang}{_by}/page/{page}',
                headers=h)
            aa = re.findall(r'\\"list\\":(.*?)}}}]', res.text)
            if not aa:
                return {'list': [], 'parse': 0, 'jx': 0}
            bb = aa[0].replace('\\"', '"')
            data_list = json.loads(bb)
            for i in data_list:
                video_list.append(
                    {
                        'vod_id': i['vodId'],
                        'vod_name': i['vodName'],
                        'vod_pic': i['vodPic'],
                        'vod_remarks': i['vodVersion'] if i['typeId1'] == 1 else i['vodRemarks']
                    }
                )
        except requests.RequestException as e:
            return {'list': [], 'msg': e}
        return {'list': video_list, 'parse': 0, 'jx': 0}

    def detailContent(self, did):
        ids = did[0]
        video_list = []
        t = str(int(time.time() * 1000))
        # t = '1723292093234'
        data = f'id={ids}&key=cb808529bae6b6be45ecfab29a4889bc&t={t}'
        data_md5 = hashlib.md5(data.encode()).hexdigest()
        data_sha1 = hashlib.sha1(data_md5.encode()).hexdigest()
        h = {
            "User-Agent": self.ua,
            'referer': self.home_url,
            't': t, 'sign': data_sha1
        }
        try:
            res = requests.get(f'{self.home_url}/api/mw-movie/anonymous/video/detail?id={ids}', headers=h)
            data = res.json()['data']
            play_list = data['episodeList']
            vod_play_url = []
            for i in play_list:
                name = i['name']
                url = ids + '/' + str(i['nid'])
                vod_play_url.append(name + '$' + url)

            video_list.append(
                {
                    'type_name': data['typeName'],
                    'vod_id': ids,
                    'vod_name': data['vodName'],
                    'vod_remarks': data['vodRemarks'],
                    'vod_year': data['vodYear'],
                    'vod_area': data['vodArea'],
                    'vod_actor': data['vodActor'],
                    'vod_director': data['vodDirector'],
                    'vod_content': data['vodContent'],
                    'vod_play_from': '官方线路',
                    'vod_play_url': '#'.join(vod_play_url)

                }
            )
        except requests.RequestException as e:
            return {'list': [], 'msg': e}
        return {"list": video_list, 'parse': 0, 'jx': 0}

    def searchContent(self, key, quick, page='1'):
        wd = key
        video_list = []
        t = str(int(time.time() * 1000))
        data = f'keyword={wd}&pageNum={page}&pageSize=12&key=cb808529bae6b6be45ecfab29a4889bc&t={t}'
        data_md5 = hashlib.md5(data.encode()).hexdigest()
        data_sha1 = hashlib.sha1(data_md5.encode()).hexdigest()
        h = {
            "User-Agent": self.ua,
            'referer': self.home_url,
            't': t, 'sign': data_sha1
        }
        try:
            response = requests.get(
                f'{self.home_url}/api/mw-movie/anonymous/video/searchByWord?keyword={wd}&pageNum={page}&pageSize=12',
                headers=h,
            )
            data_list = response.json()['data']['result']['list']
            for i in data_list:
                video_list.append(
                    {
                        'vod_id': i['vodId'],
                        'vod_name': i['vodName'],
                        'vod_pic': i['vodPic'],
                        'vod_remarks': i['vodVersion'] if i['typeId1'] == 1 else i['vodRemarks']
                    }
                )
        except requests.RequestException as e:
            return {'list': [], 'msg': e}
        return {'list': video_list, 'parse': 0, 'jx': 0}

    def playerContent(self, flag, pid, vipFlags):
        url = pid
        play_url = self.error_url
        data = url.split('/')
        _id = data[0]
        _nid = data[1]
        t = str(int(time.time() * 1000))
        # t = '1723292093234'
        data = f'id={_id}&nid={_nid}&key=cb808529bae6b6be45ecfab29a4889bc&t={t}'
        data_md5 = hashlib.md5(data.encode()).hexdigest()
        data_sha1 = hashlib.sha1(data_md5.encode()).hexdigest()
        h = {
            "User-Agent": self.ua,
            'referer': self.home_url,
            't': t, 'sign': data_sha1
        }
        h2 = {
            "User-Agent": self.ua,
        }
        try:
            res = requests.get(
                f'{self.home_url}/api/mw-movie/anonymous/v2/video/episode/url?id={_id}&nid={_nid}',
                headers=h)
            play_url = res.json()['data']['list'][0]['url']
        except requests.RequestException as e:
            return {"url": play_url, "header": h2, "parse": 0, "jx": 0}

        return {"url": play_url, "header": h2, "parse": 0, "jx": 0}

    def localProxy(self, params):
        pass

    def destroy(self):
        return '正在Destroy'

if __name__ == '__main__':
    pass


# ---- TVBox 本地线路过滤（自动生成，勿改） ----
_TVBOX_DROP_LINES = []
_TVBOX_LINE_ORDER = []
_TVBOX_DROP_SUB = []
_TVBOX_ORDER_SUB = []
_TVBOX_SINK_SUB = []
_TVBOX_LINE_CAP = 4
_TVBOX_ZY_CDN = ["ffzy", "feifei", "yzzy", "cdnlz", "lzzy", "lzcdn", "lz-cdn", "bfzy", "rrcdnbf", "fengbao", "ffvip", "7bbffvip", "modujx", "modudm", "mujizybf", "jisuzy", "jisuzyv", "zuidazy", "wsyzym3u8", "xluuss", "bfvvs", "dytt", "phimgood", "ryiplay", "ryplay", "ruyijx", "gsuus", "guangsuzy", "maowushi", "ukuzi", "niuniuzy", "rstu6", "mzm3u8", "ppqrrs", "qqqrst", "hhuus", "bdzybf", "bfikuncdn", "wlcdn88", "dious", "ly166", "xgplay13", "taopianplay", "kuktxu", "2767.org", "892539"]
_TVBOX_ZY_API = "/api\\.php/(provide|providedown)|/inc/api_mac|provide/vod|providedown/vod"
_TVBOX_ZY_CODES = ["BD", "BF", "FF", "HH", "HN", "IK", "IQY", "JS", "JY", "KC", "LZ", "MT", "MY", "MZ", "NN", "PL", "RY", "SD", "SN", "TK", "UK", "WJ", "WL", "XL", "YZ"]
_TVBOX_ZY_KW = ["量子", "非凡", "暴风", "魔都", "极速", "最大", "蜗牛", "影库", "红牛", "新浪", "光速", "如意", "卧龙", "无界", "人尽", "牛牛", "猫屋", "电影天堂", "天堂", "4K资源", "索尼", "无尽", "魔爪", "猫眼", "快车", "百度", "ikun", "速播", "站外", "西瓜", "淘宝片", "天空", "卧龙", "拍律", "xiguam3u8", "ikm3u8", "tpm3u8", "rym3u8", "taopian"]
_TVBOX_ZY_NEG = ["官方", "自营", "自有", "正版"]
_TVBOX_PN_FLAGS = ["腾讯", "腾讯视频", "qq", "爱奇艺", "爱奇艺视频", "iqiyi", "qiyi", "优酷", "优酷视频", "youku", "芒果TV", "芒果", "mgtv", "哔哩哔哩", "B站", "bilibili", "搜狐视频", "乐视视频", "PPTV", "咪咕视频", "央视频", "华数"]
_TVBOX_PN_HOSTS = ["v.qq.com", "film.qq.com", "iqiyi.com", "qiyipic.com", "youku.com", "mgtv.com", "bilibili.com", "b23.tv", "sohu.com", "le.com", "pptv.com", "miguvideo.com", "cntv.cn", "wasu.com"]
import re


def _tvbox_hosts(url):
    import re
    import urllib.parse
    hosts = set()
    for segment in re.split(r'[#$]', str(url or '')):
        segment = segment.strip()
        if not segment.startswith(('http://', 'https://')):
            continue
        try:
            parsed = urllib.parse.urlparse(segment)
            host = (parsed.hostname or '').lower()
            if host:
                hosts.add(host)
            if host in ('127.0.0.1', 'localhost', '::1'):
                real = (urllib.parse.parse_qs(parsed.query).get('url') or [''])[0]
                if real.startswith('//'):
                    real = 'https:' + real
                inner = urllib.parse.urlparse(real).hostname
                if inner:
                    hosts.add(inner.lower())
            for inner_url in re.findall(r'/(https?://[^/?#]+)', parsed.path):
                inner = urllib.parse.urlparse(inner_url).hostname
                if inner:
                    hosts.add(inner.lower())
        except ValueError:
            continue
    return hosts

def _tvbox_is_structural(url, flag=''):
    import re
    value = str(url or '')
    flag = str(flag or '').strip()
    if _TVBOX_ZY_API and re.search(_TVBOX_ZY_API, value, re.I):
        return True
    hosts = _tvbox_hosts(value)
    for host in hosts:
        for keyword in _TVBOX_ZY_CDN:
            if re.search(r'(^|[.\-_])' + re.escape(keyword), host, re.I):
                return True
        if _TVBOX_ZY_CDN and re.search(r'(^|[.\-_])lzv\d+', host, re.I):
            return True
        for platform in _TVBOX_PN_HOSTS:
            if host == platform or host.endswith('.' + platform):
                return True
    # 平台名不能被资源站的“官方”等否定词豁免。
    if any(name.lower() in flag.lower() for name in _TVBOX_PN_FLAGS):
        return True
    # 有真实 CDN 但未命中 URL 证据时，避免仅凭资源站名字误伤自有 CDN。
    if hosts or any(word in flag for word in _TVBOX_ZY_NEG):
        return False
    if flag.upper() in _TVBOX_ZY_CODES:
        return True
    if any(word in flag for word in _TVBOX_ZY_KW):
        return True
    return bool(_TVBOX_ZY_CODES and re.search(
        r'(?i)\b(LZ|FF|BF|HF|HN|YZ|DY|MY|JS|IK|WL|TK|IQY|XL|WJ|BD|DB|SB|SN|MZ|PL)(?:线路|线)',
        flag))

def _tvbox_filter_lines(result, drop):
    if not isinstance(result, dict):
        return result
    items = result.get('list')
    if isinstance(items, list):
        for item in items:
            _tvbox_filter_item(item, drop)
    else:
        _tvbox_filter_item(result, drop)
    return result

def _tvbox_filter_item(item, drop):
    if not isinstance(item, dict):
        return
    froms = item.get('vod_play_from') or ''
    urls = item.get('vod_play_url') or ''
    if not isinstance(froms, str) or not isinstance(urls, str):
        return
    parts_from = [f.strip() for f in froms.split('$$$')]
    parts_url = urls.split('$$$')
    if len(parts_from) != len(parts_url):
        return
    keep = [(f, u) for f, u in zip(parts_from, parts_url) if f not in drop and not any(s in f for s in _TVBOX_DROP_SUB) and not _tvbox_is_structural(u, f)]
    if len(keep) == len(parts_from):
        return
    item['vod_play_from'] = '$$$'.join(f for f, _ in keep)
    item['vod_play_url'] = '$$$'.join(u for _, u in keep)

def _tvbox_sort_lines(result, order):
    if not order and not _TVBOX_ORDER_SUB and not _TVBOX_SINK_SUB and _TVBOX_LINE_CAP <= 0:
        return result
    if not isinstance(result, dict):
        return result
    items = result.get('list')
    if isinstance(items, list):
        for item in items:
            _tvbox_sort_item(item, order)
    else:
        _tvbox_sort_item(result, order)
    return result

def _tvbox_sort_item(item, order):
    froms = item.get('vod_play_from') or ''
    urls = item.get('vod_play_url') or ''
    if not isinstance(froms, str) or not isinstance(urls, str):
        return
    if '$$$' not in froms:
        return
    parts_from = [f.strip() for f in froms.split('$$$')]
    parts_url = urls.split('$$$')
    if len(parts_from) != len(parts_url):
        return
    known = {f: i for i, f in enumerate(order)}
    subs = [p for p in _TVBOX_ORDER_SUB if p]
    sinks = [p for p in _TVBOX_SINK_SUB if p]
    unknown_base = len(order) + len(subs)
    def _tvbox_rank(f):
        for p in sinks:
            if p in f:
                return unknown_base + 1000
        if f in known:
            return known[f]
        for i, pat in enumerate(subs):
            if pat in f:
                return len(order) + i
        return unknown_base
    # 已知线路按 order（画质速度最优在前），未知线路稳定保持原序后置，
    # sink 命中的差线（4K 等）沉到最后但不删除。
    pairs = list(zip(parts_from, parts_url))
    pairs.sort(key=lambda p: _tvbox_rank(p[0]))
    if _TVBOX_LINE_CAP > 0 and len(pairs) > _TVBOX_LINE_CAP:
        pairs = pairs[: _TVBOX_LINE_CAP]
    item['vod_play_from'] = '$$$'.join(f for f, _ in pairs)
    item['vod_play_url'] = '$$$'.join(u for _, u in pairs)

def _tvbox_apply(cls):
    fn = getattr(cls, 'detailContent', None)
    if fn is None:
        return
    def wrapper(self, *a, _fn=fn, **k):
        res = _tvbox_filter_lines(_fn(self, *a, **k), _TVBOX_DROP_LINES)
        return _tvbox_sort_lines(res, _TVBOX_LINE_ORDER)
    setattr(cls, 'detailContent', wrapper)

_tvbox_apply(Spider)
