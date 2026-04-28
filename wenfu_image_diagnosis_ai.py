#!/usr/bin/env python3
"""
文府 AI 形象诊断系统 v4.0 - AI 增强交互版
=========================================
交互式 AI 增强版：
1. 用户输入 OpenAI API Key
2. GPT-4o Vision 自动分析照片（季型/脸型/五官特征）
3. GPT Image 2 生成 After 效果图
4. 5合1完整报告（色彩+五官+衣品+发型+综合形象）

严格参考图片模板格式：
- 个人色彩诊断卡（YouMind 风格）
- 五官美学升级报告（Before/After 对比）
- 衣品升级改造报告（Before/After + 9 区块）
- 发型美学升级报告（Before/After + 关键特征 + 推荐方案）

作者：文姬 (WenJi)
版本：4.0.0
日期：2026-04-28
"""

import os
import sys
import json
import base64
import datetime
import time
from pathlib import Path
from dataclasses import dataclass
from typing import Optional, Dict, List, Tuple

# ==================== 配置 ====================
OUTPUT_DIR = Path.home() / "wenfu_output" / "image_diagnosis"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# ==================== 数据字典（与 v3.0 一致）====================
COLOR_SEASONS = {
    "春暖": {"type": "Spring", "subtype": "Warm Spring", "undertone": "暖", "value": "浅", "saturation": "明亮", "contrast": "中高",
             "keywords": ["活力", "清新", "明亮", "元气"], "desc": "「阳光灿烂，温暖明亮，天生的元气少女感。」"},
    "春浅": {"type": "Spring", "subtype": "Light Spring", "undertone": "暖", "value": "浅", "saturation": "柔和", "contrast": "低",
             "keywords": ["清纯", "柔美", "轻盈", "仙气"], "desc": "「清透轻盈，如春风拂面，仙气飘飘。」"},
    "春亮": {"type": "Spring", "subtype": "Bright Spring", "undertone": "暖", "value": "中", "saturation": "高", "contrast": "高",
             "keywords": ["明艳", "活力", "抢眼", "阳光"], "desc": "「明媚耀眼，色彩饱和度高，天生吸睛。」"},
    "夏浅": {"type": "Summer", "subtype": "Light Summer", "undertone": "冷", "value": "浅", "saturation": "柔和", "contrast": "低",
             "keywords": ["清冷", "仙气", "柔美", "脱俗"], "desc": "「清冷仙气，如晨雾中的花朵，柔美脱俗。」"},
    "夏柔": {"type": "Summer", "subtype": "Soft Summer", "undertone": "冷", "value": "中", "saturation": "柔和", "contrast": "中",
             "keywords": ["优雅", "知性", "柔和", "高级感"], "desc": "「优雅知性，莫兰迪色系的最佳驾驭者。」"},
    "夏冷": {"type": "Summer", "subtype": "Cool Summer", "undertone": "冷", "value": "中", "saturation": "中", "contrast": "中高",
             "keywords": ["清冷", "高级", "利落", "时尚"], "desc": "「清冷高级，冷色调的绝对领域。」"},
    "秋柔": {"type": "Autumn", "subtype": "Soft Autumn", "undertone": "暖中性", "value": "中", "saturation": "柔和", "contrast": "中",
             "keywords": ["柔和", "知性", "温婉", "老钱风"], "desc": "「柔和轮廓，精致成熟，轻松的高级感。」"},
    "秋深": {"type": "Autumn", "subtype": "Deep Autumn", "undertone": "暖", "value": "深", "saturation": "中高", "contrast": "高",
             "keywords": ["浓郁", "深邃", "复古", "成熟"], "desc": "「浓郁深邃，秋日森林般的神秘与丰富。」"},
    "秋暖": {"type": "Autumn", "subtype": "Warm Autumn", "undertone": "暖", "value": "中", "saturation": "中高", "contrast": "中",
             "keywords": ["温暖", "丰收", "大地", "自然"], "desc": "「温暖大地，金秋十月的丰饶与暖意。」"},
    "冬冷": {"type": "Winter", "subtype": "Cool Winter", "undertone": "冷", "value": "中深", "saturation": "中", "contrast": "高",
             "keywords": ["冷艳", "利落", "时尚", "气场"], "desc": "「冷艳利落，冰雪女王般的气场与精致。」"},
    "冬深": {"type": "Winter", "subtype": "Deep Winter", "undertone": "冷", "value": "深", "saturation": "高", "contrast": "极高",
             "keywords": ["深邃", "强烈", "对比", "女王范"], "desc": "「深邃强烈，极致对比中的女王气场。」"},
    "冬亮": {"type": "Winter", "subtype": "Bright Winter", "undertone": "冷", "value": "中", "saturation": "极高", "contrast": "高",
             "keywords": ["明艳", "抢眼", "华丽", "焦点"], "desc": "「明艳华丽，天生的焦点与存在感。」"},
}

HAIRSTYLE_DATA = {
    "female": {
        "oval": {"face_name": "鹅蛋脸", "face_desc": "最标准脸型，比例匀称，适配度极高",
                 "features": ["额头与颧骨宽度相近", "下巴圆润微尖", "脸长约为脸宽的1.5倍"],
                 "best_length": "中长（锁骨至胸部）",
                 "recommended": [("慵懒波浪卷", "温柔浪漫，修饰脸型", "适合约会/日常"),
                                ("锁骨发+空气刘海", "轻盈减龄，修饰额头", "适合通勤/校园"),
                                ("侧分大波浪", "优雅知性，增加气场", "适合商务/晚宴"),
                                ("微卷LOB头", "利落有型，修饰颧骨", "适合日常/约会")],
                 "avoid": [("厚重齐刘海", "压住五官显沉闷"), ("超短发贴头皮", "失去脸型优势显普通"), ("过度离子烫直发", "呆板缺乏灵动")],
                 "styling": "吹风机+大卷棒打造自然弧度，发尾外翻增加灵动", "maintenance": "6-8周修剪一次发尾",
                 "colors": ["自然黑", "深棕茶色", "蜂蜜茶色", "亚麻棕", "冷棕灰"]},
        "round": {"face_name": "圆脸", "face_desc": "可爱减龄，需要拉长脸型增加立体感",
                  "features": ["脸宽脸长接近", "下巴圆润", "颧骨较宽"],
                  "best_length": "中长发（超过下巴）",
                  "recommended": [("侧分长刘海+微卷", "拉长脸型，修饰颧骨", "适合日常/约会"),
                                 ("高层次锁骨发", "增加纵向线条", "适合通勤/休闲"),
                                 ("S型侧分长卷发", "优雅拉长比例", "适合职场/正式"),
                                 ("偏分LOB+碎发", "修饰脸颊，增加层次", "适合日常")],
                  "avoid": [("齐刘海波波头", "更显脸圆"), ("中分直贴发", "暴露脸型宽度"), ("丸子头全露脸", "无修饰显圆润")],
                  "styling": "侧分增加不对称感，头顶吹蓬松增加高度", "maintenance": "4-6周修剪层次",
                  "colors": ["深棕", "冷茶色", "栗棕色", "黑茶色"]},
        "square": {"face_name": "方脸", "face_desc": "轮廓分明有气场，需要柔和下颌线",
                   "features": ["下颌骨明显", "额头与下颚等宽", "脸部线条硬朗"],
                   "best_length": "中长发（过下颌）",
                   "recommended": [("大波浪侧分", "柔和下颌线，增加温柔感", "适合日常/约会"),
                                  ("层次长卷发", "用弧度中和棱角", "适合通勤/休闲"),
                                  ("侧分微卷LOB", "修饰颧骨和下颌", "适合职场"),
                                  ("八字刘海+长卷发", "遮挡颧骨，增加柔和", "适合日常")],
                   "avoid": [("齐耳短发", "突出下颌角"), ("中分直发贴脸", "强调脸部棱角"), ("超短精灵头", "暴露脸型缺点")],
                   "styling": "发尾微卷向内收，用弧度包裹下颌角", "maintenance": "6-8周修剪",
                   "colors": ["深棕", "暖茶色", "焦糖棕", "蜂蜜色"]},
        "long": {"face_name": "长脸", "face_desc": "纵向比例偏长，需要横向拓宽平衡",
                 "features": ["脸长明显大于脸宽", "额头偏高", "下巴偏长"],
                 "best_length": "中长发（肩部附近）",
                 "recommended": [("空气刘海+波浪卷", "缩短额头，增加横向宽度", "适合日常/约会"),
                                ("蓬松锁骨发", "横向拓宽视觉", "适合通勤"),
                                ("法式刘海+微卷", "柔和额头线条", "适合休闲/约会"),
                                ("齐肩卷发", "增加两侧蓬松度", "适合日常")],
                 "avoid": [("中分直长发", "更显脸长"), ("高马尾/丸子头", "拉长脸型"), ("头顶过度蓬松", "纵向延伸")],
                 "styling": "刘海遮额头，两侧增加蓬松感", "maintenance": "6-8周修剪",
                 "colors": ["深棕", "暖栗色", "巧克力色", "红棕色"]},
        "heart": {"face_name": "心形脸", "face_desc": "额头宽下巴尖，需要平衡上下比例",
                  "features": ["额头较宽", "下巴尖", "颧骨突出"],
                  "best_length": "中长发（锁骨至胸）",
                  "recommended": [("侧分长刘海", "修饰额头宽度", "适合日常/职场"),
                                 ("下巴以下微卷", "增加下颚丰满感", "适合约会"),
                                 ("层次感中长发", "柔和颧骨", "适合通勤"),
                                 ("八字刘海+长直", "修饰额头，突出下巴优势", "适合日常")],
                  "avoid": [("超短发+露额头", "暴露宽额头"), ("顶部过度蓬松", "上重下轻"), ("齐刘海贴脸直发", "压抑五官")],
                  "styling": "侧分刘海修饰额头，发尾微卷增加下半脸分量", "maintenance": "6-8周修剪",
                  "colors": ["蜂蜜茶", "亚麻棕", "冷棕灰", "奶茶棕"]},
        "diamond": {"face_name": "菱形脸", "face_desc": "颧骨突出，额头和下颚偏窄，需要柔和颧骨",
                    "features": ["颧骨最宽", "额头窄", "下巴尖"],
                    "best_length": "中长发",
                    "recommended": [("八字刘海+微卷", "遮挡颧骨，增加额头宽度", "适合日常"),
                                   ("层次长卷发", "柔和颧骨线条", "适合约会/通勤"),
                                   ("侧分LOB", "修饰颧骨和窄额头", "适合职场"),
                                   ("蓬松波浪卷", "增加额头和下颚丰满感", "适合正式")],
                    "avoid": [("中分直发贴脸", "突出颧骨"), ("高马尾", "暴露颧骨宽度"), ("超短发", "无修饰显颧骨突出")],
                    "styling": "刘海从颧骨处开始外翻，发根吹蓬松", "maintenance": "6-8周修剪",
                    "colors": ["深茶色", "冷棕", "黑茶", "栗色"]},
    },
    "male": {
        "oval": {"face_name": "鹅蛋脸", "face_desc": "最标准男性脸型，百搭之选",
                 "features": ["比例匀称", "下颌线条流畅", "额头适中"],
                 "best_length": "3-7cm",
                 "recommended": [("韩式微分碎盖", "清爽自然，修饰额头", "适合日常/校园"),
                                ("侧分油头", "利落成熟，增加气场", "适合职场/商务"),
                                ("前刺短发", "阳光精神，立体感强", "适合运动/日常"),
                                ("微卷纹理烫", "文艺有型，增加发量感", "适合约会/休闲")],
                 "avoid": [("过度贴头皮", "显没精神"), ("厚齐刘海", "压抑五官显幼稚"), ("过度油头", "显老气")],
                 "styling": "吹干头顶蓬松，少量发泥抓出纹理", "maintenance": "3-4周修剪两侧",
                 "colors": ["自然黑", "深棕", "冷茶色"]},
        "round": {"face_name": "圆脸", "face_desc": "可爱亲和，需要增加纵向高度拉长脸型",
                  "features": ["脸宽脸长接近", "下颌圆润", "颧骨较宽"],
                  "best_length": "顶部5-8cm",
                  "recommended": [("飞机头/上梳", "增加头顶高度拉长脸型", "适合日常/运动"),
                                 ("侧分上梳", "利落有型，拉长比例", "适合职场"),
                                 ("前刺碎发", "阳光精神，增加立体", "适合运动/休闲"),
                                 ("短寸+两侧渐变", "干净利落，弱化圆润感", "适合运动")],
                  "avoid": [("贴头皮齐刘海", "更显脸圆"), ("两侧过宽", "横向扩张"), ("中分长发", "暴露脸型")],
                  "styling": "头顶吹高蓬松，两侧收紧渐变", "maintenance": "2-3周修剪两侧",
                  "colors": ["自然黑", "深棕"]},
        "square": {"face_name": "方脸", "face_desc": "硬朗阳刚，适合利落发型",
                   "features": ["下颌骨明显", "额头宽阔", "脸部线条硬朗"],
                   "best_length": "3-6cm",
                   "recommended": [("短寸/圆寸", "硬汉风格，突出轮廓", "适合运动/日常"),
                                  ("侧分上梳", "利落成熟，搭配下颌线", "适合职场"),
                                  ("渐变短发", "干净利落，现代感", "适合日常/通勤"),
                                  ("微侧分碎发", "柔和但不失阳刚", "适合约会")],
                   "avoid": [("长发遮脸", "掩盖硬朗优势"), ("厚重刘海", "压抑五官"), ("蓬松爆炸头", "头部比例失调")],
                   "styling": "保持两侧干净利落，顶部微抓纹理", "maintenance": "2-3周修剪",
                   "colors": ["自然黑", "深棕"]},
        "long": {"face_name": "长脸", "face_desc": "纵向偏长，需要横向拓宽平衡",
                 "features": ["脸长明显大于脸宽", "额头偏高", "下巴偏长"],
                 "best_length": "3-5cm",
                 "recommended": [("齐刘海碎发", "缩短额头比例", "适合日常/校园"),
                                ("侧分微卷", "增加横向宽度", "适合约会/休闲"),
                                ("纹理烫+刘海", "柔和额头线条", "适合文艺/日常"),
                                ("短侧分+微刘海", "平衡纵向比例", "适合通勤")],
                 "avoid": [("上梳飞机头", "更显脸长"), ("短寸无刘海", "暴露脸长"), ("头顶过度蓬松", "纵向延伸")],
                 "styling": "刘海遮额头，避免头顶过高", "maintenance": "3-4周修剪",
                 "colors": ["深棕", "暖茶色", "栗色"]},
        "heart": {"face_name": "心形脸", "face_desc": "额头宽下巴尖，需要平衡上下",
                  "features": ["额头较宽", "下巴尖", "颧骨突出"],
                  "best_length": "3-6cm",
                  "recommended": [("侧分上梳", "修饰额头宽度", "适合职场/商务"),
                                 ("微分碎盖", "柔和额头，增加层次", "适合日常/校园"),
                                 ("纹理烫", "增加发量感和质感", "适合约会"),
                                 ("短侧分", "利落修饰额头", "适合通勤")],
                  "avoid": [("两侧推光+顶部高", "上重下轻"), ("无刘海露额头", "暴露宽额头"), ("超短寸", "无修饰")],
                  "styling": "侧分刘海修饰额头，两侧不要推太短", "maintenance": "3-4周修剪",
                  "colors": ["自然黑", "深棕", "冷茶色"]},
        "diamond": {"face_name": "菱形脸", "face_desc": "颧骨突出，需要柔和两侧",
                    "features": ["颧骨最宽", "额头窄", "下巴尖"],
                    "best_length": "3-7cm",
                    "recommended": [("微分碎盖", "增加额头宽度感", "适合日常/校园"),
                                   ("侧分纹理烫", "柔和颧骨", "适合约会/休闲"),
                                   ("微卷侧分", "增加两侧丰满感", "适合通勤"),
                                   ("蓬松微卷", "平衡颧骨突出", "适合文艺")],
                    "avoid": [("两侧推光", "突出颧骨"), ("贴头皮", "暴露颧骨宽度"), ("高上梳", "暴露额头窄")],
                    "styling": "两侧保持一定长度包裹颧骨，顶部微蓬松", "maintenance": "3-4周修剪",
                    "colors": ["深棕", "冷茶色", "亚麻棕"]},
    },
}

STYLE_THEMES = {
    "韩系轻潮": {"name": "韩系轻潮焕新", "name_en": "Korean Clean Street Reset",
                "desc": "以干净利落为基础，融合韩式简约与日式街头感，打造适合日常多场景穿着的清爽有质感造型。",
                "keywords": ["利落", "层次", "质感", "清爽"],
                "color_palette": {"main_60": [("炭灰", "#3D3D3D"), ("米白", "#F5F0E8"), ("橄榄绿", "#5C6B4F")],
                                 "support_30": [("牛仔蓝", "#4A6B8A"), ("卡其灰", "#A89F91")],
                                 "accent_10": [("金属银", "#A8A8A8")]},
                "materials": [("纯棉", "舒适透气", "#F5F0E8"), ("尼龙", "挺括耐磨", "#E8E0D0"), ("牛仔", "经典耐穿", "#4A6B8A"), ("针织", "柔软亲肤", "#D4C5B0"), ("皮革", "质感高级", "#5C4033")],
                "silhouette_rules": ["上短下长，优化身材比例", "外松内紧，保持松弛有度", "肩部合身不塌", "裤装垂坠感拉长腿线", "整体干净利落，宽松但有型"],
                "looks": [("LOOK 01", "日常通勤", "深色短外套+深色西裤", "简约利落干练"), ("LOOK 02", "周末出街", "牛仔外套+白色休闲裤", "松弛有度层次丰富"), ("LOOK 03", "约会漫步", "米色针织外套+深色长裤", "温柔质感干净高级")],
                "key_pieces": [("短款夹克", "挺括有型"), ("质感T恤", "干净百搭"), ("直筒西裤", "垂坠显腿长"), ("斜挎包", "实用有型"), ("复古运动鞋", "质感加分"), ("银色项链", "精致点缀")],
                "detail_notes": ["领口干净不拖沓", "层次丰富内+外", "裤长盖鞋面自然垂坠", "配饰项链+包提升精致感", "外套长度及腰优化比例", "鞋子复古款提升整体质感"],
                "issues_before": ["版型宽松没型", "颜色单调", "缺乏层次感", "缺少配饰", "整体不够精致"],
                "summary": "通过廓形优化、色彩升级和细节搭配，在保留个人气质的同时，让整体造型更有层次感和质感。风格更明确，形象更帅气，轻松驾驭不同场合，展现更自信迷人的自己。"},
    "日系极简": {"name": "日系极简主义", "name_en": "Japanese Minimalist Style",
                "desc": "以无印良品风格为基调，追求自然、舒适、低调的质感，用极简的线条和中性色调打造高级感。",
                "keywords": ["极简", "自然", "舒适", "低调"],
                "color_palette": {"main_60": [("米白", "#F5F0E8"), ("深灰", "#4A4A4A"), ("藏青", "#2C3E50")],
                                 "support_30": [("亚麻色", "#C4A882"), ("燕麦色", "#D4C5B0")],
                                 "accent_10": [("深棕", "#5C4033")]},
                "materials": [("亚麻", "自然透气", "#C4A882"), ("纯棉", "亲肤舒适", "#F5F0E8"), ("羊毛", "温暖质感", "#8B7D6B"), ("帆布", "休闲耐用", "#D4C5B0"), ("棉麻混纺", "轻盈垂坠", "#E8E0D0")],
                "silhouette_rules": ["宽松直筒廓形", "自然垂坠不紧绷", "层次感通过材质差异体现", "裤装以阔腿/直筒为主", "整体留白感，不过度装饰"],
                "looks": [("LOOK 01", "日常通勤", "亚麻衬衫+阔腿裤", "自然清爽"), ("LOOK 02", "周末出街", "棉麻T恤+直筒裙/裤", "松弛自在"), ("LOOK 03", "文艺聚会", "针织开衫+棉质长裙/裤", "温婉知性")],
                "key_pieces": [("亚麻衬衫", "自然透气"), ("阔腿裤", "垂坠有型"), ("针织开衫", "温柔层次"), ("帆布托特包", "休闲实用"), ("简约平底鞋", "舒适百搭"), ("细框眼镜", "文艺点缀")],
                "detail_notes": ["领口自然微敞", "材质混搭增加层次", "裤长自然堆叠", "包包简约大容量", "鞋子低跟舒适", "配饰少而精"],
                "issues_before": ["颜色过于鲜艳", "版型紧身不自然", "装饰过多", "风格不统一", "缺乏质感"],
                "summary": "去除多余装饰，回归服装本质。用自然材质和中性色调打造舒适有质感的日常造型，展现从容自信的生活态度。"},
    "美式复古": {"name": "美式复古潮流", "name_en": "American Vintage Trend",
                "desc": "融合90年代美式街头元素，用牛仔、工装、运动等经典单品，打造有态度的复古潮流感。",
                "keywords": ["复古", "街头", "态度", "经典"],
                "color_palette": {"main_60": [("牛仔蓝", "#4A6B8A"), ("军绿", "#4B5320"), ("炭灰", "#3D3D3D")],
                                 "support_30": [("砖红", "#A0522D"), ("卡其", "#C4A882")],
                                 "accent_10": [("亮橙", "#FF6B35")]},
                "materials": [("牛仔", "经典耐穿", "#4A6B8A"), ("工装布", "硬朗耐磨", "#4B5320"), ("摇粒绒", "温暖复古", "#8B7D6B"), ("皮革", "质感态度", "#5C4033"), ("针织卫衣", "舒适休闲", "#A89F91")],
                "silhouette_rules": ["宽松Oversize廓形", "叠穿增加层次感", "工装裤/阔腿裤为主", "外套以夹克/卫衣为主", "整体粗犷有态度"],
                "looks": [("LOOK 01", "日常出街", "复古卫衣+工装裤", "休闲有态度"), ("LOOK 02", "周末聚会", "牛仔外套+直筒牛仔裤", "经典复古"), ("LOOK 03", "音乐节", "印花T恤+工装短裤", "活力街头")],
                "key_pieces": [("复古卫衣", "舒适百搭"), ("工装裤", "硬朗有型"), ("牛仔夹克", "经典不过时"), ("帆布双肩包", "实用街头"), ("复古板鞋", "质感加分"), ("棒球帽", "街头点缀")],
                "detail_notes": ["领口微敞显随性", "叠穿T恤露出下摆", "裤脚微卷显利落", "配饰增加街头感", "鞋子复古款提升整体", "帽子增加造型感"],
                "issues_before": ["风格过于正式", "颜色单调乏味", "缺乏个性", "没有层次", "不够有态度"],
                "summary": "用复古单品和街头元素打造有态度的造型，保留个人特色的同时增加时尚感和辨识度。"},
    "通勤高级感": {"name": "通勤高级感", "name_en": "Office Chic Upgrade",
                  "desc": "以职场通勤为基础，用高级面料和剪裁提升整体质感，打造干练又不失魅力的职场形象。",
                  "keywords": ["干练", "高级", "专业", "优雅"],
                  "color_palette": {"main_60": [("藏青", "#2C3E50"), ("米白", "#F5F0E8"), ("炭灰", "#3D3D3D")],
                                   "support_30": [("酒红", "#722F37"), ("驼色", "#A78B6A")],
                                   "accent_10": [("金色", "#B8860B")]},
                  "materials": [("精纺羊毛", "挺括高级", "#2C3E50"), ("真丝", "光泽优雅", "#F5F0E8"), ("西装面料", "专业干练", "#3D3D3D"), ("雪纺", "轻盈飘逸", "#E8E0D0"), ("皮革", "质感点缀", "#5C4033")],
                  "silhouette_rules": ["合身剪裁不紧身", "腰线明确优化比例", "外套以西装/风衣为主", "裤装/裙装以直筒/A字为主", "整体利落有气场"],
                  "looks": [("LOOK 01", "重要会议", "西装套装+真丝衬衫", "专业干练"), ("LOOK 02", "日常办公", "针织衫+直筒裤", "优雅舒适"), ("LOOK 03", "商务休闲", "风衣+连衣裙/衬衫+西裤", "利落有型")],
                  "key_pieces": [("剪裁西装", "挺括专业"), ("真丝衬衫", "光泽高级"), ("直筒西裤", "利落显腿长"), ("皮质公文包", "专业质感"), ("尖头鞋/乐福鞋", "干练优雅"), ("简约手表", "精致点缀")],
                  "detail_notes": ["领口挺括不软塌", "腰线明确显比例", "裤长及鞋面干净利落", "包包专业有质感", "鞋子尖头显气场", "配饰少而精"],
                  "issues_before": ["过于休闲不够专业", "颜色花哨不沉稳", "版型不合身", "缺乏质感", "整体不够利落"],
                  "summary": "用高级面料和精准剪裁打造专业有气场的职场形象，在保持个人风格的同时提升整体质感和专业度。"},
    "温柔知性": {"name": "温柔知性风", "name_en": "Gentle Intellectual Style",
                "desc": "以柔和色调和优雅剪裁为核心，打造温婉知性、有书卷气的女性造型，适合日常和约会场景。",
                "keywords": ["温柔", "知性", "优雅", "书卷气"],
                "color_palette": {"main_60": [("奶茶色", "#D4BFA4"), ("柔粉", "#D4A495"), ("米白", "#F5F0E8")],
                                 "support_30": [("灰蓝", "#7890A0"), ("薰衣草", "#9B8AA5")],
                                 "accent_10": [("玫瑰金", "#B76E79")]},
                "materials": [("针织", "柔软温暖", "#D4BFA4"), ("雪纺", "轻盈飘逸", "#F5F0E8"), ("丝绒", "优雅质感", "#722F37"), ("棉麻", "自然舒适", "#C4A882"), ("缎面", "光泽温柔", "#E8E0D0")],
                "silhouette_rules": ["A字/直筒廓形为主", "柔软面料自然垂坠", "裙装以中长款为主", "外套以针织开衫/风衣为主", "整体温柔有女人味"],
                "looks": [("LOOK 01", "日常通勤", "针织衫+A字裙", "温柔知性"), ("LOOK 02", "周末约会", "碎花连衣裙+针织开衫", "甜美优雅"), ("LOOK 03", "文艺聚会", "雪纺衬衫+直筒裤", "清新书卷")],
                "key_pieces": [("针织开衫", "温柔百搭"), ("A字裙", "优雅显瘦"), ("碎花连衣裙", "甜美浪漫"), ("皮质斜挎包", "精致实用"), ("玛丽珍鞋/平底鞋", "温柔优雅"), ("珍珠耳环", "精致点缀")],
                "detail_notes": ["领口柔和不尖锐", "裙长过膝显优雅", "面料柔软有垂坠", "包包小巧精致", "鞋子低跟温柔", "配饰珍珠/细链"],
                "issues_before": ["风格过于硬朗", "颜色暗沉不温柔", "版型过于宽松", "缺乏女性气质", "整体不够精致"],
                "summary": "用柔和色调和优雅剪裁打造温婉知性的造型，展现女性柔美气质的同时保持日常实穿性。"},
}

# ==================== 交互模块 ====================
class AIImageDiagnosis:
    """AI 交互式形象诊断"""
    
    def __init__(self, api_key: str):
        from openai import OpenAI
        self.client = OpenAI(api_key=api_key)
        self.photo_path = None
        self.photo_base64 = None
        self.analysis_result = {}
    
    def setup_photo(self, photo_path: str):
        """设置照片"""
        self.photo_path = Path(photo_path)
        if not self.photo_path.exists():
            raise FileNotFoundError(f"照片不存在: {photo_path}")
        with open(self.photo_path, "rb") as f:
            self.photo_base64 = base64.b64encode(f.read()).decode()
        print(f"✅ 照片加载成功: {photo_path}")
    
    def analyze_with_gpt4o(self) -> Dict:
        """GPT-4o Vision 自动分析照片"""
        print("\n🔍 正在使用 GPT-4o 分析照片...")
        
        system_prompt = """你是一位专业的形象设计师和色彩诊断师。请分析上传的照片，严格按照以下 JSON 格式返回分析结果：

{
  "gender": "female 或 male",
  "face_shape": "oval 或 round 或 square 或 long 或 heart 或 diamond",
  "face_shape_name": "中文脸型名称（鹅蛋脸/圆脸/方脸/长脸/心形脸/菱形脸）",
  "face_features": ["特征1", "特征2", "特征3"],
  "undertone": "暖 或 冷 或 暖中性 或 冷中性",
  "value": "浅 或 中 或 中深 或 深",
  "saturation": "柔和 或 明亮 或 中 或 中高 或 高 或 极高",
  "contrast": "低 或 中 或 中高 或 高 或 极高",
  "hairstyle_features": {
    "hair_density": "偏少 或 中等 或 偏多",
    "hair_texture": "细软 或 中等 或 粗硬",
    "natural_wave": "直发 或 轻微自然卷 或 明显卷曲",
    "forehead_ratio": "偏高 或 适中 或 偏低",
    "current_length": "超短 或 短 或 中短 或 中长 或 长"
  },
  "facial_observations": {
    "眉毛": ["观察1", "观察2"],
    "眼部": ["观察1", "观察2"],
    "鼻部": ["观察1", "观察2"],
    "面部轮廓": ["观察1", "观察2"],
    "唇部": ["观察1", "观察2"],
    "皮肤": ["观察1", "观察2"]
  }
}

请基于专业色彩诊断标准（12季型）和面部比例分析进行判断。只返回JSON，不要其他内容。"""

        with open(self.photo_path, "rb") as f:
            image_data = base64.b64encode(f.read()).decode()
        
        response = self.client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {"role": "system", "content": system_prompt},
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": "请分析这张照片，返回 JSON 格式的形象诊断结果。"},
                        {
                            "type": "image_url",
                            "image_url": {"url": f"data:image/jpeg;base64,{image_data}"}
                        }
                    ]
                }
            ],
            temperature=0.3,
            max_tokens=1000
        )
        
        try:
            result_text = response.choices[0].message.content
            # 清理可能存在的 markdown 代码块
            if "```" in result_text:
                result_text = result_text.split("```")[1]
                if result_text.startswith("json"):
                    result_text = result_text[4:]
                result_text = result_text.strip()
            
            analysis = json.loads(result_text)
            print(f"✅ GPT-4o 分析完成！")
            print(f"   性别: {analysis['gender']} | 脸型: {analysis['face_shape_name']}")
            print(f"   季型参数: {analysis['undertone']}调 {analysis['value']}明 {analysis['saturation']}彩")
            return analysis
        except Exception as e:
            print(f"⚠️ JSON 解析失败，使用默认值: {e}")
            return self._default_analysis()
    
    def _default_analysis(self) -> Dict:
        """默认分析结果"""
        return {
            "gender": "female",
            "face_shape": "oval",
            "face_shape_name": "鹅蛋脸",
            "face_features": ["比例匀称", "下颌线条流畅", "额头适中"],
            "undertone": "暖中性",
            "value": "中",
            "saturation": "柔和",
            "contrast": "中",
            "hairstyle_features": {"hair_density": "中等", "hair_texture": "中等", "natural_wave": "轻微自然卷", "forehead_ratio": "适中", "current_length": "中短"},
            "facial_observations": {
                "眉毛": ["眉型自然", "眉尾清晰"],
                "眼部": ["眼神柔和", "双眼皮自然"],
                "鼻部": ["鼻梁适中", "鼻头圆润"],
                "面部轮廓": ["下颌线流畅", "面部比例协调"],
                "唇部": ["唇形自然", "唇色均匀"],
                "皮肤": ["肤质细腻", "肤色均匀"]
            }
        }
    
    def generate_after_image_gpt_image2(self, prompt: str) -> Optional[str]:
        """使用 GPT Image 2 生成 After 效果图"""
        print(f"\n🎨 正在使用 GPT Image 2 生成效果图: {prompt[:50]}...")
        
        try:
            response = self.client.images.generate(
                model="gpt-image-2-2026-04-21",
                prompt=prompt,
                image=self.photo_base64,
                size="1024x1024",
                quality="high"
            )
            
            if response.data and response.data[0].url:
                import requests
                img_url = response.data[0].url
                print(f"✅ GPT Image 2 生成成功: {img_url}")
                
                # 下载图片
                img_data = requests.get(img_url).content
                after_base64 = base64.b64encode(img_data).decode()
                
                # 保存到本地
                after_path = OUTPUT_DIR / f"after_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
                with open(after_path, "wb") as f:
                    f.write(img_data)
                print(f"✅ After 图片已保存: {after_path}")
                
                return after_base64
        except Exception as e:
            print(f"⚠️ GPT Image 2 生成失败: {e}")
            print("   将使用原图代替")
            return self.photo_base64
        
        return self.photo_base64
    
    def run_full_diagnosis(self, user_name: str = "用户", generate_after: bool = True) -> Dict:
        """运行完整5合1诊断"""
        # 1. AI 分析
        ai_analysis = self.analyze_with_gpt4o()
        self.analysis_result = ai_analysis
        
        gender = ai_analysis.get("gender", "female")
        face_shape = ai_analysis.get("face_shape", "oval")
        undertone = ai_analysis.get("undertone", "暖中性")
        value = ai_analysis.get("value", "中")
        saturation = ai_analysis.get("saturation", "柔和")
        contrast = ai_analysis.get("contrast", "中")
        facial_obs = ai_analysis.get("facial_observations", {})
        
        # 判定季型
        season = self._determine_season(undertone, value, saturation, contrast)
        
        # 2. 生成 After 效果图
        after_base64 = self.photo_base64
        if generate_after:
            # 发型生成 prompt
            hair_data = HAIRSTYLE_DATA.get(gender, HAIRSTYLE_DATA["female"])
            face_data = hair_data.get(face_shape, hair_data["oval"])
            best_hair = face_data["recommended"][0][0] if face_data["recommended"] else "自然发型"
            
            hair_prompt = (
                f"Professional photo of the same person with a new hairstyle: {best_hair}. "
                f"Clean, well-styled hair with volume on top, neat sides. "
                f"Same face, same expression, same lighting. High quality, photorealistic."
            )
            after_base64 = self.generate_after_image_gpt_image2(hair_prompt)
            time.sleep(2)  # 等待一下
            
            # 穿搭生成 prompt
            style_map = {
                "春暖": "韩系轻潮", "春浅": "温柔知性", "春亮": "韩系轻潮",
                "夏浅": "日系极简", "夏柔": "温柔知性", "夏冷": "通勤高级感",
                "秋柔": "韩系轻潮", "秋深": "美式复古", "秋暖": "美式复古",
                "冬冷": "通勤高级感", "冬深": "通勤高级感", "冬亮": "韩系轻潮",
            }
            theme_name = style_map.get(season, "韩系轻潮")
            theme = STYLE_THEMES[theme_name]
            main_color = theme["color_palette"]["main_60"][0][0]
            
            outfit_prompt = (
                f"Professional photo of the same person wearing a stylish {theme_name} outfit. "
                f"Colors: {main_color} tones. Clean silhouette, layered, well-fitted. "
                f"Same face, same expression, same lighting. High quality, photorealistic."
            )
            # 可以再生成一张穿搭图，这里先生成发型图
            time.sleep(2)
        
        # 3. 生成报告数据
        analysis = {
            "season": season,
            "user_name": user_name,
            "timestamp": datetime.datetime.now().isoformat(),
            "gender": gender,
            "face_shape": face_shape,
            "facial": {
                "observations": facial_obs,
                "suggestions": self._generate_suggestions(facial_obs),
                "priorities": {
                    "priority": ["眼部", "皮肤管理", "轮廓线"],
                    "can_try": ["鼻部修饰", "唇部优化", "眉毛优化"],
                    "can_evaluate": ["口周改善", "肤色均匀"],
                    "high_caution": ["骨相类项目", "明显侵入性手术"],
                }
            }
        }
        
        # 4. 生成 HTML 报告
        results = {}
        ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # 色彩诊断卡
        results["color_card"] = self._generate_color_report(user_name, self.photo_base64, analysis)
        # 综合形象报告
        results["image_report"] = self._generate_image_report(user_name, self.photo_base64, analysis)
        # 五官美学报告
        results["facial_report"] = self._generate_facial_report(user_name, self.photo_base64, analysis, after_base64)
        # 衣品升级报告
        results["style_report"] = self._generate_style_report(user_name, self.photo_base64, analysis, after_base64)
        # 发型报告
        results["hairstyle_report"] = self._generate_hairstyle_report(user_name, self.photo_base64, analysis, gender, face_shape, after_base64)
        
        # 保存数据
        data_path = OUTPUT_DIR / f"analysis_data_{user_name}_{ts}.json"
        with open(data_path, "w", encoding="utf-8") as f:
            json.dump({**analysis, "ai_raw": ai_analysis}, f, ensure_ascii=False, indent=2)
        results["data"] = str(data_path)
        
        return results
    
    def _determine_season(self, undertone, value, saturation, contrast) -> str:
        undertone_map = {"暖": "warm", "冷": "cool", "暖中性": "warm_neutral", "冷中性": "cool_neutral"}
        value_map = {"浅": "light", "中": "medium", "中深": "medium_deep", "深": "deep"}
        sat_map = {"明亮": "bright", "柔和": "soft", "中": "medium", "中高": "medium_high", "高": "high", "极高": "very_high"}
        contrast_map = {"低": "low", "中": "medium", "中高": "medium_high", "高": "high", "极高": "very_high"}
        u = undertone_map.get(undertone, undertone)
        v = value_map.get(value, value)
        s = sat_map.get(saturation, saturation)
        c = contrast_map.get(contrast, contrast)
        
        if u in ["warm", "warm_neutral"]:
            if v == "light": return "春浅"
            elif s == "high" and c in ["high", "medium_high"]: return "春亮"
            elif v == "deep" or s in ["high", "medium_high"]:
                if v == "deep": return "秋深"
                else: return "秋暖"
            else: return "秋柔"
        else:
            if v == "light": return "夏浅"
            elif v == "deep" and s in ["high", "medium_high", "very_high"]: return "冬深"
            elif s in ["very_high", "high"] and c in ["high", "very_high"]:
                return "冬亮" if s == "very_high" else "冬冷"
            elif s in ["soft", "medium"] and v in ["medium", "medium_deep"]: return "夏柔"
            elif c in ["high", "medium_high"]: return "冬冷"
            else: return "夏冷"
    
    def _generate_suggestions(self, observations: Dict) -> Dict:
        suggestions = {}
        for key, obs_list in observations.items():
            if key == "眉毛": suggestions[key] = ["自然雾眉塑形", "调整眉头/眉尾比例"]
            elif key == "眼部": suggestions[key] = ["加强眼部打底", "睫毛卷翘增加神采"]
            elif key == "鼻部": suggestions[key] = ["修容打造立体感", "高光提亮鼻梁"]
            elif key == "面部轮廓": suggestions[key] = ["修容塑造轮廓", "提拉按摩手法"]
            elif key == "唇部": suggestions[key] = ["唇线笔勾勒轮廓", "唇部护理去角质"]
            elif key == "皮肤": suggestions[key] = ["均匀底妆打底", "定期去角质+防晒"]
            else: suggestions[key] = ["专业面诊评估"]
        return suggestions
    
    # ==================== 报告生成（与 v3.0 一致，略）====================
    def _generate_color_report(self, user_name, photo_base64, analysis):
        """生成色彩诊断卡"""
        season_data = COLOR_SEASONS.get(analysis["season"], COLOR_SEASONS["秋柔"])
        season_key = analysis["season"]
        recommended_html = "".join(f'<div class="color-swatch"><div style="background-color:{hex};width:56px;height:44px;border-radius:6px;border:1px solid rgba(0,0,0,0.08)"></div><span style="font-size:9px;color:#6B5B4B;margin-top:3px;text-align:center;display:block">{name}</span><span style="font-size:8px;color:#A09080;font-family:monospace">{hex}</span></div>' for name, hex in season_data.get("recommended", [])[:15])
        avoid_html = "".join(f'<div class="color-swatch" style="position:relative;opacity:0.7"><div style="background-color:{hex};width:56px;height:44px;border-radius:6px;border:1px solid rgba(0,0,0,0.08)"></div><span style="font-size:9px;color:#6B5B4B;margin-top:3px;text-align:center;display:block">{name}</span><span style="font-size:8px;color:#A09080;font-family:monospace">{hex}</span><div style="position:absolute;top:12px;left:12px;right:12px;bottom:12px;border:2px solid #C0392B;border-radius:6px"></div></div>' for name, hex in season_data.get("avoid", [])[:6])
        
        html = f'''<!DOCTYPE html><html lang="zh-CN"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>四季色彩诊断卡 - {user_name}</title>
<style>* {{ margin:0; padding:0; box-sizing:border-box; }} body {{ font-family:"PingFang SC","Hiragino Sans GB","Microsoft YaHei",sans-serif; background:#F5EDE4; color:#3D2B1F; max-width:860px; margin:0 auto; padding:20px; line-height:1.6; }} .header {{ text-align:center; padding:30px 20px 20px; }} .header h1 {{ font-size:28px; letter-spacing:4px; color:#6B4226; font-weight:300; }} .header h2 {{ font-size:14px; color:#A08060; font-weight:400; letter-spacing:2px; margin-top:4px; }} .section {{ background:#FFFDF8; border-radius:16px; padding:24px; margin:16px 0; box-shadow:0 2px 12px rgba(107,66,38,0.06); }} .section-title {{ font-size:16px; color:#6B4226; font-weight:600; margin-bottom:16px; padding-bottom:8px; border-bottom:1px solid #EDE0D0; letter-spacing:1px; }} .profile-row {{ display:flex; gap:20px; align-items:flex-start; }} .photo-box {{ width:200px; height:260px; border-radius:12px; overflow:hidden; background:#F0E6D6; display:flex; align-items:center; justify-content:center; border:2px solid #EDE0D0; flex-shrink:0; }} .photo-box img {{ width:100%; height:100%; object-fit:cover; }} .info-panel {{ flex:1; }} .info-table {{ width:100%; border-collapse:collapse; margin:12px 0; }} .info-table td {{ padding:6px 12px; font-size:13px; border-bottom:1px solid #F0E6D6; }} .info-table td:first-child {{ color:#8B7355; font-weight:500; width:90px; }} .season-badge {{ display:inline-block; background:#6B4226; color:#FFF; padding:4px 16px; border-radius:20px; font-size:14px; letter-spacing:2px; margin:8px 0; }} .keywords {{ display:flex; gap:8px; flex-wrap:wrap; margin:12px 0; }} .keyword {{ background:#F5EDE4; padding:4px 14px; border-radius:16px; font-size:12px; color:#8B7355; }} .color-grid {{ display:flex; flex-wrap:wrap; gap:10px; }} .color-swatch {{ text-align:center; }} .desc {{ font-size:14px; color:#8B7355; font-style:italic; margin:8px 0; padding:8px 16px; background:#FAF5EF; border-radius:8px; border-left:3px solid #D4BFA4; }} .footer {{ text-align:center; padding:20px; color:#A09080; font-size:11px; border-top:1px solid #EDE0D0; margin-top:20px; }}
</style></head><body>
<div class="header"><h1>PERSONAL COLOR ANALYSIS</h1><h2>四季色彩诊断卡</h2></div>
<div class="section"><div class="profile-row"><div class="photo-box"><img src="data:image/jpeg;base64,{photo_base64}" alt="profile" onerror="this.style.display='none';this.parentElement.innerHTML='<span style=\'font-size:48px\'>👤</span>'"></div>
<div class="info-panel"><div class="season-badge">{season_key}</div><p style="font-size:15px;color:#6B4226;margin:8px 0">{season_data['subtype']}</p>
<table class="info-table"><tr><td>季型</td><td>{season_key}</td></tr><tr><td>亚型</td><td>{season_data['subtype']}</td></tr><tr><td>底调</td><td>{season_data['undertone']}</td></tr><tr><td>明度</td><td>{season_data['value']}</td></tr><tr><td>彩度</td><td>{season_data['saturation']}</td></tr><tr><td>对比度</td><td>{season_data['contrast']}</td></tr></table>
<div class="keywords">{"".join(f'<span class="keyword">{kw}</span>' for kw in season_data['keywords'])}</div>
<div class="desc">{season_data['desc']}</div></div></div></div>
<div class="section"><div class="section-title">推荐色 Recommended Colors</div><div class="color-grid">{recommended_html}</div></div>
<div class="section"><div class="section-title">⚠️ 避雷色 Colors to Avoid</div><div class="color-grid">{avoid_html}</div></div>
<div class="footer"><p>文府 AI 形象诊断系统 v4.0 · AI分析生成 · {datetime.datetime.now().strftime("%Y-%m-%d %H:%M")}</p></div>
</body></html>'''
        path = OUTPUT_DIR / f"color_card_{user_name}_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.html"
        with open(path, "w", encoding="utf-8") as f: f.write(html)
        return str(path)
    
    def _generate_image_report(self, user_name, photo_base64, analysis):
        """生成综合形象报告"""
        season_data = COLOR_SEASONS.get(analysis["season"], COLOR_SEASONS["秋柔"])
        html = f'''<!DOCTYPE html><html lang="zh-CN"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>个人形象诊断总报告 - {user_name}</title>
<style>* {{ margin:0; padding:0; box-sizing:border-box; }} body {{ font-family:"PingFang SC","Hiragino Sans GB","Microsoft YaHei",sans-serif; background:#F5EDE4; color:#3D2B1F; max-width:860px; margin:0 auto; padding:20px; line-height:1.6; }} .header {{ text-align:center; padding:30px 20px 16px; }} .header h1 {{ font-size:26px; letter-spacing:3px; color:#6B4226; font-weight:300; }} .header h2 {{ font-size:13px; color:#A08060; font-weight:400; letter-spacing:2px; margin-top:4px; }} .section {{ background:#FFFDF8; border-radius:16px; padding:24px; margin:16px 0; box-shadow:0 2px 12px rgba(107,66,38,0.06); }} .section-title {{ font-size:16px; color:#6B4226; font-weight:600; margin-bottom:16px; padding-bottom:8px; border-bottom:1px solid #EDE0D0; }} .profile-header {{ display:flex; gap:20px; align-items:center; }} .photo-circle {{ width:120px; height:120px; border-radius:50%; overflow:hidden; background:#F0E6D6; border:3px solid #D4BFA4; flex-shrink:0; }} .photo-circle img {{ width:100%; height:100%; object-fit:cover; }} .profile-info {{ flex:1; }} .season-tag {{ display:inline-block; background:#6B4226; color:#FFF; padding:4px 16px; border-radius:20px; font-size:14px; letter-spacing:2px; }} .styled-tags {{ display:flex; gap:8px; flex-wrap:wrap; margin:10px 0; }} .styled-tag {{ background:#F5EDE4; padding:4px 14px; border-radius:16px; font-size:12px; color:#8B7355; }} .color-row {{ display:flex; flex-wrap:wrap; gap:8px; margin:12px 0; }} .color-dot {{ width:40px; height:28px; border-radius:6px; border:1px solid rgba(0,0,0,0.08); }} .tips-grid {{ display:grid; grid-template-columns:repeat(auto-fill,minmax(240px,1fr)); gap:12px; }} .tip-card {{ background:#FAF5EF; border-radius:10px; padding:14px; border-left:3px solid #D4BFA4; }} .tip-card b {{ font-size:13px; color:#6B4226; }} .tip-card p {{ font-size:12px; color:#8B7355; margin-top:4px; }} .footer {{ text-align:center; padding:20px; color:#A09080; font-size:11px; border-top:1px solid #EDE0D0; margin-top:20px; }}
</style></head><body>
<div class="header"><h1>PERSONAL IMAGE REPORT</h1><h2>个人形象诊断总报告</h2></div>
<div class="section"><div class="profile-header"><div class="photo-circle"><img src="data:image/jpeg;base64,{photo_base64}" alt="profile" onerror="this.style.display='none'"></div>
<div class="profile-info"><div class="season-tag">{analysis['season']}</div><p style="font-size:15px;color:#6B4226;margin:8px 0">{season_data['subtype']}</p><p style="font-size:13px;color:#8B7355;font-style:italic">{season_data['desc']}</p></div></div></div>
<div class="section"><div class="section-title">风格关键词</div><div class="styled-tags">{"".join(f'<span class="styled-tag">{kw}</span>' for kw in season_data['keywords'])}</div></div>
<div class="section"><div class="section-title">推荐色板</div><div class="color-row">{"".join(f'<div class="color-dot" style="background:{hex}" title="{name}"></div>' for name, hex in season_data['recommended'][:12])}</div></div>
<div class="section"><div class="section-title">关键推荐</div><div class="tips-grid"><div class="tip-card"><b>🎨 色彩首选</b><p>暖色调：奶茶米、驼色、茶绿、陶土橘</p></div><div class="tip-card"><b>💍 金属首饰</b><p>选择{season_data['metal']}系列</p></div><div class="tip-card"><b>💇 发色推荐</b><p>{", ".join(season_data['hair'][:2])}</p></div><div class="tip-card"><b>💄 妆容风格</b><p>{season_data['makeup']}</p></div></div></div>
<div class="footer"><p>文府 AI 形象诊断系统 v4.0 · AI分析生成 · {datetime.datetime.now().strftime("%Y-%m-%d %H:%M")}</p></div>
</body></html>'''
        path = OUTPUT_DIR / f"image_report_{user_name}_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.html"
        with open(path, "w", encoding="utf-8") as f: f.write(html)
        return str(path)
    
    def _generate_facial_report(self, user_name, photo_base64, analysis, after_base64):
        """生成五官美学升级报告"""
        facial = analysis.get("facial", {})
        obs = facial.get("observations", {})
        obs_items = "".join(f'<li style="font-size:13px;color:#8B7355;margin:4px 0;padding-left:16px;position:relative"><span style="position:absolute;left:0;color:#C0392B">•</span>{obs}</li>' for feature, obs_list in obs.items() for obs in obs_list)
        html = f'''<!DOCTYPE html><html lang="zh-CN"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>AI五官美学升级报告 - {user_name}</title>
<style>* {{ margin:0; padding:0; box-sizing:border-box; }} body {{ font-family:"PingFang SC","Hiragino Sans GB","Microsoft YaHei",sans-serif; background:#F5F5F5; color:#2C3E50; max-width:860px; margin:0 auto; padding:20px; line-height:1.6; }} .header {{ text-align:center; padding:30px 20px 16px; background:#FFF; border-radius:16px; margin-bottom:16px; }} .header h1 {{ font-size:26px; color:#1B3A5C; font-weight:600; }} .header .sub {{ font-size:13px; color:#7F8C8D; margin-top:4px; }} .section {{ background:#FFF; border-radius:16px; padding:24px; margin:16px 0; box-shadow:0 2px 12px rgba(0,0,0,0.04); }} .section-title {{ font-size:16px; color:#1B3A5C; font-weight:600; margin-bottom:16px; padding-bottom:8px; border-bottom:2px solid #EBF0F4; }} .before-after {{ display:grid; grid-template-columns:1fr 1fr; gap:20px; }} .photo-box {{ border-radius:12px; overflow:hidden; background:#F0F0F0; aspect-ratio:3/4; display:flex; align-items:center; justify-content:center; border:2px solid #E0E0E0; position:relative; }} .photo-box img {{ width:100%; height:100%; object-fit:cover; }} .photo-label {{ position:absolute; bottom:12px; left:12px; padding:4px 12px; border-radius:6px; font-size:12px; font-weight:600; color:#FFF; }} .label-before {{ background:#7F8C8D; }} .label-after {{ background:#27AE60; }} .feature-list {{ list-style:none; padding:0; }} .priority-bar {{ display:flex; gap:12px; flex-wrap:wrap; }} .priority-card {{ flex:1; min-width:180px; background:#F8F9FA; border-radius:12px; padding:16px; border:1px solid #E8ECF0; }} .priority-card h4 {{ font-size:14px; margin-bottom:8px; }} .priority-card p {{ font-size:12px; color:#5D6D7E; }} .p-high {{ border-left:3px solid #27AE60; }} .p-high h4 {{ color:#27AE60; }} .p-try {{ border-left:3px solid #3498DB; }} .p-try h4 {{ color:#3498DB; }} .p-eval {{ border-left:3px solid #F39C12; }} .p-eval h4 {{ color:#F39C12; }} .p-caution {{ border-left:3px solid #E74C3C; }} .p-caution h4 {{ color:#E74C3C; }} .footer {{ text-align:center; padding:20px; color:#95A5A6; font-size:11px; border-top:1px solid #E8ECF0; margin-top:16px; }}
</style></head><body>
<div class="header"><h1>AI 五官美学升级报告</h1><div class="sub">Before & After Facial Aesthetic Upgrade Report</div></div>
<div class="section"><div class="before-after"><div class="photo-box"><img src="data:image/jpeg;base64,{photo_base64}" alt="Before" onerror="this.style.display='none'"><div class="photo-label label-before">BEFORE 原始状态</div></div>
<div class="photo-box"><img src="data:image/jpeg;base64,{after_base64}" alt="After" onerror="this.style.display='none'"><div class="photo-label label-after">AFTER 升级模拟后</div></div></div></div>
<div class="section"><div class="section-title">原始五官观察</div><ul class="feature-list">{obs_items}</ul></div>
<div class="section"><div class="section-title">优先级矩阵</div><div class="priority-bar">
<div class="priority-card p-high"><h4>✓ 优先改善</h4><p>眼部、皮肤管理、轮廓线</p></div>
<div class="priority-card p-try"><h4>🧪 可尝试</h4><p>鼻部修饰、唇部优化、眉毛优化</p></div>
<div class="priority-card p-eval"><h4>🔍 需评估</h4><p>口周改善、肤色均匀</p></div>
<div class="priority-card p-caution"><h4>⚠️ 高谨慎</h4><p>骨相类项目、明显侵入性手术</p></div>
</div></div>
<div class="footer"><p>⚠️ 本报告为美学评估与视觉方案，不替代医学诊断。</p><p>文府 AI 形象诊断系统 v4.0 · AI分析生成 · {datetime.datetime.now().strftime("%Y-%m-%d %H:%M")}</p></div>
</body></html>'''
        path = OUTPUT_DIR / f"facial_report_{user_name}_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.html"
        with open(path, "w", encoding="utf-8") as f: f.write(html)
        return str(path)
    
    def _generate_style_report(self, user_name, photo_base64, analysis, after_base64):
        """生成衣品升级改造报告"""
        season = analysis.get("season", "秋柔")
        style_map = {"春暖": "韩系轻潮", "春浅": "温柔知性", "春亮": "韩系轻潮", "夏浅": "日系极简", "夏柔": "温柔知性", "夏冷": "通勤高级感", "秋柔": "韩系轻潮", "秋深": "美式复古", "秋暖": "美式复古", "冬冷": "通勤高级感", "冬深": "通勤高级感", "冬亮": "韩系轻潮"}
        theme_name = style_map.get(season, "韩系轻潮")
        theme = STYLE_THEMES[theme_name]
        issues = "".join(f'<li style="font-size:12px;color:#8B7355;margin:4px 0;padding-left:16px;position:relative"><span style="position:absolute;left:0;color:#C0392B">✕</span>{i}</li>' for i in theme["issues_before"])
        upgrades = "".join(f'<li style="font-size:12px;color:#555;margin:4px 0;padding-left:16px;position:relative"><span style="position:absolute;left:0;color:#27AE60">✓</span>{u}</li>' for u in ["轮廓更利落", "比例更优化", "层次更完整", "配饰更精致", "整体更上镜", "风格更明确"])
        color_main = "".join(f'<div style="display:inline-flex;flex-direction:column;align-items:center;margin:6px"><div style="width:40px;height:40px;border-radius:50%;background:{hex};border:2px solid #E0E0E0"></div><span style="font-size:10px;color:#666;margin-top:4px">{name}</span></div>' for name, hex in theme["color_palette"]["main_60"])
        color_support = "".join(f'<div style="display:inline-flex;flex-direction:column;align-items:center;margin:6px"><div style="width:36px;height:36px;border-radius:50%;background:{hex};border:2px solid #E0E0E0"></div><span style="font-size:10px;color:#666;margin-top:4px">{name}</span></div>' for name, hex in theme["color_palette"]["support_30"])
        color_accent = "".join(f'<div style="display:inline-flex;flex-direction:column;align-items:center;margin:6px"><div style="width:32px;height:32px;border-radius:50%;background:{hex};border:2px solid #E0E0E0"></div><span style="font-size:10px;color:#666;margin-top:4px">{name}</span></div>' for name, hex in theme["color_palette"]["accent_10"])
        materials = "".join(f'<div style="display:flex;flex-direction:column;align-items:center;padding:8px"><div style="width:48px;height:36px;border-radius:6px;background:{color};border:1px solid #E0E0E0"></div><span style="font-size:11px;color:#333;margin-top:4px;font-weight:500">{name}</span><span style="font-size:9px;color:#999">{desc}</span></div>' for name, desc, color in theme["materials"])
        silhouette = "".join(f'<li style="font-size:12px;color:#555;margin:6px 0;padding-left:16px;position:relative"><span style="position:absolute;left:0;color:#27AE60">✓</span>{r}</li>' for r in theme["silhouette_rules"])
        looks = "".join(f'<div style="background:#F8F9FA;border-radius:10px;padding:12px;flex:1;min-width:140px"><div style="font-size:11px;color:#999;margin-bottom:4px">{lid}</div><div style="font-size:13px;color:#333;font-weight:500;margin-bottom:4px">{sc}</div><div style="font-size:11px;color:#666">{de}</div></div>' for lid, sc, de, _ in theme["looks"])
        pieces = "".join(f'<div style="display:flex;flex-direction:column;align-items:center;padding:8px"><div style="width:44px;height:44px;border-radius:8px;background:#F0F0F0;display:flex;align-items:center;justify-content:center;font-size:20px;margin-bottom:4px">👔</div><span style="font-size:11px;color:#333;font-weight:500">{n}</span><span style="font-size:9px;color:#999">{d}</span></div>' for n, d in theme["key_pieces"])
        details = "".join(f'<div style="font-size:11px;color:#666;margin:3px 0">{str(i+1).zfill(2)}. {n}</div>' for i, n in enumerate(theme["detail_notes"]))
        
        html = f'''<!DOCTYPE html><html lang="zh-CN"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>AI 衣品升级改造报告 - {user_name}</title>
<style>* {{ margin:0; padding:0; box-sizing:border-box; }} body {{ font-family:"PingFang SC","Hiragino Sans GB","Microsoft YaHei",sans-serif; background:#F5F5F5; color:#2C3E50; max-width:860px; margin:0 auto; padding:20px; line-height:1.6; }} .header {{ text-align:center; padding:30px 20px 16px; background:#FFF; border-radius:16px; margin-bottom:16px; }} .header h1 {{ font-size:26px; color:#1B3A5C; font-weight:600; }} .header .sub {{ font-size:13px; color:#7F8C8D; margin-top:4px; }} .header .slogan {{ font-size:18px; color:#3498DB; margin-top:8px; font-style:italic; }} .section {{ background:#FFF; border-radius:16px; padding:24px; margin:16px 0; box-shadow:0 2px 12px rgba(0,0,0,0.04); }} .section-title {{ font-size:16px; color:#1B3A5C; font-weight:600; margin-bottom:16px; padding-bottom:8px; border-bottom:2px solid #EBF0F4; }} .theme-box {{ background:#EBF5FB; border-radius:10px; padding:16px; margin:12px 0; border-left:3px solid #3498DB; }} .theme-box h3 {{ font-size:15px; color:#2C3E50; margin-bottom:4px; }} .theme-box p {{ font-size:12px; color:#5D6D7E; }} .before-after {{ display:grid; grid-template-columns:1fr 1fr; gap:20px; }} .photo-box {{ border-radius:12px; overflow:hidden; background:#F0F0F0; aspect-ratio:3/4; display:flex; align-items:center; justify-content:center; border:2px solid #E0E0E0; position:relative; }} .photo-box img {{ width:100%; height:100%; object-fit:cover; }} .photo-label {{ position:absolute; bottom:12px; left:12px; padding:4px 12px; border-radius:6px; font-size:12px; font-weight:600; color:#FFF; }} .label-before {{ background:#7F8C8D; }} .label-after {{ background:#27AE60; }} .color-section {{ margin:12px 0; }} .color-section h4 {{ font-size:13px; color:#555; margin-bottom:8px; }} .material-row {{ display:flex; flex-wrap:wrap; gap:8px; }} .silhouette-list {{ list-style:none; padding:0; }} .looks-row {{ display:flex; gap:12px; flex-wrap:wrap; }} .pieces-row {{ display:flex; flex-wrap:wrap; gap:8px; }} .upgrade-list {{ list-style:none; padding:0; }} .issue-list {{ list-style:none; padding:0; }} .summary-box {{ background:#F8F9FA; border-radius:10px; padding:16px; margin:12px 0; border-left:3px solid #27AE60; }} .summary-box p {{ font-size:13px; color:#555; }} .footer {{ text-align:center; padding:20px; color:#95A5A6; font-size:11px; border-top:1px solid #E8ECF0; margin-top:16px; }}
</style></head><body>
<div class="header"><h1>AI 衣品升级改造报告</h1><div class="sub">Before & After Style Upgrade Report</div><div class="slogan">更有型 · 更时髦 · 更上镜</div></div>
<div class="section"><div class="theme-box"><h3>01 风格主题 / STYLE THEME</h3><h3>{theme['name']} / {theme['name_en']}</h3><p>{theme['desc']}</p></div></div>
<div class="section"><div class="section-title">02 核心变化点 / KEY UPGRADES</div><div style="display:grid;grid-template-columns:repeat(3,1fr);gap:12px">{"".join(f'<div style="background:#F8F9FA;border-radius:8px;padding:12px;text-align:center"><div style="font-size:11px;color:#27AE60;font-weight:500">✓</div><div style="font-size:12px;color:#333;margin-top:4px">{u}</div></div>' for u in ["轮廓更利落", "比例更优化", "层次更完整", "配饰更精致", "整体更上镜", "风格更明确"])}</div></div>
<div class="section"><div class="before-after"><div><div class="photo-box"><img src="data:image/jpeg;base64,{photo_base64}" alt="Before" onerror="this.style.display='none'"><div class="photo-label label-before">BEFORE 改造前</div></div><div style="margin-top:12px"><div style="font-size:13px;color:#C0392B;font-weight:500;margin-bottom:8px">基础问题 / Issues</div><ul class="issue-list">{issues}</ul></div></div><div><div class="photo-box"><img src="data:image/jpeg;base64,{after_base64}" alt="After" onerror="this.style.display='none'"><div class="photo-label label-after">AFTER 改造后</div></div><div style="margin-top:12px"><div style="font-size:13px;color:#27AE60;font-weight:500;margin-bottom:8px">STYLE UPGRADE</div><ul class="upgrade-list">{upgrades}</ul></div></div></div></div>
<div class="section"><div class="section-title">03 色系选择 / COLOR PALETTE</div><div class="color-section"><h4>主色 (60%)</h4><div style="display:flex;flex-wrap:wrap;gap:8px">{color_main}</div></div><div class="color-section"><h4>辅色 (30%)</h4><div style="display:flex;flex-wrap:wrap;gap:8px">{color_support}</div></div><div class="color-section"><h4>点缀色 (10%)</h4><div style="display:flex;flex-wrap:wrap;gap:8px">{color_accent}</div></div></div>
<div class="section"><div class="section-title">04 材质构成 / MATERIALS</div><div class="material-row">{materials}</div></div>
<div class="section"><div class="section-title">05 廓形 / 比例策略</div><ul class="silhouette-list">{silhouette}</ul></div>
<div class="section"><div class="section-title">06 推荐 Look</div><div class="looks-row">{looks}</div></div>
<div class="section"><div class="section-title">07 关键单品升级</div><div class="pieces-row">{pieces}</div></div>
<div class="section"><div class="section-title">08 细节说明</div><div style="background:#F8F9FA;border-radius:10px;padding:16px">{details}</div></div>
<div class="section"><div class="section-title">09 总结</div><div class="summary-box"><p>{theme['summary']}</p></div></div>
<div class="footer"><p>文府 AI 形象诊断系统 v4.0 · AI分析生成 · {datetime.datetime.now().strftime("%Y-%m-%d %H:%M")}</p></div>
</body></html>'''
        path = OUTPUT_DIR / f"style_report_{user_name}_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.html"
        with open(path, "w", encoding="utf-8") as f: f.write(html)
        return str(path)
    
    def _generate_hairstyle_report(self, user_name, photo_base64, analysis, gender, face_shape, after_base64):
        """生成发型美学升级报告"""
        gender_data = HAIRSTYLE_DATA.get(gender, HAIRSTYLE_DATA["female"])
        face_data = gender_data.get(face_shape, gender_data["oval"])
        best_html = "".join(f'<div style="background:#F8FFF8;border-radius:10px;padding:12px;flex:1;min-width:140px;border:1px solid #E0F0E0"><div style="font-size:12px;color:#27AE60;font-weight:600;margin-bottom:4px">✓ {n}</div><div style="font-size:11px;color:#555">{d}</div><div style="font-size:10px;color:#999;margin-top:4px">{s}</div></div>' for n, d, s in face_data["recommended"])
        avoid_html = "".join(f'<div style="background:#FFF5F5;border-radius:10px;padding:12px;flex:1;min-width:140px;border:1px solid #F0E0E0"><div style="font-size:12px;color:#C0392B;font-weight:600;margin-bottom:4px">✕ {n}</div><div style="font-size:11px;color:#555">{d}</div></div>' for n, d in face_data["avoid"])
        features_html = "".join(f'<li style="font-size:12px;color:#555;margin:4px 0;padding-left:16px;position:relative"><span style="position:absolute;left:0;color:#2C3E50">•</span>{f}</li>' for f in face_data["features"])
        color_map = {"黑": "#333333", "棕": "#5C3D28", "茶": "#8B6745", "灰": "#A89F91"}
        def get_color_hex(c):
            for kw, hex_val in color_map.items():
                if kw in c: return hex_val
            return "#7A5436"
        colors_html = "".join(f'<div style="display:inline-flex;flex-direction:column;align-items:center;margin:6px"><div style="width:36px;height:36px;border-radius:50%;background:{get_color_hex(c)};border:2px solid #E0E0E0"></div><span style="font-size:9px;color:#666;margin-top:4px">{c}</span></div>' for c in face_data["colors"])
        gender_label = "女士" if gender == "female" else "男士"
        
        html = f'''<!DOCTYPE html><html lang="zh-CN"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>AI 发型美学升级报告 - {user_name}</title>
<style>* {{ margin:0; padding:0; box-sizing:border-box; }} body {{ font-family:"PingFang SC","Hiragino Sans GB","Microsoft YaHei",sans-serif; background:#F5F5F5; color:#2C3E50; max-width:860px; margin:0 auto; padding:20px; line-height:1.6; }} .header {{ text-align:center; padding:30px 20px 16px; background:#FFF; border-radius:16px; margin-bottom:16px; }} .header h1 {{ font-size:26px; color:#1B3A5C; font-weight:600; }} .header .sub {{ font-size:13px; color:#7F8C8D; margin-top:4px; }} .section {{ background:#FFF; border-radius:16px; padding:24px; margin:16px 0; box-shadow:0 2px 12px rgba(0,0,0,0.04); }} .section-title {{ font-size:16px; color:#1B3A5C; font-weight:600; margin-bottom:16px; padding-bottom:8px; border-bottom:2px solid #EBF0F4; }} .profile-box {{ display:grid; grid-template-columns:1fr 1fr; gap:20px; }} .photo-box {{ border-radius:12px; overflow:hidden; background:#F0F0F0; aspect-ratio:3/4; display:flex; align-items:center; justify-content:center; border:2px solid #E0E0E0; position:relative; }} .photo-box img {{ width:100%; height:100%; object-fit:cover; }} .photo-label {{ position:absolute; bottom:12px; left:12px; padding:4px 12px; border-radius:6px; font-size:12px; font-weight:600; color:#FFF; }} .label-before {{ background:#7F8C8D; }} .label-after {{ background:#27AE60; }} .data-table {{ width:100%; border-collapse:collapse; margin:12px 0; }} .data-table td {{ padding:8px 12px; font-size:13px; border-bottom:1px solid #F0F0F0; }} .data-table td:first-child {{ color:#888; width:120px; }} .feature-list {{ list-style:none; padding:0; }} .guide-grid {{ display:grid; grid-template-columns:repeat(auto-fill,minmax(160px,1fr)); gap:12px; }} .guide-card {{ background:#F8F9FA;border-radius:10px;padding:14px;text-align:center }} .guide-card h4 {{ font-size:13px;color:#2C3E50;margin-bottom:6px }} .guide-card p {{ font-size:11px;color:#666 }} .best-row {{ display:flex; gap:12px; flex-wrap:wrap; margin:12px 0 }} .footer {{ text-align:center; padding:20px; color:#95A5A6; font-size:11px; border-top:1px solid #E8ECF0; margin-top:16px; }}
</style></head><body>
<div class="header"><h1>AI 发型美学升级报告</h1><div class="sub">Before & After Hairstyle Upgrade Report</div></div>
<div class="section"><div class="profile-box"><div><div class="photo-box"><img src="data:image/jpeg;base64,{photo_base64}" alt="Before" onerror="this.style.display='none'"><div class="photo-label label-before">BEFORE 当前发型</div></div>
<div style="margin-top:12px"><div style="font-size:14px;font-weight:600;color:#2C3E50;margin-bottom:8px">Key Features 关键特征分析</div>
<table class="data-table"><tr><td>脸型</td><td>{face_data['face_name']}</td></tr><tr><td>推荐长度</td><td>{face_data['best_length']}</td></tr><tr><td>脸型特点</td><td>{face_data['face_desc']}</td></tr><tr><td>特征</td><td><ul class="feature-list">{features_html}</ul></td></tr></table></div></div>
<div><div class="photo-box"><img src="data:image/jpeg;base64,{after_base64}" alt="After" onerror="this.style.display='none'"><div class="photo-label label-after">AFTER 升级后效果</div></div>
<div style="margin-top:12px"><div style="font-size:14px;font-weight:600;color:#27AE60;margin-bottom:8px">UPGRADE 美学升级方向</div>
<div style="background:#F8FFF8;border-radius:10px;padding:14px"><div style="font-size:13px;color:#333;line-height:1.8"><b>01 刘海：</b>自然修饰额头，露出优势<br><b>02 头顶：</b>提升蓬松度，增加高度<br><b>03 两侧：</b>干净利落或包裹修饰<br><b>04 层次：</b>轻盈层次，增强动感<br><b>05 发尾：</b>修剪整齐，清爽干净<br><b>06 发色：</b>自然深色系，低调显质感<br></div></div></div></div></div></div>
<div class="section"><div class="section-title">✅ BEST OPTIONS 推荐发型方案</div><div class="best-row">{best_html}</div></div>
<div class="section"><div class="section-title">❌ LESS FLATTERING 不推荐风格</div><div class="best-row">{avoid_html}</div></div>
<div class="section"><div class="section-title">HAIR STYLE GUIDE 发型指南</div><div class="guide-grid">
<div class="guide-card"><h4>✂️ 最佳长度</h4><p>{face_data['best_length']}</p></div>
<div class="guide-card"><h4>✂️ 修剪重点</h4><p>头顶层次 + 两侧修饰<br>发尾轻薄处理</p></div>
<div class="guide-card"><h4>💇 打理方式</h4><p>{face_data['styling']}</p></div>
<div class="guide-card"><h4>📅 维护周期</h4><p>{face_data['maintenance']}</p></div>
</div></div>
<div class="section"><div class="section-title">🎨 推荐发色</div><div style="display:flex;flex-wrap:wrap;gap:8px">{colors_html}</div></div>
<div class="footer"><p>⚠️ 本报告为 AI 发型美学视觉提案，仅供参考。实际发型建议请以专业发型师面诊为准。</p><p>文府 AI 形象诊断系统 v4.0 · AI分析生成 · {gender_label}版 · {datetime.datetime.now().strftime("%Y-%m-%d %H:%M")}</p></div>
</body></html>'''
        path = OUTPUT_DIR / f"hairstyle_report_{user_name}_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.html"
        with open(path, "w", encoding="utf-8") as f: f.write(html)
        return str(path)


# ==================== 交互入口 ====================
def main():
    print("=" * 60)
    print("🎨 文府 AI 形象诊断系统 v4.0 - 交互式增强版")
    print("=" * 60)
    print()
    
    # 1. 获取 API Key
    print("📡 请输入你的 OpenAI API Key（用于 GPT-4o 和 GPT Image 2）")
    print("   获取地址: https://platform.openai.com/api-keys")
    api_key = input("🔑 API Key: ").strip()
    if not api_key or api_key == "sk-":
        print("❌ API Key 不能为空，退出")
        sys.exit(1)
    
    # 2. 验证 API Key
    print("\n🔍 验证 API Key...")
    try:
        from openai import OpenAI
        test_client = OpenAI(api_key=api_key)
        test_client.models.list()
        print("✅ API Key 验证成功！")
    except Exception as e:
        print(f"❌ API Key 验证失败: {e}")
        sys.exit(1)
    
    # 3. 获取照片路径
    photo_path = input("\n📸 请输入照片路径: ").strip()
    if not photo_path or not Path(photo_path).exists():
        print(f"❌ 照片不存在: {photo_path}")
        sys.exit(1)
    
    # 4. 获取用户名称
    user_name = input("👤 请输入用户名称（默认'用户'）: ").strip() or "用户"
    
    # 5. 是否生成 After 效果图
    gen_after = input("\n🎨 是否使用 GPT Image 2 生成 After 效果图？(y/n, 默认y): ").strip().lower()
    generate_after = gen_after != "n"
    
    # 6. 运行诊断
    print("\n" + "=" * 60)
    print("🚀 开始 AI 形象诊断...")
    print("=" * 60)
    
    try:
        diagnosis = AIImageDiagnosis(api_key)
        diagnosis.setup_photo(photo_path)
        results = diagnosis.run_full_diagnosis(user_name, generate_after=generate_after)
        
        print("\n" + "=" * 60)
        print("✅ 诊断完成！生成文件：")
        print("=" * 60)
        for name, path in results.items():
            file_size = Path(path).stat().st_size if Path(path).exists() else 0
            print(f"  {name}: {path} ({file_size/1024:.1f}KB)")
        print()
        print(f"📁 所有文件保存在: {OUTPUT_DIR}")
        print()
        
    except Exception as e:
        print(f"\n❌ 诊断失败: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
