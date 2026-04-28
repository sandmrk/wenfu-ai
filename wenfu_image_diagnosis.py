#!/usr/bin/env python3
"""
文府 AI 形象诊断系统
==================
整合功能：
1. 四季色彩诊断（12型判定）→ 色彩诊断卡 + 综合形象报告
2. AI 五官美学升级报告 → Before/After 对比 + 优先级矩阵

商业模式：免费基础版引流 + 付费完整版（9.9元/次）

依赖：纯Python + requests（可选AI API调用）
作者：文姬
版本：1.0.0
日期：2026-04-27
"""

import json
import os
import sys
import base64
import datetime
import re
import time
from pathlib import Path

# ==================== AI API 模块 ====================
try:
    from openai import OpenAI
    HAS_OPENAI = True
except ImportError:
    HAS_OPENAI = False

# ==================== 配置 ====================
OUTPUT_DIR = Path.home() / "wenfu_output" / "image_diagnosis"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# ==================== 四季色彩数据 ====================
COLOR_SEASONS = {
    "春暖": {
        "type": "Spring", "subtype": "Warm Spring",
        "undertone": "暖", "value": "浅", "saturation": "明亮", "contrast": "中高",
        "keywords": ["活力", "清新", "明亮", "元气"],
        "desc": "「阳光灿烂，温暖明亮，天生的元气少女感。」",
        "recommended": [
            ("象牙白", "#FFFFF0"), ("奶油黄", "#FFFDD0"), ("珊瑚粉", "#F88379"),
            ("蜜桃橙", "#FFB07C"), ("苹果绿", "#8DB600"), ("天蓝", "#87CEEB"),
            ("浅金", "#E6BE8A"), ("鲑鱼粉", "#FA8072"), ("薄荷绿", "#98FF98"),
            ("暖白", "#FAF0E6"), ("浅杏色", "#F0E2D0"), ("嫩粉", "#FFB6C1"),
            ("阳光黄", "#FFD700"), ("湖水绿", "#00CED1"), ("浅珊瑚", "#F4A460"),
        ],
        "accents": [("番茄红", "#FF6347"), ("孔雀蓝", "#008080"), ("金棕", "#996515")],
        "avoid": [
            ("纯黑", "#000000"), ("冷白", "#FFFFFF"), ("深灰", "#333333"),
            ("荧光粉", "#FF1493"), ("电光紫", "#BF00FF"), ("冰蓝", "#00BFFF"),
        ],
        "hair": ["蜂蜜茶色", "浅金棕", "蜜糖棕", "亚麻色"],
        "metal": "暖金、玫瑰金", "fabric": "棉麻、薄针织、丝质",
        "makeup": "清透自然、珊瑚色系、水光感",
    },
    "春浅": {
        "type": "Spring", "subtype": "Light Spring",
        "undertone": "暖", "value": "浅", "saturation": "柔和", "contrast": "低",
        "keywords": ["清纯", "柔美", "轻盈", "仙气"],
        "desc": "「清透轻盈，如春风拂面，仙气飘飘。」",
        "recommended": [
            ("珍珠白", "#F8F6F0"), ("浅粉", "#FFD1DC"), ("浅蓝", "#ADD8E6"),
            ("浅绿", "#C8E6C9"), ("香槟色", "#F7E7CE"), ("淡薰衣草", "#E6E6FA"),
            ("奶油杏", "#FBE5C8"), ("浅蜜桃", "#FFDAB9"), ("婴儿蓝", "#89CFF0"),
            ("玫瑰粉", "#FFC0CB"), ("浅驼", "#C4A484"), ("浅灰绿", "#C8D5B9"),
            ("水蓝", "#B0E0E6"), ("樱花粉", "#FFB7C5"), ("米色", "#F5F5DC"),
        ],
        "accents": [("柔蓝", "#6495ED"), ("浅紫", "#DDA0DD"), ("暖粉", "#FF69B4")],
        "avoid": [
            ("纯黑", "#000000"), ("深棕", "#3E2723"), ("墨绿", "#0B3D0B"),
            ("深红", "#8B0000"), ("冷银", "#C0C0C0"), ("深紫", "#4B0082"),
        ],
        "hair": ["浅亚麻", "蜂蜜色", "浅金棕", "奶茶色"],
        "metal": "细链暖金、珍珠", "fabric": "薄纱、雪纺、轻棉",
        "makeup": "水光底妆、粉色系、自然透明感",
    },
    "春亮": {
        "type": "Spring", "subtype": "Bright Spring",
        "undertone": "暖", "value": "中", "saturation": "高", "contrast": "高",
        "keywords": ["明艳", "活力", "抢眼", "阳光"],
        "desc": "「明媚耀眼，色彩饱和度高，天生吸睛。」",
        "recommended": [
            ("纯白", "#FFFFFF"), ("亮珊瑚", "#FF7F50"), ("鲜绿", "#00FF00"),
            ("明黄", "#FFFF00"), ("天蓝", "#00BFFF"), ("亮粉", "#FF69B4"),
            ("橙红", "#FF4500"), ("翠绿", "#00CC66"), ("亮蓝", "#1E90FF"),
            ("暖白", "#FFFAF0"), ("金橙", "#FFA500"), ("孔雀蓝", "#008080"),
            ("番茄红", "#FF6347"), ("草绿", "#7CFC00"), ("亮紫", "#EE82EE"),
        ],
        "accents": [("正红", "#FF0000"), ("宝蓝", "#0000FF"), ("明黄", "#FFFF00")],
        "avoid": [
            ("灰暗色", "#696969"), ("雾霾色", "#8B8682"), ("深墨绿", "#013220"),
            ("暗棕", "#5C4033"), ("烟熏色", "#4A4A4A"), ("暗紫", "#301934"),
        ],
        "hair": ["亮棕", "巧克力色", "暖深棕", "铜棕色"],
        "metal": "金色、亮铜", "fabric": "光泽缎面、高支棉",
        "makeup": "明亮饱和、橘粉唇、强调睫毛",
    },
    "夏浅": {
        "type": "Summer", "subtype": "Light Summer",
        "undertone": "冷", "value": "浅", "saturation": "柔和", "contrast": "低",
        "keywords": ["清冷", "仙气", "柔美", "脱俗"],
        "desc": "「清冷仙气，如晨雾中的花朵，柔美脱俗。」",
        "recommended": [
            ("雾白", "#F5F5F5"), ("浅灰蓝", "#B0C4DE"), ("浅薰衣草", "#E6E6FA"),
            ("雾霾粉", "#E8D5D5"), ("浅灰绿", "#C8D5B9"), ("浅紫灰", "#B0A3AC"),
            ("玫瑰灰", "#C9A9A6"), ("雾蓝", "#A3C1DA"), ("浅灰", "#D3D3D3"),
            ("银粉", "#E8C4C4"), ("冰蓝", "#D6EAF8"), ("淡丁香", "#DCD0FF"),
            ("浅薄荷", "#D4F0E4"), ("珍珠灰", "#D9D6CF"), ("浅银灰", "#C8C8C8"),
        ],
        "accents": [("柔紫", "#9370DB"), ("灰蓝", "#6699CC"), ("雾粉", "#DE98AB")],
        "avoid": [
            ("暖橙", "#FF8C00"), ("土黄", "#DAA520"), ("砖红", "#A0522D"),
            ("暖金", "#FFD700"), ("驼色", "#C19A6B"), ("橄榄绿", "#808000"),
        ],
        "hair": ["冷亚麻", "灰棕", "冷茶色", "雾霾棕"],
        "metal": "银、白金、铂金", "fabric": "薄纱、丝质、细针织",
        "makeup": "雾面粉感、冷粉玫瑰色、柔和晕染",
    },
    "夏柔": {
        "type": "Summer", "subtype": "Soft Summer",
        "undertone": "冷", "value": "中", "saturation": "柔和", "contrast": "中",
        "keywords": ["优雅", "知性", "柔和", "高级感"],
        "desc": "「优雅知性，莫兰迪色系的最佳驾驭者。」",
        "recommended": [
            ("雾霾蓝", "#88A0A8"), ("灰玫瑰", "#A08080"), ("灰绿", "#8F9779"),
            ("薰衣草灰", "#967BB6"), ("灰蓝", "#7890A0"), ("灰紫", "#9B8AA5"),
            ("雾粉", "#C4A4A4"), ("灰棕", "#8B7D6B"), ("灰粉", "#C8A2A2"),
            ("银灰", "#A8A8A8"), ("灰蓝绿", "#7BA096"), ("灰酒红", "#8B4C6B"),
            ("石墨蓝", "#5B7B8A"), ("灰玫瑰棕", "#9B7B7B"), ("石板灰", "#708090"),
        ],
        "accents": [("深蓝", "#4A6670"), ("酒红", "#722F37"), ("墨绿灰", "#4A5D4A")],
        "avoid": [
            ("荧光色", "#FF00FF"), ("暖橙", "#FF8C00"), ("亮黄", "#FFFF00"),
            ("暖金", "#FFD700"), ("珊瑚橙", "#FF7F50"), ("暖棕", "#8B4513"),
        ],
        "hair": ["冷深棕", "灰棕", "冷茶棕", "蓝黑色"],
        "metal": "银、白金、做旧银", "fabric": "羊毛、细棉麻、针织",
        "makeup": "柔雾感、灰粉玫瑰、低饱和晕染",
    },
    "夏冷": {
        "type": "Summer", "subtype": "Cool Summer",
        "undertone": "冷", "value": "中", "saturation": "中", "contrast": "中高",
        "keywords": ["清冷", "高级", "利落", "时尚"],
        "desc": "「清冷高级，冷色调的绝对领域。」",
        "recommended": [
            ("纯白", "#FFFFFF"), ("海军蓝", "#000080"), ("宝石蓝", "#0F52BA"),
            ("玫红", "#FF007F"), ("品红", "#C71585"), ("冰粉", "#FFD1DC"),
            ("灰蓝", "#6699CC"), ("冷灰", "#A9A9A9"), ("紫红", "#8B008B"),
            ("冰蓝", "#A5F2F3"), ("蓝紫", "#6A5ACD"), ("冷粉", "#FF66CC"),
            ("银灰", "#C0C0C0"), ("紫罗兰", "#7F00FF"), ("宝蓝", "#4169E1"),
        ],
        "accents": [("品红", "#FF0090"), ("紫罗兰", "#8B008B"), ("深蓝", "#00008B")],
        "avoid": [
            ("暖橙", "#FF8C00"), ("土黄", "#DAA520"), ("驼色", "#C19A6B"),
            ("橄榄绿", "#808000"), ("砖红", "#A0522D"), ("金棕", "#996515"),
        ],
        "hair": ["冷黑", "蓝黑色", "冷深棕", "紫黑色"],
        "metal": "银、白金、铂金", "fabric": "真丝、精纺羊毛、高支棉",
        "makeup": "冷粉唇、蓝调红唇、利落线条",
    },
    "秋柔": {
        "type": "Autumn", "subtype": "Soft Autumn",
        "undertone": "暖中性", "value": "中", "saturation": "柔和", "contrast": "中",
        "keywords": ["柔和", "知性", "温婉", "老钱风"],
        "desc": "「柔和轮廓，精致成熟，轻松的高级感。」",
        "recommended": [
            ("燕麦米白", "#F3E5D0"), ("奶茶米", "#D4BFA4"), ("驼色", "#A78B6A"),
            ("陶土橘", "#C77D5C"), ("豆沙粉", "#D4A495"), ("暮色玫瑰", "#B87B7B"),
            ("茶绿", "#8A9A5B"), ("雾灰绿", "#92A092"), ("鼠尾草绿", "#A4AF91"),
            ("柔紫", "#A691A3"), ("灰蓝", "#7890A0"), ("芥末黄", "#B8A055"),
            ("砖红", "#A85A48"), ("暗金棕", "#8B6F47"), ("深可可", "#5C4838"),
        ],
        "accents": [("砖红", "#A85A48"), ("芥末黄", "#B8A055"), ("墨绿", "#4A5D4A"),
                    ("深茶棕", "#6B4E34"), ("枫叶红", "#A0522D"), ("古铜金", "#8B6B3D")],
        "usable": [("象牙白", "#F0E9D6"), ("柔灰蓝", "#8FA3AD"),
                   ("暖灰", "#9D9489"), ("浅紫灰", "#B0A3AC")],
        "avoid": [
            ("荧光粉", "#FF1493"), ("纯黑", "#000000"), ("正红", "#FF0000"),
            ("冰蓝", "#00BFFF"), ("冷白", "#FFFFFF"), ("亮紫", "#9B30FF"),
        ],
        "hair": ["暖棕茶", "栗棕色", "焦糖棕", "奶茶棕"],
        "metal": "暖金、古铜", "fabric": "哑光棉麻、羊毛、灯芯绒",
        "makeup": "柔雾自然、低饱和+温暖感",
    },
    "秋深": {
        "type": "Autumn", "subtype": "Deep Autumn",
        "undertone": "暖", "value": "深", "saturation": "中高", "contrast": "高",
        "keywords": ["浓郁", "深邃", "复古", "成熟"],
        "desc": "「浓郁深邃，秋日森林般的神秘与丰富。」",
        "recommended": [
            ("奶油白", "#FFFDD0"), ("深驼", "#8B6914"), ("橄榄绿", "#556B2F"),
            ("铁锈红", "#8B2500"), ("深橙", "#CC7722"), ("墨绿", "#2F4F2F"),
            ("深棕", "#5C4033"), ("深酒红", "#722F37"), ("深金", "#B8860B"),
            ("深陶土", "#A0522D"), ("深茶色", "#593737"), ("深芥末", "#9B8B4B"),
            ("深珊瑚", "#CD5B45"), ("深苔绿", "#3D5D3D"), ("深杏", "#D2956E"),
        ],
        "accents": [("深红", "#8B0000"), ("黑绿", "#1B2F1B"), ("古铜", "#B87333")],
        "avoid": [
            ("冷粉", "#FF66CC"), ("冰蓝", "#87CEEB"), ("亮紫", "#EE82EE"),
            ("冷白", "#FFFFFF"), ("银灰", "#C0C0C0"), ("浅薰衣草", "#E6E6FA"),
        ],
        "hair": ["深巧克力", "黑棕", "深栗色", "深红棕"],
        "metal": "古铜、深金、做旧金", "fabric": "厚羊毛、皮革、天鹅绒",
        "makeup": "深邃暖调、砖红唇、烟熏感",
    },
    "秋柔": {
        "type": "Autumn", "subtype": "Soft Autumn",
        "undertone": "暖中性", "value": "中", "saturation": "柔和", "contrast": "中",
        "keywords": ["柔和", "知性", "温婉", "老钱风"],
        "desc": "「柔和温婉，如秋日暖阳般温润知性，自带老钱风质感。」",
        "recommended": [
            ("燕麦米白", "#F3E5D0"), ("奶茶米", "#D4BFA4"), ("驼色", "#A78B6A"),
            ("陶土橘", "#C77D5C"), ("豆沙粉", "#D4A495"), ("暮色玫瑰", "#B87B7B"),
            ("茶绿", "#8A9A5B"), ("雾灰绿", "#92A092"), ("狗尾草绿", "#A4AF91"),
            ("柔紫", "#A691A3"), ("灰蓝", "#7890A0"), ("芥末黄", "#B8A055"),
            ("砖红", "#A85A48"), ("暗金棕", "#8B6F47"), ("深可可", "#5C4838"),
        ],
        "accents": [("砖红", "#A85A48"), ("芥末黄", "#B8A055"), ("墨绿", "#4A5D4A"),
                    ("深茶棕", "#6B4E34"), ("枫叶红", "#A0522D"), ("古铜金", "#8B6B3D")],
        "usable": [("象牙白", "#F0E9D6"), ("柔灰蓝", "#8FA3AD"), ("暖灰", "#9D9489"), ("浅紫灰", "#B0A3AC")],
        "avoid": [
            ("荧光粉", "#FF1493"), ("纯黑", "#000000"), ("正红", "#FF0000"),
            ("冰蓝", "#00BFFF"), ("冷白", "#FFFFFF"), ("亮紫", "#9B30FF"),
        ],
        "secondary_suitable": [
            ("珊瑚粉", "#E89080"), ("浅橄榄", "#B3A580"), ("深墨绿", "#3B4D3B"),
            ("浅米驼", "#CDB89B"), ("柔玫瑰金", "#B89088"), ("浅灰紫", "#AFA0B0"),
        ],
        "hair": ["深茶棕", "暖金棕", "栗子色", "焦糖棕"],
        "metal": "暖金、古铜、玫瑰金", "fabric": "棉麻、针织、灯芯绒、羊绒",
        "makeup": "柔雾自然风、低饱和暖色调、奶茶色唇妆",
    },
    "秋暖": {
        "type": "Autumn", "subtype": "Warm Autumn",
        "undertone": "暖", "value": "中", "saturation": "中高", "contrast": "中",
        "keywords": ["温暖", "丰收", "大地", "自然"],
        "desc": "「温暖大地，金秋十月的丰饶与暖意。」",
        "recommended": [
            ("象牙", "#FFFFF0"), ("南瓜橙", "#FF9900"), ("橄榄绿", "#708238"),
            ("番茄红", "#FF6347"), ("金棕", "#996515"), ("苔绿", "#5F7144"),
            ("深杏", "#D2956E"), ("肉桂", "#D2691E"), ("姜黄", "#E4A010"),
            ("深金", "#B8860B"), ("深橄榄", "#4A5D23"), ("暖砖", "#A0522D"),
            ("胡桃", "#6B4226"), ("深芥末", "#9B8B4B"), ("暖米", "#E8D5B7"),
        ],
        "accents": [("深红", "#8B0000"), ("深绿", "#2F4F2F"), ("古铜", "#B87333")],
        "avoid": [
            ("冷粉", "#FF66CC"), ("冰蓝", "#87CEEB"), ("冷灰", "#808080"),
            ("亮紫", "#9B30FF"), ("银白", "#F0F0F0"), ("冷紫", "#7B68EE"),
        ],
        "hair": ["红棕", "铜棕色", "深金棕", "暖巧克力"],
        "metal": "金色、黄铜、古铜", "fabric": "棉麻、灯芯绒、粗针织",
        "makeup": "暖橘色系、金棕眼影、自然妆感",
    },
    "冬冷": {
        "type": "Winter", "subtype": "Cool Winter",
        "undertone": "冷", "value": "中深", "saturation": "中", "contrast": "高",
        "keywords": ["冷艳", "利落", "时尚", "气场"],
        "desc": "「冷艳利落，冰雪女王般的气场与精致。」",
        "recommended": [
            ("纯白", "#FFFFFF"), ("纯黑", "#000000"), ("海军蓝", "#000080"),
            ("品红", "#C71585"), ("宝石蓝", "#0F52BA"), ("冰灰", "#D8D8D8"),
            ("玫红", "#FF007F"), ("紫罗兰", "#7F00FF"), ("深灰", "#404040"),
            ("冷粉", "#FF66CC"), ("冰蓝", "#A5F2F3"), ("冰紫", "#DDA0DD"),
            ("蓝黑", "#0C0C2C"), ("酒红", "#722F37"), ("冷棕", "#6B4423"),
        ],
        "accents": [("品红", "#FF0090"), ("蓝黑", "#0C0C2C"), ("冰粉", "#FFD1DC")],
        "avoid": [
            ("暖橙", "#FF8C00"), ("土黄", "#DAA520"), ("驼色", "#C19A6B"),
            ("橄榄绿", "#808000"), ("暖金", "#FFD700"), ("砖红", "#A0522D"),
        ],
        "hair": ["纯黑", "蓝黑色", "冷深棕", "紫黑"],
        "metal": "银、白金、铂金", "fabric": "精纺羊毛、真丝、皮革",
        "makeup": "冷调红唇、利落眼线、雾面底妆",
    },
    "冬深": {
        "type": "Winter", "subtype": "Deep Winter",
        "undertone": "冷", "value": "深", "saturation": "高", "contrast": "极高",
        "keywords": ["深邃", "强烈", "对比", "女王范"],
        "desc": "「深邃强烈，极致对比中的女王气场。」",
        "recommended": [
            ("纯白", "#FFFFFF"), ("纯黑", "#000000"), ("正红", "#FF0000"),
            ("宝蓝", "#0000FF"), ("深蓝", "#000080"), ("冰白", "#F8F8FF"),
            ("品红", "#C71585"), ("深紫", "#4B0082"), ("墨绿", "#013220"),
            ("酒红", "#722F37"), ("钴蓝", "#0047AB"), ("蓝黑", "#0C0C2C"),
            ("深灰", "#333333"), ("冷棕", "#4A3728"), ("冷深灰", "#2C2C2C"),
        ],
        "accents": [("正红", "#FF0000"), ("宝蓝", "#0000FF"), ("纯黑", "#000000")],
        "avoid": [
            ("暖橙", "#FF8C00"), ("驼色", "#C19A6B"), ("土黄", "#DAA520"),
            ("暖金", "#FFD700"), ("米色", "#F5F5DC"), ("暖粉", "#FFB6C1"),
        ],
        "hair": ["纯黑", "蓝黑色", "深黑棕"],
        "metal": "银、铂金、白金", "fabric": "皮革、真丝、精纺羊毛",
        "makeup": "正红唇、黑眼线、极致对比",
    },
    "冬亮": {
        "type": "Winter", "subtype": "Bright Winter",
        "undertone": "冷", "value": "中", "saturation": "极高", "contrast": "高",
        "keywords": ["明艳", "抢眼", "华丽", "焦点"],
        "desc": "「明艳华丽，天生的焦点与存在感。」",
        "recommended": [
            ("纯白", "#FFFFFF"), ("亮红", "#FF0000"), ("亮蓝", "#0000FF"),
            ("亮粉", "#FF1493"), ("翠绿", "#00FF00"), ("明黄", "#FFFF00"),
            ("电光蓝", "#7DF9FF"), ("冰白", "#F8F8FF"), ("品红", "#FF0090"),
            ("紫罗兰", "#7F00FF"), ("冰灰", "#E8E8E8"), ("宝石绿", "#009B77"),
            ("亮紫", "#9B30FF"), ("冰粉", "#FFD1DC"), ("深蓝", "#000080"),
        ],
        "accents": [("正红", "#FF0000"), ("翠绿", "#00FF00"), ("宝蓝", "#0000FF")],
        "avoid": [
            ("雾霾色", "#8B8682"), ("灰暗色", "#696969"), ("土色", "#8B7355"),
            ("暖棕", "#8B4513"), ("驼色", "#C19A6B"), ("灰绿", "#8F9779"),
        ],
        "hair": ["纯黑", "蓝黑色", "冷深棕"],
        "metal": "银、铬、白金", "fabric": "光泽缎面、皮革、高支丝",
        "makeup": "高饱和、亮红唇、闪耀高光",
    },
}

# 12型判定规则
def determine_season(undertone, value, saturation, contrast):
    """根据四维参数判定12季型"""
    undertone_map = {"暖": "warm", "冷": "cool", "暖中性": "warm_neutral", "冷中性": "cool_neutral"}
    value_map = {"浅": "light", "中": "medium", "中深": "medium_deep", "深": "deep"}
    sat_map = {"明亮": "bright", "柔和": "soft", "中": "medium", "中高": "medium_high", "高": "high", "极高": "very_high"}
    contrast_map = {"低": "low", "中": "medium", "中高": "medium_high", "高": "high", "极高": "very_high"}
    
    u = undertone_map.get(undertone, undertone)
    v = value_map.get(value, value)
    s = sat_map.get(saturation, saturation)
    c = contrast_map.get(contrast, contrast)
    
    # 决策树
    if u in ["warm", "warm_neutral"]:
        if v == "light":
            return "春浅"
        elif s == "high" and c in ["high", "medium_high"]:
            return "春亮"
        elif v == "deep" or s in ["high", "medium_high"]:
            if v == "deep":
                return "秋深"
            elif u == "warm":
                return "秋暖"
            else:
                return "秋暖"
        else:
            return "秋柔"
    else:  # cool or cool_neutral
        if v == "light":
            return "夏浅"
        elif v == "deep" and s in ["high", "medium_high", "very_high"]:
            if c in ["high", "very_high"]:
                if s in ["very_high", "high"]:
                    return "冬深"
                else:
                    return "冬深"
            else:
                return "冬深"
        elif s in ["very_high", "high"] and c in ["high", "very_high"]:
            if s == "very_high":
                return "冬亮"
            else:
                return "冬冷"
        elif s in ["soft", "medium"] and v in ["medium", "medium_deep"]:
            return "夏柔"
        elif c in ["high", "medium_high"]:
            return "冬冷"
        else:
            return "夏冷"

# ==================== 五官美学分析模板 ====================
FACIAL_ANALYSIS_TEMPLATES = {
    "眉毛": {
        "observations": ["眉型偏淡/散", "眉尾不够清晰", "眉头间距偏宽/窄", "眉型与脸型不够匹配"],
        "suggestions": ["自然雾眉塑形", "调整眉头/眉尾比例", "选择与发色协调的眉笔色", "保持毛流感"],
        "priority": "高"
    },
    "眼部": {
        "observations": ["上睑脂肪略厚/偏薄", "眼尾微微下垂/上翘", "双眼皮宽度不均", "眼神略显疲惫"],
        "suggestions": ["自然双眼皮贴/调整", "加强眼部打底", "睫毛卷翘增加神采", "眼影层次晕染"],
        "priority": "高"
    },
    "鼻部": {
        "observations": ["鼻梁偏低", "鼻头略圆润", "鼻翼略宽", "鼻唇角偏小/大"],
        "suggestions": ["修容打造立体感", "高光提亮鼻梁", "鼻影修饰鼻翼", "保持自然弧度"],
        "priority": "中"
    },
    "面部轮廓": {
        "observations": ["下颌线不够清晰", "面颊略圆润", "颧骨略突出/平缓", "面部软组织较多"],
        "suggestions": ["修容塑造轮廓", "提拉按摩手法", "发型修饰脸型", "保持紧致感"],
        "priority": "高"
    },
    "唇部": {
        "observations": ["唇形不够清晰", "唇色偏淡/暗沉", "唇峰不明显", "唇部干燥"],
        "suggestions": ["唇线笔勾勒轮廓", "选择显色度好的唇膏", "唇部护理去角质", "打造饱满感"],
        "priority": "中"
    },
    "皮肤": {
        "observations": ["肤色不均", "毛孔略明显", "局部泛红/暗沉", "皮肤纹理粗糙"],
        "suggestions": ["均匀底妆打底", "光电美容/皮肤管理", "防晒+修护", "定期去角质"],
        "priority": "高"
    }
}



# ==================== GPT-4o Vision 分析模块 ====================

GPT4O_VISION_PROMPT = """你是一位全能形象诊断专家。请分析这张照片，严格按照以下JSON格式输出分析结果：

{{
  "season": "秋柔",
  "subtype": "Soft Autumn",
  "undertone": "暖中性",
  "value": "中",
  "saturation": "柔和",
  "contrast": "中",
  "style_keywords": ["柔和", "知性", "温婉", "老钱风"],
  "base_colors": {{
    "cheek": {{"name": "桃杏色", "hex": "#F3E5D0"}},
    "mid_face": {{"name": "暖米色", "hex": "#E8D5C4"}},
    "neck": {{"name": "乳白色", "hex": "#F5EDE4"}},
    "lips": {{"name": "暮色玫瑰", "hex": "#B87B7B"}},
    "hair": {{"name": "深茶棕", "hex": "#5C3D28"}},
    "eyes": {{"name": "深棕", "hex": "#3D2B1F"}}
  }},
  "makeup": {{
    "brows": [{{"name": "柔雾棕", "hex": "#6B4E34"}}, {{"name": "茶棕", "hex": "#8B6745"}}],
    "eyeshadow": [{{"name": "奶茶", "hex": "#D4B890"}}, {{"name": "驼色", "hex": "#B8926E"}}, {{"name": "暖棕", "hex": "#8B5A3C"}}, {{"name": "砖红", "hex": "#A05C42"}}, {{"name": "香槟", "hex": "#E6D0B0"}}],
    "blush": [{{"name": "蜜桃橘", "hex": "#E8A888"}}, {{"name": "豆沙粉", "hex": "#D09585"}}],
    "lips": [{{"name": "豆沙裸粉", "hex": "#C88F7C"}}, {{"name": "枫糖棕", "hex": "#A46C55"}}, {{"name": "番茄橘", "hex": "#C06848"}}, {{"name": "暖奶茶", "hex": "#B0876E"}}],
    "philosophy": "自然柔和 · 低饱和 · 温暖感 · 提升亲和力"
  }},
  "outfit_styles": [
    {{"scene": "通勤", "outfit": "燕麦米V领针织 + 驼色阔腿裤", "note": "简约干练舒适"}},
    {{"scene": "休闲", "outfit": "豆沙粉T恤 + 卡其A字半裙", "note": "松弛自在"}},
    {{"scene": "社交", "outfit": "暮色玫瑰方领针织裙", "note": "温柔精致"}},
    {{"scene": "商务", "outfit": "奶茶米西装 + 米白衬衫+直筒裤", "note": "专业利落"}},
    {{"scene": "周末", "outfit": "茶绿宽松毛衣 + 米色直筒牛仔", "note": "自然随性"}},
    {{"scene": "度假", "outfit": "陶土橘V领亚麻连衣裙", "note": "轻盈度假风"}}
  ],
  "hairstyles": [
    {{"name": "锁骨发", "desc": "修饰脸型百搭"}},
    {{"name": "中长层次", "desc": "自然垂坠"}},
    {{"name": "C卷", "desc": "温柔气质"}},
    {{"name": "温柔偏分", "desc": "优雅知性"}}
  ],
  "hair_colors": [
    {{"name": "暖棕茶", "hex": "#5C3D28"}},
    {{"name": "栗子棕", "hex": "#6B4423"}},
    {{"name": "焦糖棕", "hex": "#7A5436"}},
    {{"name": "奶茶棕", "hex": "#8B6745"}}
  ],
  "accessories": {{
    "jewelry": ["小金饰耳环", "细链项链", "软皮手包"],
    "glasses": [{{"name": "圆框玳瑁", "desc": "复古知性"}}, {{"name": "方圆琥珀金", "desc": "精致高级"}}],
    "contacts": [{{"name": "暖棕", "hex": "#5C3D28"}}, {{"name": "蜂蜜棕", "hex": "#8B6745"}}, {{"name": "深琥珀", "hex": "#6B4E34"}}]
  }},
  "key_recommendations": [
    {{"title": "首选暖色调", "desc": "奶茶色、驼色、茶绿"}},
    {{"title": "金属首饰", "desc": "选暖金系列"}},
    {{"title": "发色推荐", "desc": "暖棕茶色系"}},
    {{"title": "妆容风格", "desc": "柔雾低饱和"}},
    {{"title": "穿搭轮廓", "desc": "柔和+垂坠+腰线"}},
    {{"title": "面料选择", "desc": "哑光棉麻羊毛"}}
  ],
  "avoid_colors": [
    {{"name": "荧光粉", "hex": "#FF1493", "reason": "高饱和冷调与暖中性冲突"}},
    {{"name": "纯黑", "hex": "#000000", "reason": "过于沉重压住柔和气质"}},
    {{"name": "正红", "hex": "#FF0000", "reason": "高纯度冷红不协调"}},
    {{"name": "冰蓝", "hex": "#00BFFF", "reason": "冷调亮色与暖底调相冲"}},
    {{"name": "冷白", "hex": "#FFFFFF", "reason": "纯白太刺眼，应选暖白"}},
    {{"name": "亮紫", "hex": "#9B30FF", "reason": "高饱和冷紫不和谐"}}
  ]
}}

注意：
1. 只输出JSON，不要任何其他文字
2. 所有颜色必须有准确的HEX值
3. 季型必须从12季型中选择：春暖/春浅/春亮/夏浅/夏柔/夏冷/秋柔/秋深/秋暖/冬冷/冬深/冬亮
4. 分析要基于照片中人物的真实肤色、发色、五官特征
"""

GPT_IMAGE2_PROMPT = """Based on this photo, generate a fashion upgrade showing the same person in a stylish outfit.

Style: {style}
Colors: {colors}
Vibe: {vibe}

Requirements:
- Keep the same person's face identical to the original photo
- Show them wearing a fashionable outfit matching the recommended color palette
- Natural daylight, clean background, photorealistic style
- Same pose and angle as original photo
- High quality, professional fashion photography look"""


def analyze_photo_with_gpt4o(photo_path, api_key, retries=3):
    """使用 GPT-4o Vision 分析照片，返回结构化JSON"""
    if not HAS_OPENAI:
        print("[ERROR] openai 库未安装，请运行: pip install openai")
        return None
    
    try:
        client = OpenAI(api_key=api_key)
        
        with open(photo_path, "rb") as f:
            img_b64 = base64.b64encode(f.read()).decode()
        
        for attempt in range(retries):
            try:
                print(f"  📸 正在分析照片... (尝试 {attempt+1}/{retries})")
                response = client.chat.completions.create(
                    model="gpt-4o",
                    messages=[{
                        "role": "user",
                        "content": [
                            {"type": "text", "text": GPT4O_VISION_PROMPT},
                            {"type": "image_url", "image_url": {
                                "url": f"data:image/jpeg;base64,{img_b64}",
                                "detail": "high"
                            }}
                        ]
                    }],
                    response_format={"type": "json_object"},
                    temperature=0.3,
                    max_tokens=4000
                )
                
                result = response.choices[0].message.content
                # 解析JSON
                analysis = json.loads(result)
                print(f"  ✅ 分析完成: {analysis.get('season', '未知')} 季型")
                return analysis
                
            except json.JSONDecodeError as e:
                print(f"  ⚠️ JSON解析失败 (尝试 {attempt+1}): {e}")
                # 尝试从响应中提取JSON
                match = re.search(r'\{.*\}', result, re.DOTALL)
                if match:
                    try:
                        return json.loads(match.group())
                    except:
                        pass
                if attempt == retries - 1:
                    print("  ❌ JSON解析失败，降级到规则模式")
                    return None
                    
            except Exception as e:
                print(f"  ⚠️ API调用失败 (尝试 {attempt+1}): {e}")
                if attempt < retries - 1:
                    time.sleep(2 ** attempt)
                else:
                    print("  ❌ API调用失败，降级到规则模式")
                    return None
                    
    except Exception as e:
        print(f"  ❌ 初始化失败: {e}")
        return None


def generate_after_image_with_gpt2(photo_path, style_prompt, api_key, output_path=None):
    """使用 GPT Image 2 生成 After 效果图"""
    if not HAS_OPENAI:
        print("[ERROR] openai 库未安装")
        return None
    
    try:
        client = OpenAI(api_key=api_key)
        
        with open(photo_path, "rb") as f:
            img_data = f.read()
        
        print("  🎨 正在生成 After 效果图...")
        response = client.images.generate(
            model="gpt-image-2",
            prompt=style_prompt,
            image=img_data,
            n=1,
            size="1024x1024"
        )
        
        # 保存结果
        if output_path is None:
            output_path = str(OUTPUT_DIR / f"after_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.png")
        
        # 如果返回的是URL，下载图片
        if hasattr(response.data[0], 'url') and response.data[0].url:
            import urllib.request
            urllib.request.urlretrieve(response.data[0].url, output_path)
            print(f"  ✅ After效果图已保存: {output_path}")
            return output_path
        
        # 如果返回的是base64
        if hasattr(response.data[0], 'b64_json') and response.data[0].b64_json:
            with open(output_path, "wb") as f:
                f.write(base64.b64decode(response.data[0].b64_json))
            print(f"  ✅ After效果图已保存: {output_path}")
            return output_path
            
    except Exception as e:
        print(f"  ❌ 生图失败: {e}")
        return None


def get_api_key_interactive():
    """交互式获取 API Key"""
    print("\n" + "="*50)
    print("文府 AI 形象诊断系统 v5.0 - AI 增强版")
    print("="*50)
    print("\n请选择分析模式:")
    print("  [1] GPT-4o Vision + GPT Image 2 (AI全自动)")
    print("  [2] 纯规则模式 (手动输入参数)")
    print("  [3] GPT-4o 分析 + 规则报告 (半自动)")
    
    while True:
        choice = input("\n选择 [1/2/3]: ").strip()
        if choice in ["1", "2", "3"]:
            break
        print("请输入 1/2/3")
    
    if choice == "2":
        return "rules", None
    
    # 需要API Key
    print("\n请输入 OpenAI API Key:")
    api_key = input("> ").strip()
    
    # 验证连接
    print("\n正在验证 API 连接...")
    try:
        client = OpenAI(api_key=api_key)
        client.models.list(limit=1)
        print("  ✅ API 连接成功!")
        return "openai", api_key
    except Exception as e:
        print(f"  ❌ API 连接失败: {e}")
        print("  降级到规则模式...")
        return "rules", None


# ==================== HTML报告生成 ====================
def generate_color_report(user_name, photo_base64, analysis):
    """生成色彩诊断卡 HTML（严格参照诊断卡模板）"""
    season_data = COLOR_SEASONS[analysis["season"]]
    season_key = analysis["season"]
    
    # 本人基色（参照模板左侧）
    base_colors = analysis.get("base_colors", {
        "cheek": ("脸颊", "#F3E5D0"), "mid_face": ("中庭", "#E8D5C4"), "neck": ("颈部", "#F5EDE4"),
        "lips": ("唇色", "#B87B7B"), "hair": ("发色", "#5C4838"), "eyes": ("瞳色", "#3D2B1F")
    })
    base_colors_html = ""
    for key, (name, hex_color) in base_colors.items():
        label = "本人基色" if key == "cheek" else ""
        base_colors_html += f'''
        <div class="base-color">
            <div style="background-color:{hex_color};width:48px;height:48px;border-radius:50%;border:2px solid rgba(107,66,38,0.15)"></div>
            <span style="font-size:10px;color:#8B7355;margin-top:4px;text-align:center;display:block">{name}</span>
        </div>'''
    
    # 推荐色（15色网格）
    recommended_html = ""
    for name, hex_color in season_data["recommended"][:15]:
        recommended_html += f'''
        <div class="color-swatch">
            <div style="background-color:{hex_color};width:56px;height:44px;border-radius:6px;border:1px solid rgba(0,0,0,0.08)"></div>
            <span style="font-size:9px;color:#6B5B4B;margin-top:3px;text-align:center;display:block">{name}</span>
            <span style="font-size:8px;color:#A09080;font-family:monospace">{hex_color}</span>
        </div>'''
    
    # 强调色
    accents_html = ""
    for name, hex_color in season_data.get("accents", [])[:6]:
        accents_html += f'''
        <div class="color-swatch">
            <div style="background-color:{hex_color};width:64px;height:40px;border-radius:6px;border:1px solid rgba(0,0,0,0.08)"></div>
            <span style="font-size:9px;color:#6B5B4B;margin-top:3px;text-align:center;display:block">{name}</span>
        </div>'''
    
    # 可用色
    usable_html = ""
    for name, hex_color in season_data.get("usable", [])[:4]:
        usable_html += f'''
        <div class="color-swatch">
            <div style="background-color:{hex_color};width:64px;height:40px;border-radius:6px;border:1px solid rgba(0,0,0,0.08)"></div>
            <span style="font-size:9px;color:#6B5B4B;margin-top:3px;text-align:center;display:block">{name}</span>
        </div>'''
    
    # 避雷色（带删除线标记）
    avoid_html = ""
    for name, hex_color in season_data.get("avoid", [])[:6]:
        avoid_html += f'''
        <div class="color-swatch" style="position:relative;opacity:0.7">
            <div style="background-color:{hex_color};width:56px;height:44px;border-radius:6px;border:1px solid rgba(0,0,0,0.08)"></div>
            <span style="font-size:9px;color:#6B5B4B;margin-top:3px;text-align:center;display:block">{name}</span>
            <span style="font-size:8px;color:#A09080;font-family:monospace">{hex_color}</span>
            <div style="position:absolute;top:12px;left:12px;right:12px;bottom:12px;border:2px solid #C0392B;border-radius:6px"></div>
        </div>'''
    
    # 次适合色
    secondary_html = ""
    for name, hex_color in season_data.get("secondary_suitable", [])[:6]:
        secondary_html += f'''
        <div class="color-swatch" style="opacity:0.85">
            <div style="background-color:{hex_color};width:56px;height:44px;border-radius:6px;border:1px solid rgba(0,0,0,0.08)"></div>
            <span style="font-size:9px;color:#6B5B4B;margin-top:3px;text-align:center;display:block">{name}</span>
            <span style="font-size:8px;color:#A09080;font-family:monospace">{hex_color}</span>
        </div>'''
    
    # 中性色（参照模板右侧）
    neutral_colors = analysis.get("neutral_colors", season_data.get("neutral_colors", []))
    neutral_html = ""
    if not neutral_colors and "accents" in season_data:
        neutral_colors = season_data.get("accents", [])[:6]
    for name, hex_color in (neutral_colors or [])[:6]:
        if isinstance(name, str) and isinstance(hex_color, str) and hex_color.startswith("#"):
            pass
        elif isinstance(name, tuple):
            name, hex_color = name
        else:
            continue
        neutral_html += f'''
        <div class="color-swatch">
            <div style="background-color:{hex_color};width:56px;height:44px;border-radius:6px;border:1px solid rgba(0,0,0,0.08)"></div>
            <span style="font-size:9px;color:#6B5B4B;margin-top:3px;text-align:center;display:block">{name}</span>
        </div>'''
    
    # 最适合色（参照模板右侧顶部）
    best_colors = analysis.get("best_colors", season_data.get("recommended", [])[:4])
    best_html = ""
    for item in best_colors[:4]:
        if isinstance(item, tuple):
            name, hex_color = item
            reason = ""
        elif isinstance(item, dict):
            name = item.get("name", "")
            hex_color = item.get("hex", "")
            reason = item.get("reason", "")
        else:
            continue
        best_html += f'''
        <div class="color-swatch">
            <div style="background-color:{hex_color};width:80px;height:60px;border-radius:8px;border:2px solid rgba(107,66,38,0.2)"></div>
            <span style="font-size:11px;color:#6B4226;margin-top:4px;text-align:center;display:block;font-weight:500">{name}</span>
            <span style="font-size:9px;color:#A09080;font-family:monospace">{hex_color}</span>
        </div>'''
    
    # 风格关键词
    keywords = analysis.get("style_keywords", season_data.get("keywords", [])[:4])
    keywords_html = "".join(f'<span class="keyword">{kw}</span>' for kw in (keywords or [])[:4])
    
    # 关键提示
    key_tips = analysis.get("key_tips", [
        f"底调偏{season_data['undertone']}，优先选择与底调协调的颜色",
        f"彩度{season_data['saturation']}，选择相应饱和度的颜色",
        f"对比度{season_data['contrast']}，保持穿搭过渡自然",
        f"首饰选{season_data['metal']}",
        f"妆容风格：{season_data['makeup']}"
    ])
    key_tips_html = "".join(f'<div style="font-size:12px;color:#8B7355;margin:4px 0;padding-left:16px;position:relative">'
                           f'<span style="position:absolute;left:0;color:#6B4226">•</span>{tip}</div>'
                           for tip in (key_tips or [])[:5])
    
    html = f'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>四季色彩诊断卡 - {user_name}</title>
<style>
* {{ margin:0; padding:0; box-sizing:border-box; }}
body {{ font-family:"PingFang SC","Hiragino Sans GB","Microsoft YaHei",sans-serif;
       background:#F5EDE4; color:#3D2B1F; max-width:900px; margin:0 auto;
       padding:20px; line-height:1.6; }}
.header {{ text-align:center; padding:30px 20px 20px; background:#FFFDF8; border-radius:16px 16px 0 0; margin-bottom:0; }}
.header h1 {{ font-size:32px; letter-spacing:6px; color:#6B4226; font-weight:300; }}
.header h2 {{ font-size:16px; color:#A08060; font-weight:400; letter-spacing:3px; margin-top:4px; }}
.section {{ background:#FFFDF8; border-radius:16px; padding:24px; margin:0 0 16px 0;
           box-shadow:0 2px 12px rgba(107,66,38,0.06); }}
.section-title {{ font-size:16px; color:#6B4226; font-weight:600; margin-bottom:16px;
                  padding-bottom:8px; border-bottom:1px solid #EDE0D0; letter-spacing:1px; }}
.profile-row {{ display:flex; gap:24px; align-items:flex-start; }}
.photo-box {{ width:220px; height:280px; border-radius:12px; overflow:hidden;
              background:#F0E6D6; display:flex; align-items:center; justify-content:center;
              border:2px solid #EDE0D0; flex-shrink:0; }}
.photo-box img {{ width:100%; height:100%; object-fit:cover; }}
.info-panel {{ flex:1; }}
.info-table {{ width:100%; border-collapse:collapse; margin:12px 0; }}
.info-table td {{ padding:8px 12px; font-size:13px; border-bottom:1px solid #F0E6D6; }}
.info-table td:first-child {{ color:#8B7355; font-weight:500; width:90px; }}
.season-badge {{ display:inline-block; background:#6B4226; color:#FFF;
                 padding:6px 20px; border-radius:24px; font-size:15px;
                 letter-spacing:2px; margin:8px 0; }}
.keywords {{ display:flex; gap:8px; flex-wrap:wrap; margin:12px 0; }}
.keyword {{ background:#F5EDE4; padding:6px 16px; border-radius:20px;
           font-size:12px; color:#8B7355; }}
.color-grid {{ display:flex; flex-wrap:wrap; gap:10px; }}
.color-swatch {{ text-align:center; }}
.desc {{ font-size:14px; color:#8B7355; font-style:italic; margin:8px 0;
         padding:8px 16px; background:#FAF5EF; border-radius:8px;
         border-left:3px solid #D4BFA4; }}
.two-col {{ display:grid; grid-template-columns:1fr 1fr; gap:16px; }}
.three-col {{ display:grid; grid-template-columns:1fr 1fr 1fr; gap:12px; }}
.base-colors-row {{ display:flex; gap:12px; flex-wrap:wrap; margin:12px 0; }}
.base-color {{ text-align:center; }}
.tag {{ display:inline-block; padding:2px 10px; border-radius:10px;
       font-size:11px; margin:2px; }}
.tag-warm {{ background:#FFF3E0; color:#E65100; }}
.tag-cool {{ background:#E3F2FD; color:#1565C0; }}
.tag-high {{ background:#FFEBEE; color:#C62828; }}
.tag-medium {{ background:#FFF8E1; color:#F57F17; }}
.comparison-note {{ font-size:12px; color:#A08060; margin-top:8px; font-style:italic; }}
.key-tips {{ background:#FAF5EF; border-radius:10px; padding:16px; margin:12px 0; border-left:3px solid #D4BFA4; }}
.footer {{ text-align:center; padding:20px; color:#A09080; font-size:11px;
           border-top:1px solid #EDE0D0; margin-top:20px; background:#FFFDF8; border-radius:0 0 16px 16px; }}
</style>
</head>
<body>
<div class="header">
    <h1>PERSONAL COLOR ANALYSIS</h1>
    <h2>四季色彩诊断卡</h2>
</div>

<div class="section">
    <div class="profile-row">
        <div class="photo-box">
            <img src="data:image/jpeg;base64,{photo_base64}" alt="profile" onerror="this.style.display='none';this.parentElement.innerHTML='<span style=\\'font-size:48px\\'>👤</span>'">
        </div>
        <div class="info-panel">
            <div class="season-badge">{season_key}</div>
            <p style="font-size:15px;color:#6B4226;margin:8px 0">{season_data['subtype']}</p>
            <table class="info-table">
                <tr><td>季型</td><td>{season_key}</td></tr>
                <tr><td>亚型</td><td>{season_data['subtype']}</td></tr>
                <tr><td>底调</td><td>{season_data['undertone']}</td></tr>
                <tr><td>彩度</td><td>{season_data['saturation']}</td></tr>
                <tr><td>对比度</td><td>{season_data['contrast']}</td></tr>
            </table>
            <div class="keywords">
                {keywords_html}
            </div>
        </div>
    </div>
    
    <div style="margin-top:20px">
        <div class="section-title">本人基色 / Personal Base Colors</div>
        <div class="base-colors-row">
            {base_colors_html}
        </div>
    </div>
</div>

<div class="section">
    <div class="section-title">最适合色对比 / Most Suitable Colors</div>
    <div class="color-grid">{best_html}</div>
    <div class="comparison-note">低饱和暖色调让肤色更均匀、自然、通透</div>
</div>

<div class="section">
    <div class="section-title">中性色对比 / Neutral Colors</div>
    <div class="color-grid">{neutral_html}</div>
    <div class="comparison-note">暖调中性色建立整体和谐柔光感</div>
</div>

<div class="section">
    <div class="section-title">推荐色 / Recommended Colors (15色)</div>
    <div class="color-grid">{recommended_html}</div>
</div>

<div class="two-col">
    <div class="section">
        <div class="section-title">强调色 / Accent Colors</div>
        <div class="color-grid">{accents_html}</div>
    </div>
    <div class="section">
        <div class="section-title">可用色 / Usable Colors</div>
        <div class="color-grid">{usable_html}</div>
    </div>
</div>

<div class="section">
    <div class="section-title">⚠️ 避雷色 / Colors to Avoid</div>
    <div class="color-grid">{avoid_html}</div>
</div>

<div class="section">
    <div class="section-title">次适合 / Secondary Suitable</div>
    <div class="color-grid">{secondary_html}</div>
</div>

<div class="section">
    <div class="section-title">关键提示 / Key Tips</div>
    <div class="key-tips">
        {key_tips_html}
    </div>
</div>

<div class="section">
    <div class="section-title">搭配建议</div>
    <p style="font-size:13px;line-height:1.8">
        <b>发型推荐：</b>{", ".join(season_data["hair"])}<br>
        <b>金属首饰：</b>{season_data["metal"]}<br>
        <b>面料选择：</b>{season_data["fabric"]}<br>
        <b>妆容风格：</b>{season_data["makeup"]}
    </p>
</div>

<div class="footer">
    <p>文府 AI 形象诊断系统 · 生成时间：{datetime.datetime.now().strftime("%Y-%m-%d %H:%M")}</p>
    <p>本报告仅供形象参考，不构成医学或专业建议</p>
</div>
</body>
</html>'''
    return html


def generate_image_report(user_name, photo_base64, analysis):
    """生成个人形象诊断总报告 HTML（严格参照参考图模板）"""
    season_data = COLOR_SEASONS[analysis["season"]]
    season_key = analysis["season"]
    
    # 色彩坐标
    undertone_pos = 75 if '暖' in season_data['undertone'] else 25
    value_pos = 35 if season_data['value'] in ['深','中深'] else 65
    saturation_pos = 35 if season_data['saturation'] in ['柔和','低'] else 70
    
    # 风格关键词
    style_kws = analysis.get("style_keywords", season_data['keywords'][:4])
    keywords_html = "".join(f'<span class="kw-pill">{kw}</span>' for kw in style_kws[:4])
    
    # 推荐色（12色，两行）
    colors_12 = season_data["recommended"][:12]
    color_swatches = "".join(
        f'<div class="color-dot" style="background:{hex}" title="{name}">'
        f'<span class="color-label">{name}</span><span class="color-hex">{hex}</span></div>'
        for name, hex in colors_12
    )
    
    # 穿搭风格（6套LOOK）
    outfit_styles = analysis.get("outfit_styles", [
        ("通勤", "燕麦米V领针织 + 驼色阔腿裤", "简约干练舒适"),
        ("休闲", "豆沙粉T恤 + 卡其A字半裙", "松弛自在"),
        ("社交", "暮色玫瑰方领针织裙", "温柔精致"),
        ("商务", "奶茶米西装 + 米白衬衫+直筒裤", "专业利落"),
        ("周末", "茶绿宽松毛衣 + 米色直筒牛仔", "自然随性"),
        ("度假", "陶土橘V领亚麻连衣裙", "轻盈度假风"),
    ])
    outfits_html = "".join(
        f'<div class="outfit-card"><div class="outfit-scene">{scene}</div>'
        f'<div class="outfit-photo"><span style="font-size:32px">👤</span></div>'
        f'<div class="outfit-name">{outfit}</div>'
        f'<div class="outfit-note">{note}</div></div>'
        for scene, outfit, note in outfit_styles
    )
    
    # 妆容指南
    makeup = analysis.get("makeup", {
        "brows": [("柔雾棕", "#6B4E34"), ("茶棕", "#8B6745")],
        "eyeshadow": [("奶茶", "#D4B890"), ("驼色", "#B8926E"), ("暖棕", "#8B5A3C"), ("砖红", "#A05C42"), ("香槟", "#E6D0B0")],
        "blush": [("蜜桃橘", "#E8A888"), ("豆沙粉", "#D09585")],
        "lips": [("豆沙裸粉", "#C88F7C"), ("枫糖棕", "#A46C55"), ("番茄橘", "#C06848"), ("暖奶茶", "#B0876E")],
        "philosophy": "自然柔和 · 低饱和 · 温暖感 · 提升亲和力"
    })
    
    # 发型
    hairstyles = analysis.get("hairstyles", [
        ("锁骨发", "修饰脸型百搭"), ("中长层次", "自然垂坠"), ("C卷", "温柔气质"), ("温柔偏分", "优雅知性")
    ])
    hairstyles_html = "".join(
        f'<div class="hair-card"><div class="hair-photo">💇</div>'
        f'<div class="hair-name">{name}</div><div class="hair-desc">{desc}</div></div>'
        for name, desc in hairstyles
    )
    
    # 发色
    hair_colors = analysis.get("hair_colors", season_data.get("hair", ["深茶棕", "暖金棕", "栗子色", "焦糖棕"])[:4])
    hair_color_data = analysis.get("hair_color_hex", [
        ("暖棕茶", "#5C3D28"), ("栗子棕", "#6B4423"), ("焦糖棕", "#7A5436"), ("奶茶棕", "#8B6745")
    ])
    hair_colors_html = "".join(
        f'<div class="hair-color-card"><div class="hair-color-swatch" style="background:{hex}"></div>'
        f'<div>{name}</div></div>'
        for name, hex in hair_color_data
    )
    
    # 饰品·眼镜·美瞳
    accessories = analysis.get("accessories", {
        "jewelry": ["小金饰耳环", "细链项链", "软皮手包"],
        "glasses": [("圆框玳瑁", "复古知性"), ("方圆琥珀金", "精致高级")],
        "contacts": [("暖棕", "#5C3D28"), ("蜂蜜棕", "#8B6745"), ("深琥珀", "#6B4E34")]
    })
    
    # 关键推荐
    key_recs = analysis.get("key_recommendations", [
        ("🎨 色彩首选", "暖色调：奶茶米、驼色、茶绿、陶土橘"),
        ("💍 金属首饰", f"选择{season_data.get('metal', '暖金')}系列"),
        ("💇 发色推荐", f"{'、'.join(season_data['hair'][:2])}"),
        ("💄 妆容风格", f"{season_data['makeup']}"),
        ("👗 穿搭轮廓", "柔和剪裁 + 垂坠感 + 强调腰线"),
        ("🧵 面料选择", f"{season_data['fabric']}"),
    ])
    key_recs_html = "".join(
        f'<div class="rec-card"><div class="rec-icon">{icon}</div>'
        f'<div class="rec-title">{title}</div><div class="rec-desc">{desc}</div></div>'
        for icon, (title, desc) in enumerate(key_recs, 1)
    )
    
    # 避雷清单
    avoids = season_data.get("avoid", [("荧光粉", "#FF1493"), ("纯黑", "#000000"), ("正红", "#FF0000"), ("冰蓝", "#00BFFF"), ("冷白", "#FFFFFF")])[:5]
    avoid_html = "".join(
        f'<div class="avoid-card"><div class="avoid-swatch" style="background:{hex}"></div>'
        f'<span class="avoid-x">✕</span><div>{name}</div></div>'
        for name, hex in avoids
    )

    html = f'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>个人形象诊断总报告 - {user_name}</title>
<style>
* {{ margin:0; padding:0; box-sizing:border-box; }}
body {{ font-family:"PingFang SC","Hiragino Sans GB","Microsoft YaHei",sans-serif;
       background:#F5EDE4; color:#3D2B1F; max-width:900px; margin:0 auto;
       padding:20px; line-height:1.6; }}
.header {{ text-align:center; padding:30px 20px 20px; background:#FFFDF8; border-radius:16px 16px 0 0; }}
.header h1 {{ font-size:30px; letter-spacing:5px; color:#6B4226; font-weight:300; }}
.header h2 {{ font-size:16px; color:#A08060; letter-spacing:3px; margin-top:4px; }}
.section {{ background:#FFFDF8; border-radius:16px; padding:24px; margin:0 0 16px 0;
           box-shadow:0 2px 12px rgba(107,66,38,0.06); }}
.section-title {{ font-size:16px; color:#6B4226; font-weight:600; margin-bottom:16px;
                  padding-bottom:8px; border-bottom:1px solid #EDE0D0; }}

/* Profile header */
.profile-header {{ display:flex; gap:24px; align-items:center; }}
.profile-photo {{ width:200px; height:260px; border-radius:12px; overflow:hidden;
                   background:#F0E6D6; border:2px solid #EDE0D0; flex-shrink:0;
                   display:flex; align-items:center; justify-content:center; font-size:48px; }}
.profile-photo img {{ width:100%; height:100%; object-fit:cover; }}
.profile-info {{ flex:1; }}
.season-box {{ background:#EDE0D0; border-radius:10px; padding:12px 20px; display:inline-block; margin:8px 0; }}
.season-box .cn {{ font-size:20px; color:#6B4226; font-weight:600; }}
.season-box .en {{ font-size:12px; color:#A08060; }}
.tagline {{ font-size:14px; color:#8B7355; font-style:italic; margin:8px 0; }}

/* Sliders */
.slider-row {{ display:flex; align-items:center; gap:8px; margin:6px 0; }}
.slider-label {{ font-size:12px; color:#8B7355; width:50px; text-align:right; }}
.slider-bar {{ flex:1; height:6px; background:#EDE0D0; border-radius:3px; position:relative; }}
.slider-fill {{ height:100%; border-radius:3px; background:#C77D5C; }}
.slider-end {{ font-size:10px; color:#A09080; }}

/* Keywords */
.kw-pills {{ display:flex; gap:8px; flex-wrap:wrap; margin:10px 0; }}
.kw-pill {{ background:#EDE0D0; padding:4px 16px; border-radius:20px; font-size:12px; color:#8B7355; }}

/* Colors */
.color-grid {{ display:flex; flex-wrap:wrap; gap:10px; }}
.color-dot {{ text-align:center; width:72px; }}
.color-dot > div {{ width:56px; height:40px; border-radius:8px; margin:0 auto; border:1px solid rgba(0,0,0,0.06); }}
.color-label {{ font-size:10px; color:#6B5B4B; display:block; margin-top:3px; }}
.color-hex {{ font-size:8px; color:#A09080; font-family:monospace; }}

/* Outfits */
.outfits-grid {{ display:grid; grid-template-columns:repeat(3,1fr); gap:12px; }}
.outfit-card {{ background:#FAF5EF; border-radius:10px; padding:12px; text-align:center; }}
.outfit-scene {{ font-size:10px; color:#A08060; margin-bottom:4px; }}
.outfit-photo {{ height:120px; background:#F0E6D6; border-radius:8px; display:flex; align-items:center; justify-content:center; margin:6px 0; }}
.outfit-name {{ font-size:11px; color:#6B4226; font-weight:500; margin:4px 0; }}
.outfit-note {{ font-size:10px; color:#8B7355; }}
.style-tip {{ font-size:13px; color:#8B7355; font-style:italic; margin:12px 0; text-align:center; }}

/* Makeup */
.makeup-section {{ margin:12px 0; }}
.makeup-row {{ display:flex; gap:16px; flex-wrap:wrap; }}
.makeup-item {{ flex:1; min-width:140px; }}
.makeup-item h4 {{ font-size:13px; color:#6B4226; margin-bottom:6px; }}
.makeup-colors {{ display:flex; gap:6px; flex-wrap:wrap; }}
.makeup-swatch {{ width:40px; height:30px; border-radius:6px; border:1px solid rgba(0,0,0,0.08); display:flex; align-items:center; justify-content:center; font-size:8px; color:#FFF; text-shadow:0 0 2px rgba(0,0,0,0.5); }}
.makeup-philosophy {{ font-size:13px; color:#8B7355; font-style:italic; text-align:center; margin:12px 0; }}

/* Hair */
.hair-grid {{ display:grid; grid-template-columns:repeat(4,1fr); gap:10px; }}
.hair-card {{ text-align:center; }}
.hair-photo {{ height:80px; background:#F0E6D6; border-radius:8px; display:flex; align-items:center; justify-content:center; font-size:24px; margin-bottom:4px; }}
.hair-name {{ font-size:11px; color:#6B4226; font-weight:500; }}
.hair-desc {{ font-size:10px; color:#8B7355; }}
.hair-colors-row {{ display:flex; gap:10px; }}
.hair-color-card {{ text-align:center; }}
.hair-color-swatch {{ width:48px; height:48px; border-radius:50%; border:2px solid #EDE0D0; margin:0 auto 4px; }}

/* Accessories */
.acc-grid {{ display:grid; grid-template-columns:repeat(3,1fr); gap:16px; }}
.acc-item h4 {{ font-size:13px; color:#6B4226; margin-bottom:8px; }}
.acc-list {{ font-size:12px; color:#8B7355; line-height:1.8; }}

/* Key recs */
.recs-grid {{ display:grid; grid-template-columns:repeat(3,1fr); gap:12px; }}
.rec-card {{ background:#FAF5EF; border-radius:10px; padding:14px; text-align:center; border-left:3px solid #D4BFA4; }}
.rec-icon {{ font-size:20px; margin-bottom:4px; }}
.rec-title {{ font-size:12px; color:#6B4226; font-weight:500; }}
.rec-desc {{ font-size:11px; color:#8B7355; margin-top:4px; }}

/* Avoid */
.avoid-grid {{ display:flex; gap:12px; flex-wrap:wrap; }}
.avoid-card {{ text-align:center; position:relative; }}
.avoid-swatch {{ width:56px; height:40px; border-radius:8px; margin:0 auto; }}
.avoid-x {{ position:absolute; top:8px; left:50%; transform:translateX(-50%); font-size:18px; color:#C0392B; font-weight:bold; }}
.footer {{ text-align:center; padding:20px; color:#A09080; font-size:11px; background:#FFFDF8; border-radius:0 0 16px 16px; }}
</style>
</head>
<body>
<div class="header">
    <h1>PERSONAL IMAGE REPORT</h1>
    <h2>个人形象诊断总报告</h2>
</div>

<div class="section">
    <div class="profile-header">
        <div class="profile-photo">
            <img src="data:image/jpeg;base64,{photo_base64}" alt="profile" onerror="this.style.display='none';this.parentElement.innerHTML='👤'">
        </div>
        <div class="profile-info">
            <div class="season-box"><span class="cn">{season_key}</span> <span class="en">{season_data['subtype']}</span></div>
            <div class="tagline">「柔和轮廓,精致成熟,轻松的高级感。」</div>
            <div style="margin-top:12px">
                <div class="slider-row"><span class="slider-label">底调</span><span class="slider-end">冷</span><div class="slider-bar"><div class="slider-fill" style="width:{undertone_pos}%"></div></div><span class="slider-end">暖</span></div>
                <div class="slider-row"><span class="slider-label">明度</span><span class="slider-end">深</span><div class="slider-bar"><div class="slider-fill" style="width:{value_pos}%"></div></div><span class="slider-end">浅</span></div>
                <div class="slider-row"><span class="slider-label">彩度</span><span class="slider-end">低</span><div class="slider-bar"><div class="slider-fill" style="width:{saturation_pos}%"></div></div><span class="slider-end">高</span></div>
            </div>
            <div class="kw-pills">{keywords_html}</div>
        </div>
    </div>
    
    <div style="margin-top:16px">
        <div class="section-title">推荐色</div>
        <div class="color-grid">{color_swatches}</div>
    </div>
</div>

<div class="section">
    <div class="section-title">穿搭风格</div>
    <div class="outfits-grid">{outfits_html}</div>
    <div class="style-tip">「定义腰线 · 柔和结构 · 垂坠感 · 高腰 · 直筒或阔腿 · A字半裙」</div>
</div>

<div class="section">
    <div class="section-title">妆容指南</div>
    <div class="makeup-philosophy">「{makeup.get('philosophy', '自然柔和 · 低饱和 · 温暖感 · 提升亲和力')}」</div>
    <div class="makeup-row">
        <div class="makeup-item"><h4>眉型</h4><div class="makeup-colors">
            {"".join(f'<div class="makeup-swatch" style="background:{hex}">{name[:2]}</div>' for name, hex in makeup.get('brows', [])[:2])}
        </div></div>
        <div class="makeup-item"><h4>眼影</h4><div class="makeup-colors">
            {"".join(f'<div class="makeup-swatch" style="background:{hex}">{name[:2]}</div>' for name, hex in makeup.get('eyeshadow', [])[:5])}
        </div></div>
        <div class="makeup-item"><h4>腮红</h4><div class="makeup-colors">
            {"".join(f'<div class="makeup-swatch" style="background:{hex}">{name[:2]}</div>' for name, hex in makeup.get('blush', [])[:2])}
        </div></div>
        <div class="makeup-item"><h4>唇色</h4><div class="makeup-colors">
            {"".join(f'<div class="makeup-swatch" style="background:{hex}">{name[:2]}</div>' for name, hex in makeup.get('lips', [])[:4])}
        </div></div>
    </div>
</div>

<div class="section">
    <div class="section-title">发型 · 发色</div>
    <div style="margin-bottom:12px"><b style="font-size:13px;color:#6B4226">推荐发型</b>
        <div class="hair-grid">{hairstyles_html}</div>
    </div>
    <div><b style="font-size:13px;color:#6B4226">推荐发色</b>
        <div class="hair-colors-row">{hair_colors_html}</div>
    </div>
</div>

<div class="section">
    <div class="section-title">饰品 · 眼镜 · 美瞳</div>
    <div class="acc-grid">
        <div class="acc-item"><h4>💍 首饰</h4><div class="acc-list">{"<br>".join(accessories.get('jewelry', []))}</div></div>
        <div class="acc-item"><h4>👓 眼镜</h4><div class="acc-list">{"<br>".join(f"{n} ({d})" for n, d in accessories.get('glasses', []))}</div></div>
        <div class="acc-item"><h4>👁 美瞳</h4><div class="acc-list">{"<br>".join(f'{n} <span style="display:inline-block;width:12px;height:12px;border-radius:50%;background:{h};vertical-align:middle"></span>' for n, h in accessories.get('contacts', []))}</div></div>
    </div>
</div>

<div class="section">
    <div class="section-title">关键推荐</div>
    <div class="recs-grid">
        {"".join(f'<div class="rec-card"><div class="rec-icon">{icon}</div><div class="rec-title">{title}</div><div class="rec-desc">{desc}</div></div>' for icon, (title, desc) in enumerate(key_recs, 1))}
    </div>
</div>

<div class="section">
    <div class="section-title">⚠️ 避雷清单</div>
    <div class="avoid-grid">{avoid_html}</div>
</div>

<div class="footer">
    <p>文府 AI 形象诊断系统 · {datetime.datetime.now().strftime("%Y-%m-%d %H:%M")}</p>
    <p>本报告仅供形象参考，不构成医学或专业建议</p>
</div>
</body>
</html>'''
    return html





def generate_master_report(user_name, photo_base64, analysis):
    """生成5合1全能总报告 HTML（严格参照综合参考图）"""
    season_data = COLOR_SEASONS[analysis["season"]]
    season_key = analysis["season"]
    
    # 色彩坐标
    undertone_pos = 75 if '暖' in season_data['undertone'] else 25
    value_pos = 35 if season_data['value'] in ['深','中深'] else 65
    saturation_pos = 35 if season_data['saturation'] in ['柔和','低'] else 70
    
    # 风格关键词
    style_kws = analysis.get("style_keywords", season_data['keywords'][:4])
    keywords_html = "".join(f'<span class="kw-pill">{kw}</span>' for kw in style_kws[:4])
    
    # 推荐色（12色，两行）
    colors_12 = season_data["recommended"][:12]
    color_swatches = "".join(
        f'<div class="color-dot" style="background:{hex}" title="{name}">'
        f'<span class="color-label">{name}</span><span class="color-hex">{hex}</span></div>'
        for name, hex in colors_12
    )
    
    # 穿搭风格（6套LOOK）
    outfit_styles = analysis.get("outfit_styles", [
        ("通勤", "燕麦米V领针织 + 驼色阔腿裤", "简约干练舒适"),
        ("休闲", "豆沙粉T恤 + 卡其A字半裙", "松弛自在"),
        ("社交", "暮色玫瑰方领针织裙", "温柔精致"),
        ("商务", "奶茶米西装 + 米白衬衫+直筒裤", "专业利落"),
        ("周末", "茶绿宽松毛衣 + 米色直筒牛仔", "自然随性"),
        ("度假", "陶土橘V领亚麻连衣裙", "轻盈度假风"),
    ])
    outfits_html = "".join(
        f'<div class="outfit-card"><div class="outfit-scene">{scene}</div>'
        f'<div class="outfit-photo"><span style="font-size:32px">👤</span></div>'
        f'<div class="outfit-name">{outfit}</div>'
        f'<div class="outfit-note">{note}</div></div>'
        for scene, outfit, note in outfit_styles
    )
    
    # 妆容指南
    makeup = analysis.get("makeup", {
        "brows": [("柔雾棕", "#6B4E34"), ("茶棕", "#8B6745")],
        "eyeshadow": [("奶茶", "#D4B890"), ("驼色", "#B8926E"), ("暖棕", "#8B5A3C"), ("砖红", "#A05C42"), ("香槟", "#E6D0B0")],
        "blush": [("蜜桃橘", "#E8A888"), ("豆沙粉", "#D09585")],
        "lips": [("豆沙裸粉", "#C88F7C"), ("枫糖棕", "#A46C55"), ("番茄橘", "#C06848"), ("暖奶茶", "#B0876E")],
        "philosophy": "自然柔和 · 低饱和 · 温暖感 · 提升亲和力"
    })
    makeup_brows = "".join(f'<div class="makeup-swatch" style="background:{hex}">{name[:2]}</div>' for name, hex in makeup.get("brows", [])[:2])
    makeup_eyes = "".join(f'<div class="makeup-swatch" style="background:{hex}">{name[:2]}</div>' for name, hex in makeup.get("eyeshadow", [])[:5])
    makeup_blush = "".join(f'<div class="makeup-swatch" style="background:{hex}">{name[:2]}</div>' for name, hex in makeup.get("blush", [])[:2])
    makeup_lips = "".join(f'<div class="makeup-swatch" style="background:{hex}">{name[:2]}</div>' for name, hex in makeup.get("lips", [])[:4])
    
    # 发型
    hairstyles = analysis.get("hairstyles", [
        ("锁骨发", "修饰脸型百搭"), ("中长层次", "自然垂坠"), ("C卷", "温柔气质"), ("温柔偏分", "优雅知性")
    ])
    hairstyles_html = "".join(
        f'<div class="hair-card"><div class="hair-photo">💇</div>'
        f'<div class="hair-name">{name}</div><div class="hair-desc">{desc}</div></div>'
        for name, desc in hairstyles
    )
    
    # 发色
    hair_color_data = analysis.get("hair_color_hex", [
        ("暖棕茶", "#5C3D28"), ("栗子棕", "#6B4423"), ("焦糖棕", "#7A5436"), ("奶茶棕", "#8B6745")
    ])
    hair_colors_html = "".join(
        f'<div class="hair-color-card"><div class="hair-color-swatch" style="background:{hex}"></div>'
        f'<div>{name}</div></div>'
        for name, hex in hair_color_data
    )
    
    # 饰品·眼镜·美瞳
    accessories = analysis.get("accessories", {
        "jewelry": ["小金饰耳环", "细链项链", "软皮手包"],
        "glasses": [("圆框玳瑁", "复古知性"), ("方圆琥珀金", "精致高级")],
        "contacts": [("暖棕", "#5C3D28"), ("蜂蜜棕", "#8B6745"), ("深琥珀", "#6B4E34")]
    })
    
    # 关键推荐
    key_recs = analysis.get("key_recommendations", [
        ("首选暖色调", "奶茶色、驼色、茶绿"),
        ("金属首饰", "选暖金系列"),
        ("发色推荐", "暖棕茶色系"),
        ("妆容风格", "柔雾低饱和"),
        ("穿搭轮廓", "柔和+垂坠+腰线"),
        ("面料选择", "哑光棉麻羊毛"),
    ])
    key_recs_html = "".join(
        f'<div class="rec-card"><div class="rec-icon">{i}</div>'
        f'<div class="rec-title">{title}</div><div class="rec-desc">{desc}</div></div>'
        for i, (title, desc) in enumerate(key_recs, 1)
    )
    
    # 避雷清单
    avoids = analysis.get("avoids", [
        ("荧光/高饱和", "亮绿/亮粉/亮蓝"),
        ("冷银金属", "灰蓝冷调"),
        ("纯黑底色", "过于沉重"),
        ("冰白/冷调", "刺眼不协调"),
        ("浓妆/重色", "紫红暗沉"),
    ])
    avoid_colors_data = {
        "荧光/高饱和": ["#00FF00", "#FF1493", "#00BFFF"],
        "冷银金属": ["#C0C0C0", "#6495ED"],
        "纯黑底色": ["#000000", "#1C1C1C"],
        "冰白/冷调": ["#FFFFFF", "#E0F0FF"],
        "浓妆/重色": ["#800040", "#4B0082"],
    }
    avoid_html = ""
    for (name, reason), colors in zip(avoids, avoid_colors_data.values()):
        dots = "".join(f'<span class="avoid-dot" style="background:{c}"></span>' for c in colors)
        avoid_html += f'<div class="avoid-card"><div class="avoid-label">✕ {name}</div>'\
                      f'<div class="avoid-colors">{dots}</div>'\
                      f'<div class="avoid-reason">{reason}</div></div>'

    html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>个人形象诊断总报告 - {user_name}</title>
<style>
* {{ margin:0; padding:0; box-sizing:border-box; }}
body {{ font-family:"PingFang SC","Hiragino Sans GB","Microsoft YaHei",sans-serif;
       background:#F5EDE4; color:#3D2B1F; max-width:960px; margin:0 auto;
       padding:0; line-height:1.6; }}
.page {{ background:#FFFDF8; max-width:960px; margin:0 auto; }}
.header {{ text-align:center; padding:40px 20px 24px; }}
.header h1 {{ font-size:36px; letter-spacing:6px; color:#6B4226; font-weight:300; }}
.header h2 {{ font-size:18px; color:#A08060; letter-spacing:4px; margin-top:4px; }}

/* Profile */
.profile-section {{ display:flex; gap:32px; padding:24px 32px; background:#FFFDF8; }}
.profile-photo {{ width:280px; height:360px; border-radius:16px; overflow:hidden;
                   background:#F0E6D6; border:2px solid #EDE0D0; flex-shrink:0;
                   display:flex; align-items:center; justify-content:center; font-size:64px; }}
.profile-photo img {{ width:100%; height:100%; object-fit:cover; }}
.profile-info {{ flex:1; }}
.season-box {{ background:#EDE0D0; border-radius:12px; padding:16px 24px; display:inline-block; margin:8px 0; }}
.season-box .cn {{ font-size:24px; color:#6B4226; font-weight:600; }}
.season-box .en {{ font-size:14px; color:#A08060; }}
.tagline {{ font-size:16px; color:#8B7355; font-style:italic; margin:12px 0; }}

/* Sliders */
.slider-row {{ display:flex; align-items:center; gap:10px; margin:8px 0; }}
.slider-label {{ font-size:13px; color:#8B7355; width:60px; text-align:right; }}
.slider-bar {{ flex:1; height:8px; background:#EDE0D0; border-radius:4px; position:relative; }}
.slider-fill {{ height:100%; border-radius:4px; background:#C77D5C; }}
.slider-end {{ font-size:11px; color:#A09080; }}

/* Keywords */
.kw-pills {{ display:flex; gap:10px; flex-wrap:wrap; margin:12px 0; }}
.kw-pill {{ background:#EDE0D0; padding:6px 18px; border-radius:24px; font-size:13px; color:#8B7355; }}

/* Colors */
.color-grid {{ display:flex; flex-wrap:wrap; gap:12px; margin:8px 0; }}
.color-dot {{ text-align:center; width:72px; }}
.color-dot > div {{ width:56px; height:40px; border-radius:8px; margin:0 auto; border:1px solid rgba(0,0,0,0.06); }}
.color-label {{ font-size:11px; color:#6B5B4B; display:block; margin-top:4px; }}
.color-hex {{ font-size:9px; color:#A09080; font-family:monospace; }}

/* Section */
.section {{ padding:24px 32px; border-top:1px solid #EDE0D0; }}
.section-title {{ font-size:18px; color:#6B4226; font-weight:600; margin-bottom:16px; padding-bottom:8px; border-bottom:2px solid #EDE0D0; }}

/* Outfits */
.outfits-grid {{ display:grid; grid-template-columns:repeat(3,1fr); gap:16px; }}
.outfit-card {{ background:#FAF5EF; border-radius:12px; padding:12px; text-align:center; }}
.outfit-scene {{ font-size:11px; color:#A08060; margin-bottom:4px; font-weight:500; }}
.outfit-photo {{ height:140px; background:#F0E6D6; border-radius:8px; display:flex; align-items:center; justify-content:center; margin:8px 0; }}
.outfit-name {{ font-size:12px; color:#6B4226; font-weight:500; margin:6px 0; }}
.outfit-note {{ font-size:11px; color:#8B7355; }}
.style-tip {{ font-size:14px; color:#8B7355; font-style:italic; margin:16px 0 0 0; text-align:center; }}

/* Makeup */
.makeup-row {{ display:flex; gap:20px; flex-wrap:wrap; }}
.makeup-item {{ flex:1; min-width:140px; }}
.makeup-item h4 {{ font-size:14px; color:#6B4226; margin-bottom:8px; }}
.makeup-colors {{ display:flex; gap:8px; flex-wrap:wrap; }}
.makeup-swatch {{ width:44px; height:32px; border-radius:8px; border:1px solid rgba(0,0,0,0.08); display:flex; align-items:center; justify-content:center; font-size:9px; color:#FFF; text-shadow:0 0 2px rgba(0,0,0,0.5); }}
.makeup-philosophy {{ font-size:15px; color:#8B7355; font-style:italic; text-align:center; margin:16px 0 0 0; }}

/* Hair */
.hair-section {{ display:grid; grid-template-columns:1fr 1fr; gap:24px; }}
.hair-grid {{ display:grid; grid-template-columns:repeat(4,1fr); gap:10px; }}
.hair-card {{ text-align:center; }}
.hair-photo {{ height:90px; background:#F0E6D6; border-radius:10px; display:flex; align-items:center; justify-content:center; font-size:28px; margin-bottom:6px; }}
.hair-name {{ font-size:12px; color:#6B4226; font-weight:500; }}
.hair-desc {{ font-size:10px; color:#8B7355; }}
.hair-colors-row {{ display:flex; gap:12px; align-items:center; }}
.hair-color-card {{ text-align:center; }}
.hair-color-swatch {{ width:56px; height:56px; border-radius:50%; border:2px solid #EDE0D0; margin:0 auto 4px; }}

/* Accessories */
.acc-grid {{ display:grid; grid-template-columns:repeat(3,1fr); gap:20px; }}
.acc-item h4 {{ font-size:14px; color:#6B4226; margin-bottom:10px; }}
.acc-item ul {{ list-style:none; padding:0; }}
.acc-item li {{ font-size:12px; color:#8B7355; margin:6px 0; padding-left:16px; position:relative; }}
.acc-item li::before {{ content:"•"; position:absolute; left:0; color:#C77D5C; }}
.contact-color {{ display:inline-block; width:14px; height:14px; border-radius:50%; vertical-align:middle; margin-right:4px; border:1px solid #ccc; }}

/* Key recs */
.recs-grid {{ display:grid; grid-template-columns:repeat(3,1fr); gap:14px; }}
.rec-card {{ background:#FAF5EF; border-radius:12px; padding:16px; text-align:center; border-left:3px solid #D4BFA4; }}
.rec-icon {{ font-size:22px; margin-bottom:4px; }}
.rec-title {{ font-size:12px; color:#6B4226; font-weight:500; }}
.rec-desc {{ font-size:11px; color:#8B7355; margin-top:4px; }}

/* Avoid */
.avoid-grid {{ display:flex; gap:14px; flex-wrap:wrap; }}
.avoid-card {{ text-align:center; background:#FFF5F5; border-radius:12px; padding:14px; min-width:140px; flex:1; border:1px solid #FFE0E0; }}
.avoid-label {{ font-size:12px; color:#C0392B; font-weight:500; margin-bottom:8px; }}
.avoid-colors {{ display:flex; gap:4px; justify-content:center; margin-bottom:6px; }}
.avoid-dot {{ width:24px; height:24px; border-radius:6px; }}
.avoid-reason {{ font-size:10px; color:#999; }}

.footer {{ text-align:center; padding:24px; color:#A09080; font-size:11px; border-top:1px solid #EDE0D0; }}
</style>
</head>
<body>
<div class="page">
<div class="header">
    <h1>PERSONAL IMAGE REPORT</h1>
    <h2>个人形象诊断总报告</h2>
</div>

<div class="profile-section">
    <div class="profile-photo">
        <img src="data:image/jpeg;base64,{photo_base64}" alt="profile" onerror="this.style.display='none';this.parentElement.innerHTML='👤'">
    </div>
    <div class="profile-info">
        <div class="season-box"><span class="cn">{season_key}</span> <span class="en">{season_data['subtype']}</span></div>
        <div class="tagline">「柔和轮廓,精致成熟,轻松的高级感。」</div>
        <div style="margin-top:16px">
            <div class="section-title" style="font-size:14px;border:none;padding:0;margin:0 0 8px 0">色彩坐标</div>
            <div class="slider-row"><span class="slider-label">底调</span><span class="slider-end">冷</span><div class="slider-bar"><div class="slider-fill" style="width:{undertone_pos}%"></div></div><span class="slider-end">暖</span></div>
            <div class="slider-row"><span class="slider-label">明度</span><span class="slider-end">深</span><div class="slider-bar"><div class="slider-fill" style="width:{value_pos}%;background:#A08060"></div></div><span class="slider-end">浅</span></div>
            <div class="slider-row"><span class="slider-label">彩度</span><span class="slider-end">低</span><div class="slider-bar"><div class="slider-fill" style="width:{saturation_pos}%;background:#D4A495"></div></div><span class="slider-end">高</span></div>
        </div>
        <div class="kw-pills">{keywords_html}</div>
    </div>
</div>

<div class="section">
    <div class="section-title">推荐色</div>
    <div class="color-grid">{color_swatches}</div>
</div>

<div class="section">
    <div class="section-title">穿搭风格</div>
    <div class="outfits-grid">{outfits_html}</div>
    <div class="style-tip">「定义腰线 · 柔和结构 · 垂坠感 · 高腰 · 直筒或阔腿 · A字半裙」</div>
</div>

<div class="section">
    <div class="section-title">妆容指南</div>
    <div class="makeup-row">
        <div class="makeup-item"><h4>眉型</h4><div class="makeup-colors">{makeup_brows}</div></div>
        <div class="makeup-item"><h4>眼影</h4><div class="makeup-colors">{makeup_eyes}</div></div>
        <div class="makeup-item"><h4>腮红</h4><div class="makeup-colors">{makeup_blush}</div></div>
        <div class="makeup-item"><h4>唇色</h4><div class="makeup-colors">{makeup_lips}</div></div>
    </div>
    <div class="makeup-philosophy">「{makeup.get('philosophy', '自然柔和 · 低饱和 · 温暖感 · 提升亲和力')}」</div>
</div>

<div class="section">
    <div class="section-title">发型 · 发色</div>
    <div class="hair-section">
        <div>
            <div style="font-size:14px;color:#6B4226;font-weight:500;margin-bottom:10px">推荐发型</div>
            <div class="hair-grid">{hairstyles_html}</div>
        </div>
        <div>
            <div style="font-size:14px;color:#6B4226;font-weight:500;margin-bottom:10px">推荐发色</div>
            <div class="hair-colors-row">{hair_colors_html}</div>
        </div>
    </div>
</div>

<div class="section">
    <div class="section-title">饰品 · 眼镜 · 美瞳</div>
    <div class="acc-grid">
        <div class="acc-item"><h4>💍 首饰</h4><ul>{" ".join(f"<li>{j}</li>" for j in accessories.get('jewelry', []))}</ul></div>
        <div class="acc-item"><h4>👓 眼镜</h4><ul>{" ".join(f'<li>{n} ({d})</li>' for n, d in accessories.get('glasses', []))}</ul></div>
        <div class="acc-item"><h4>👁 美瞳</h4><ul>{" ".join(f'<li><span class="contact-color" style="background:{h}"></span>{n}</li>' for n, h in accessories.get('contacts', []))}</ul></div>
    </div>
</div>

<div class="section">
    <div class="section-title">关键推荐</div>
    <div class="recs-grid">{key_recs_html}</div>
</div>

<div class="section">
    <div class="section-title">⚠️ 避雷清单</div>
    <div class="avoid-grid">{avoid_html}</div>
</div>

<div class="footer">
    <p>文府 AI 形象诊断系统 · {datetime.datetime.now().strftime("%Y-%m-%d %H:%M")}</p>
    <p>本报告仅供形象参考，不构成医学或专业建议</p>
</div>
</div>
</body>
</html>"""
    return html




def generate_facial_report(user_name, photo_base64, analysis):
    """生成五官美学升级报告 HTML（严格参照参考图模板）"""
    facial = analysis.get("facial", {})
    
    # 原始观察
    observations = facial.get("observations", {
        "眉毛": "眉型偏淡/散，眉尾不够清晰",
        "眼部": "上睑脂肪略厚，眼神略显疲惫", 
        "鼻部": "鼻梁偏低，鼻头略圆润",
        "面部轮廓": "下颌线不够清晰，面颊略圆润",
        "唇部": "唇形不够清晰，唇色偏淡",
        "皮肤": "肤色不均，毛孔略明显"
    })
    
    # 优势
    advantages = facial.get("advantages", [
        "三庭五眼比例基本正常", "五官基础良好", "唇形自然", "辨识度高"
    ])
    
    # 优化机会
    opps = facial.get("opportunities", [
        "提升眼部神采", "增强鼻部立体感", "唇部精致化", "皮肤质感提升"
    ])
    
    # 6个标注点
    annotations = facial.get("annotations", [
        ("01", "眉毛", "眉型优化", "修剪整齐，眉峰眉尾更清晰"),
        ("02", "眼部", "眼神提升", "改善上睑状态，眼睛更有神"),
        ("03", "鼻部", "鼻部立体", "鼻梁微挺，鼻头精致"),
        ("04", "轮廓", "轮廓收紧", "下颌线更清晰，面部更紧致"),
        ("05", "唇部", "口周优化", "唇形更精致，口周干净"),
        ("06", "皮肤", "肤质提升", "肤色均匀，自然透亮")
    ])
    
    # 核心变化点
    upgrades = facial.get("upgrades", [
        "眼睛更有神", "鼻子更立体", "轮廓更清晰",
        "口周更精致", "皮肤更干净", "整体更上镜"
    ])
    
    # 建议动作
    actions = facial.get("actions", [
        ("01 眉型优化", "修眉+眉型设计", "提升眉部精神度"),
        ("02 眼部提升", "改善眼周状态", "上睑脂肪处理/消水肿", "眼神更有神"),
        ("03 鼻部微调", "鼻梁/鼻头微调", "更立体协调"),
        ("04 轮廓收紧", "下颌线清晰化", "更立体"),
        ("05 唇部优化", "唇形精致化", "干净自然"),
        ("06 皮肤管理", "光电嫩肤/护肤", "均匀透亮")
    ])
    
    # 优先级矩阵
    priorities = facial.get("priorities", {
        "priority": ["眉毛修型", "皮肤管理", "眼神提升"],
        "can_try": ["自然眉妆", "基础轻医美", "唇部精致"],
        "can_evaluate": ["鼻部微调", "轮廓线"],
        "caution": ["骨骼项目", "明显侵入性医美"]
    })
    
    # 五官比例策略
    proportion_strategies = facial.get("proportion_strategies", [
        "三庭比例协调，优化中庭结构",
        "眉眼鼻三角关系优化",
        "中面部立体感增强",
        "下颌线清晰化",
        "正脸侧脸轮廓统一"
    ])
    
    # 推荐表情
    expressions = facial.get("expressions", [
        ("LOOK 01", "日常通勤", "自然自信"),
        ("LOOK 02", "周末出街", "松弛有度"),
        ("LOOK 03", "约会拍照", "精致高级")
    ])
    
    # 细节说明
    details = facial.get("details", [
        "眉型更清晰有精神",
        "眼神明亮有活力",
        "鼻子协调立体",
        "下颌线清晰",
        "唇口干净自然",
        "肤色均匀透亮"
    ])
    
    summary = facial.get("summary", 
        f"在保留{user_name}个人特色的基础上，通过五官比例优化和轮廓精修，"
        "呈现更立体、精致、自然的升级版本，整体更有气质和高级感。"
    )
    
    ann_html = "".join(
        f'<div class="ann-item"><span class="ann-num">{num}</span>'
        f'<span class="ann-label">{label}</span>'
        f'<span class="ann-desc">{desc}</span></div>'
        for num, label, _, desc in annotations
    )
    
    obs_html = ""
    if isinstance(observations, dict):
        obs_html = "".join(f'<li style="font-size:12px;color:#8B7355;margin:3px 0;padding-left:14px;position:relative">'
                          f'<span style="position:absolute;left:0;color:#C0392B">•</span>{obs}</li>'
                          for obs in observations.values())
    else:
        obs_html = ""
    
    upgrades_html = "".join(
        f'<li style="font-size:12px;color:#555;margin:4px 0;padding-left:16px;position:relative">'
        f'<span style="position:absolute;left:0;color:#27AE60;font-weight:bold">✓</span>{up}</li>'
        for up in upgrades
    )
    
    actions_html = "".join(
        f'<div class="action-item"><span class="action-num">{num}</span>'
        f'<div><b style="font-size:12px;color:#1B3A5C">{name}</b><br>'
        f'<span style="font-size:11px;color:#666">{method}</span></div></div>'
        for num, name, method, _ in actions
    )
    
    # 优先级
    prio_html = ""
    for level, (label, items, color) in [
        ("priority", "优先改善", priorities.get("priority", []), "#E74C3C"),
        ("try", "可尝试", priorities.get("can_try", []), "#F39C12"),
        ("evaluate", "可评估", priorities.get("can_evaluate", []), "#F1C40F"),
        ("caution", "需谨慎", priorities.get("caution", []), "#95A5A6"),
    ]:
        if items:
            prio_html += f'<div class="prio-col" style="border-top:3px solid {color}"><b style="font-size:11px;color:{color}">{label}</b>'
            for item in items:
                prio_html += f'<div style="font-size:11px;color:#555;margin:4px 0">{item}</div>'
            prio_html += '</div>'
    
    expr_html = "".join(
        f'<div class="expr-card"><div class="expr-photo">👤</div>'
        f'<div class="expr-id">{eid}</div><div class="expr-name">{name}</div>'
        f'<div class="expr-desc">{desc}</div></div>'
        for eid, name, desc in expressions
    )
    
    detail_html = "".join(f'<span class="detail-item">{d}</span>' for d in details)

    html = f'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>AI 五官美学升级报告 - {user_name}</title>
<style>
* {{ margin:0; padding:0; box-sizing:border-box; }}
body {{ font-family:"PingFang SC","Hiragino Sans GB","Microsoft YaHei",sans-serif;
       background:#F8F9FA; color:#2C3E50; max-width:900px; margin:0 auto;
       padding:20px; line-height:1.6; }}
.header {{ background:#FFF; border-radius:16px 16px 0 0; padding:24px; display:flex; justify-content:space-between; align-items:center; }}
.header-left h1 {{ font-size:26px; color:#1B3A5C; font-weight:600; }}
.header-left .sub {{ font-size:12px; color:#7F8C8D; }}
.header-left .tagline {{ font-size:10px; color:#95A5A6; letter-spacing:2px; }}
.header-right {{ text-align:right; }}
.header-right .tag {{ font-size:10px; color:#95A5A6; letter-spacing:1px; }}
.header-right .tag2 {{ font-size:10px; color:#3498DB; font-weight:500; }}
.section {{ background:#FFF; border-radius:16px; padding:24px; margin:0 0 16px 0;
           box-shadow:0 2px 12px rgba(0,0,0,0.04); }}

/* Before/After comparison */
.ba-section {{ display:grid; grid-template-columns:1fr auto 1fr; gap:16px; align-items:start; }}
.ba-photo {{ border-radius:12px; overflow:hidden; background:#F0F0F0; aspect-ratio:3/4;
              display:flex; align-items:center; justify-content:center; position:relative;
              border:2px solid #E0E0E0; }}
.ba-photo img {{ width:100%; height:100%; object-fit:cover; }}
.ba-label {{ position:absolute; bottom:12px; left:12px; padding:4px 12px; border-radius:6px; font-size:12px; font-weight:600; color:#FFF; }}
.ba-label.before {{ background:#7F8C8D; }}
.ba-label.after {{ background:#27AE60; }}
.ba-arrow {{ display:flex; flex-direction:column; align-items:center; justify-content:center; padding:20px 8px; }}
.ba-arrow .arrow {{ font-size:32px; color:#3498DB; }}
.ba-arrow .text {{ font-size:10px; color:#95A5A6; letter-spacing:1px; }}

/* Annotations */
.ann-list {{ margin-top:12px; }}
.ann-item {{ display:flex; align-items:center; gap:8px; margin:6px 0; }}
.ann-num {{ width:24px; height:24px; border-radius:50%; background:#1B3A5C; color:#FFF; display:flex; align-items:center; justify-content:center; font-size:11px; font-weight:600; flex-shrink:0; }}
.ann-label {{ font-size:12px; color:#1B3A5C; font-weight:500; min-width:60px; }}
.ann-desc {{ font-size:11px; color:#666; }}

/* Side panels */
.side-panels {{ display:grid; grid-template-columns:1fr 1fr; gap:20px; }}
.side-panel {{ background:#F8F9FA; border-radius:10px; padding:16px; }}
.side-panel h3 {{ font-size:14px; color:#1B3A5C; margin-bottom:10px; padding-bottom:6px; border-bottom:2px solid #EBF0F4; }}

/* Upgrades */
.upgrade-list {{ list-style:none; padding:0; }}

/* Actions */
.action-item {{ display:flex; gap:8px; margin:6px 0; }}
.action-num {{ width:24px; height:24px; border-radius:50%; background:#27AE60; color:#FFF; display:flex; align-items:center; justify-content:center; font-size:11px; font-weight:600; flex-shrink:0; }}

/* Priority matrix */
.prio-matrix {{ display:grid; grid-template-columns:repeat(4,1fr); gap:12px; margin:12px 0; }}
.prio-col {{ background:#F8F9FA; border-radius:10px; padding:12px; }}

/* Proportions */
.prop-section {{ margin:12px 0; }}
.prop-section h4 {{ font-size:13px; color:#1B3A5C; margin-bottom:8px; }}

/* Expressions */
.expr-row {{ display:flex; gap:12px; margin:12px 0; }}
.expr-card {{ flex:1; text-align:center; background:#F8F9FA; border-radius:10px; padding:12px; }}
.expr-photo {{ height:80px; background:#E0E0E0; border-radius:8px; display:flex; align-items:center; justify-content:center; font-size:28px; margin-bottom:6px; }}
.expr-id {{ font-size:10px; color:#95A5A6; }}
.expr-name {{ font-size:12px; color:#1B3A5C; font-weight:500; }}
.expr-desc {{ font-size:10px; color:#666; }}

/* Details */
.detail-row {{ display:flex; gap:8px; flex-wrap:wrap; margin:12px 0; }}
.detail-item {{ background:#EBF0F4; padding:4px 12px; border-radius:16px; font-size:11px; color:#1B3A5C; }}

.summary-box {{ background:#F8F9FA; border-radius:10px; padding:16px; margin:12px 0; border-left:3px solid #27AE60; }}
.summary-box p {{ font-size:13px; color:#555; }}
.safety {{ font-size:10px; color:#95A5A6; margin-top:12px; padding-top:8px; border-top:1px solid #E0E0E0; }}
.footer {{ text-align:center; padding:20px; color:#95A5A6; font-size:11px; background:#FFF; border-radius:0 0 16px 16px; }}
</style>
</head>
<body>
<div class="header">
    <div class="header-left">
        <h1>AI 五官美学升级报告</h1>
        <div class="sub">Before & After Facial Aesthetic Upgrade Report</div>
        <div class="tagline">FACIAL RESET • NATURAL ENHANCEMENT</div>
    </div>
    <div class="header-right">
        <div class="tag">AESTHETIC PROPOSAL</div>
        <div class="tag2">PERSONAL FACE UPGRADE</div>
    </div>
</div>

<div class="section">
    <div class="ba-section">
        <div>
            <div class="ba-photo">
                <img src="data:image/jpeg;base64,{photo_base64}" alt="Before" onerror="this.style.display='none';this.parentElement.innerHTML='👤'">
                <div class="ba-label before">BEFORE 原始状态</div>
            </div>
            <div style="margin-top:12px">
                <div style="font-size:13px;color:#1B3A5C;font-weight:600;margin-bottom:8px">原始五官观察</div>
                <ul style="list-style:none;padding:0">{obs_html}</ul>
                <div style="font-size:13px;color:#1B3A5C;font-weight:600;margin:12px 0 8px">优势</div>
                {"".join(f'<div style="font-size:12px;color:#555;margin:3px 0;padding-left:16px;position:relative"><span style="position:absolute;left:0;color:#27AE60">✓</span>{a}</div>' for a in advantages)}
            </div>
        </div>
        <div class="ba-arrow"><div class="arrow">▶▶▶</div><div class="text">FACIAL RESET</div></div>
        <div>
            <div class="ba-photo">
                <img src="data:image/jpeg;base64,{photo_base64}" alt="After" onerror="this.style.display='none';this.parentElement.innerHTML='✨'">
                <div class="ba-label after">AFTER 升级模拟后</div>
            </div>
            <div class="ann-list">{ann_html}</div>
        </div>
    </div>
</div>

<div class="section">
    <div class="side-panels">
        <div class="side-panel">
            <h3>核心变化点</h3>
            <ul class="upgrade-list">{upgrades_html}</ul>
            <div style="margin-top:12px;font-size:13px;color:#1B3A5C;font-weight:600">主要优化机会</div>
            {"".join(f'<div style="font-size:12px;color:#555;margin:3px 0;padding-left:16px;position:relative"><span style="position:absolute;left:0;color:#3498DB">●</span>{o}</div>' for o in opps)}
        </div>
        <div class="side-panel">
            <h3>建议动作与具体方式</h3>
            {actions_html}
        </div>
    </div>
</div>

<div class="section">
    <div class="section-title" style="font-size:14px">优先级矩阵</div>
    <div class="prio-matrix">{prio_html}</div>
</div>

<div class="section">
    <div style="display:grid;grid-template-columns:1fr 1fr;gap:20px">
        <div>
            <h4 style="font-size:13px;color:#1B3A5C;margin-bottom:8px">五官比例策略</h4>
            {"".join(f'<div style="font-size:12px;color:#555;margin:4px 0;padding-left:16px;position:relative"><span style="position:absolute;left:0;color:#3498DB;font-weight:bold">{i+1}.</span>{s}</div>' for i, s in enumerate(proportion_strategies))}
        </div>
        <div>
            <h4 style="font-size:13px;color:#1B3A5C;margin-bottom:8px">推荐表情</h4>
            <div class="expr-row">{expr_html}</div>
        </div>
    </div>
</div>

<div class="section">
    <div class="section-title" style="font-size:14px">细节说明</div>
    <div class="detail-row">{detail_html}</div>
    <div class="summary-box"><p>{summary}</p></div>
    <div class="safety">⚠️ 本报告为美学方向评估与视觉提案，不替代医疗诊断。涉及纹绣、轻医美、注射、整形等操作请务必咨询正规机构。</div>
</div>

<div class="footer">
    <p>文府 AI 形象诊断系统 · {datetime.datetime.now().strftime("%Y-%m-%d %H:%M")}</p>
</div>
</body>
</html>'''
    return html




def generate_hairstyle_report(user_name, photo_base64, analysis, gender="female"):
    """生成发型美学升级报告 HTML（严格参照参考图模板）"""
    season = analysis.get("season", "秋柔")
    face_shape = analysis.get("face_shape", "oval")
    
    gender_data = HAIRSTYLE_DATA.get(gender, HAIRSTYLE_DATA["female"])
    face_data = gender_data.get(face_shape, gender_data["oval"])
    
    # 关键特征分析
    features = analysis.get("hair_features", {
        "face_shape": face_data.get("face_name", "椭圆偏长"),
        "hair_density": "中等偏多",
        "hair_texture": face_data.get("texture", "直发偏硬"),
        "natural_wave": "轻微自然弯",
        "forehead_ratio": "偏高（适合露额）",
        "current_length": "中短",
        "styling_difficulty": "中等"
    })
    
    # 6个标注点
    annotations = analysis.get("hair_annotations", [
        ("01", "刘海/前额", "自然上扬，露出额头"),
        ("02", "头顶蓬松度", "提升蓬松度，增加高度"),
        ("03", "两侧收整", "自然收束，干净利落"),
        ("04", "层次感", "轻盈层次，增强动感"),
        ("05", "发尾处理", "修剪整齐，清爽干净"),
        ("06", "发色建议", "自然深棕，低调显质感")
    ])
    
    # 推荐发型
    best_options = analysis.get("best_hairstyles", [
        ("轻盈层次剪", "轻盈自然，修饰脸型", "日常百搭"),
        ("韩式清爽风", "清爽精神，日常高级", "通勤约会"),
        ("偏分自然风", "增加轮廓感，更显利落", "商务社交"),
        ("空气感纹理", "更有空气感，减少沉闷", "休闲度假")
    ])
    
    # 不推荐
    avoid_styles = analysis.get("avoid_hairstyles", [
        ("过度贴头皮", "显疲惫，显脸大"),
        ("过厚齐刘海", "压住五官，显沉闷"),
        ("过度油头", "显老气，过于刻意")
    ])
    
    # 实用指南
    guide = analysis.get("hair_guide", {
        "best_length": f"约 {face_data.get('length_range', '4-7')} cm，保持层次与灵活度",
        "trim_focus": f"头顶层次 + 侧区收束，发尾轻薄处理",
        "styling": "吹干头顶蓬松，少量发泥/发蜡定型",
        "maintenance": f"{face_data.get('trim_cycle', '4-5')} 周修剪一次",
        "colors": [("自然黑", "#1C1C1C"), ("深棕色", "#5C3D28"), ("亚麻棕", "#8B6745"), ("冷棕色", "#6B4E34")]
    })
    
    # 特征HTML
    feat_icons = ["📐", "💇", "✨", "🌀", "📏", "✂️", "⚡"]
    feat_html = "".join(
        f'<div class="feat-item"><span class="feat-icon">{icon}</span>'
        f'<span class="feat-label">{label}</span>'
        f'<span class="feat-value">{value}</span></div>'
        for icon, (label, value) in zip(feat_icons, [
            ("脸型", features.get("face_shape", "")),
            ("发量", features.get("hair_density", "")),
            ("发质", features.get("hair_texture", "")),
            ("弯曲度", features.get("natural_wave", "")),
            ("额头比", features.get("forehead_ratio", "")),
            ("当前长度", features.get("current_length", "")),
            ("打理难度", features.get("styling_difficulty", ""))
        ])
    )
    
    # 标注HTML
    ann_html = "".join(
        f'<div class="ann-item"><span class="ann-num">{num}</span>'
        f'<span class="ann-label">{label}</span>'
        f'<span class="ann-desc">{desc}</span></div>'
        for num, label, desc in annotations
    )
    
    # 推荐HTML
    best_html = "".join(
        f'<div class="best-card"><div class="best-photo">💇</div>'
        f'<div class="best-name">✓ {name}</div>'
        f'<div class="best-desc">{desc}</div>'
        f'<div class="best-scene">{scene}</div></div>'
        for name, desc, scene in best_options
    )
    
    # 不推荐HTML
    avoid_html = "".join(
        f'<div class="avoid-card"><div class="avoid-photo">💇</div>'
        f'<div class="avoid-name">✕ {name}</div>'
        f'<div class="avoid-reason">{reason}</div></div>'
        for name, reason in avoid_styles
    )
    
    # 指南HTML
    colors_html = "".join(
        f'<div class="guide-color"><div class="color-circle" style="background:{hex}"></div>{name}</div>'
        for name, hex in guide.get("colors", [])
    )

    html = f'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>AI 发型美学升级报告 - {user_name}</title>
<style>
* {{ margin:0; padding:0; box-sizing:border-box; }}
body {{ font-family:"PingFang SC","Hiragino Sans GB","Microsoft YaHei",sans-serif;
       background:#F8F9FA; color:#2C3E50; max-width:900px; margin:0 auto;
       padding:20px; line-height:1.6; }}
.header {{ background:#FFF; border-radius:16px 16px 0 0; padding:24px; display:flex; justify-content:space-between; align-items:center; }}
.header h1 {{ font-size:26px; color:#1B3A5C; font-weight:600; }}
.header .sub {{ font-size:12px; color:#7F8C8D; }}
.header .tag {{ font-size:10px; color:#95A5A6; letter-spacing:1px; }}
.tabs {{ display:flex; gap:8px; margin-top:8px; }}
.tab {{ padding:4px 14px; border-radius:20px; font-size:11px; border:1px solid #E0E0E0; color:#666; }}
.tab.active {{ border-color:#3498DB; color:#3498DB; background:#EBF5FB; }}
.section {{ background:#FFF; border-radius:16px; padding:24px; margin:0 0 16px 0;
           box-shadow:0 2px 12px rgba(0,0,0,0.04); }}

/* Key features + B/A */
.ba-with-features {{ display:grid; grid-template-columns:200px 1fr; gap:20px; }}
.features-panel {{ background:#F8F9FA; border-radius:10px; padding:16px; }}
.features-panel h3 {{ font-size:13px; color:#1B3A5C; margin-bottom:12px; }}
.feat-item {{ display:flex; align-items:center; gap:8px; margin:8px 0; }}
.feat-icon {{ font-size:14px; width:24px; text-align:center; }}
.feat-label {{ font-size:11px; color:#8B7355; min-width:60px; }}
.feat-value {{ font-size:12px; color:#333; font-weight:500; }}

/* Before/After */
.ba-section {{ display:grid; grid-template-columns:1fr auto 1fr; gap:12px; align-items:start; }}
.ba-photo {{ border-radius:12px; overflow:hidden; background:#F0F0F0; aspect-ratio:3/4;
              display:flex; align-items:center; justify-content:center; position:relative;
              border:2px solid #E0E0E0; }}
.ba-photo img {{ width:100%; height:100%; object-fit:cover; }}
.ba-label {{ position:absolute; bottom:12px; left:12px; padding:4px 12px; border-radius:6px; font-size:12px; font-weight:600; color:#FFF; }}
.ba-label.before {{ background:#7F8C8D; }}
.ba-label.after {{ background:#27AE60; }}
.ba-arrow {{ display:flex; flex-direction:column; align-items:center; padding:20px 8px; }}
.ba-arrow .arrow {{ font-size:28px; color:#27AE60; }}
.ba-arrow .text {{ font-size:10px; color:#27AE60; letter-spacing:1px; }}

/* Annotations */
.ann-list {{ margin-top:12px; }}
.ann-item {{ display:flex; align-items:center; gap:8px; margin:6px 0; }}
.ann-num {{ width:24px; height:24px; border-radius:50%; background:#27AE60; color:#FFF; display:flex; align-items:center; justify-content:center; font-size:11px; font-weight:600; flex-shrink:0; }}
.ann-label {{ font-size:12px; color:#1B3A5C; font-weight:500; min-width:70px; }}
.ann-desc {{ font-size:11px; color:#666; }}

/* Best/Avoid */
.options-grid {{ display:grid; grid-template-columns:1fr 1fr; gap:20px; }}
.options-col h3 {{ font-size:14px; margin-bottom:12px; padding-bottom:6px; border-bottom:2px solid; }}
.options-col.best h3 {{ color:#27AE60; border-color:#E0F0E0; }}
.options-col.avoid h3 {{ color:#C0392B; border-color:#F0E0E0; }}
.best-card {{ background:#F8FFF8; border-radius:10px; padding:12px; margin:8px 0; border:1px solid #E0F0E0; display:flex; gap:12px; align-items:center; }}
.best-photo {{ width:60px; height:70px; background:#E0F0E0; border-radius:8px; display:flex; align-items:center; justify-content:center; font-size:20px; flex-shrink:0; }}
.best-name {{ font-size:12px; color:#27AE60; font-weight:600; }}
.best-desc {{ font-size:11px; color:#555; }}
.best-scene {{ font-size:10px; color:#999; }}
.avoid-card {{ background:#FFF5F5; border-radius:10px; padding:12px; margin:8px 0; border:1px solid #F0E0E0; display:flex; gap:12px; align-items:center; }}
.avoid-photo {{ width:60px; height:70px; background:#F0E0E0; border-radius:8px; display:flex; align-items:center; justify-content:center; font-size:20px; flex-shrink:0; }}
.avoid-name {{ font-size:12px; color:#C0392B; font-weight:600; }}
.avoid-reason {{ font-size:11px; color:#666; }}

/* Guide */
.guide-row {{ display:grid; grid-template-columns:repeat(5,1fr); gap:12px; }}
.guide-item {{ background:#F8F9FA; border-radius:10px; padding:14px; text-align:center; }}
.guide-item .g-icon {{ font-size:20px; margin-bottom:6px; }}
.guide-item h4 {{ font-size:12px; color:#1B3A5C; margin-bottom:6px; }}
.guide-item p {{ font-size:11px; color:#666; }}
.guide-colors {{ display:flex; gap:8px; justify-content:center; margin-top:6px; }}
.guide-color {{ text-align:center; }}
.color-circle {{ width:28px; height:28px; border-radius:50%; margin:0 auto 2px; border:1px solid #E0E0E0; }}
.color-circle + div {{ font-size:9px; color:#666; }}
.footer {{ text-align:center; padding:20px; color:#95A5A6; font-size:11px; background:#FFF; border-radius:0 0 16px 16px; }}
.warning {{ font-size:10px; color:#E67E22; margin-top:8px; }}
</style>
</head>
<body>
<div class="header">
    <div>
        <h1>AI 发型美学升级报告</h1>
        <div class="sub">Before & After Hairstyle Upgrade Report</div>
        <div class="tabs"><span class="tab">HAIR RESET</span><span class="tab">STYLE PROPOSAL</span><span class="tab active">BEST CUT FOR YOU</span></div>
    </div>
    <div class="tag">Personal Hairstyle Upgrade</div>
</div>

<div class="section">
    <div class="ba-with-features">
        <div class="features-panel">
            <h3>KEY FEATURES 关键特征分析</h3>
            {feat_html}
        </div>
        <div>
            <div class="ba-section">
                <div>
                    <div class="ba-photo">
                        <img src="data:image/jpeg;base64,{photo_base64}" alt="Before" onerror="this.style.display='none';this.parentElement.innerHTML='👤'">
                        <div class="ba-label before">BEFORE 当前发型</div>
                    </div>
                </div>
                <div class="ba-arrow"><div class="arrow">➤</div><div class="text">UPGRADE</div></div>
                <div>
                    <div class="ba-photo">
                        <img src="data:image/jpeg;base64,{photo_base64}" alt="After" onerror="this.style.display='none';this.parentElement.innerHTML='✨'">
                        <div class="ba-label after">AFTER 升级后效果</div>
                    </div>
                    <div class="ann-list">{ann_html}</div>
                </div>
            </div>
        </div>
    </div>
</div>

<div class="section">
    <div class="options-grid">
        <div class="options-col best">
            <h3>✓ BEST OPTIONS 推荐发型方案</h3>
            {best_html}
        </div>
        <div class="options-col avoid">
            <h3>✕ LESS FLATTERING 不推荐风格</h3>
            {avoid_html}
        </div>
    </div>
</div>

<div class="section">
    <div class="section-title" style="font-size:14px">HAIR STYLE GUIDE 实用指南</div>
    <div class="guide-row">
        <div class="guide-item"><div class="g-icon">✂️</div><h4>最佳发长建议</h4><p>{guide.get('best_length', '')}</p></div>
        <div class="guide-item"><div class="g-icon">💇</div><h4>修剪重点</h4><p>{guide.get('trim_focus', '')}</p></div>
        <div class="guide-item"><div class="g-icon">💨</div><h4>日常打理方式</h4><p>{guide.get('styling', '')}</p></div>
        <div class="guide-item"><div class="g-icon">📅</div><h4>建议维护周期</h4><p>{guide.get('maintenance', '')}</p></div>
        <div class="guide-item"><div class="g-icon">🎨</div><h4>推荐发色</h4><div class="guide-colors">{colors_html}</div></div>
    </div>
</div>

<div class="footer">
    <p>本报告为 AI 发型美学视觉提案，仅供参考。实际发型建议请以专业发型师面诊为准。</p>
    <p>文府 AI 形象诊断系统 · {datetime.datetime.now().strftime("%Y-%m-%d %H:%M")}</p>
</div>
</body>
</html>'''
    return html




def generate_style_report(user_name, photo_base64, analysis):
    """生成衣品升级改造报告 HTML（严格参照参考图模板 - 9区块布局）"""
    season = analysis.get("season", "秋柔")
    season_data = COLOR_SEASONS.get(season, COLOR_SEASONS["秋柔"])
    
    style_map = {
        "春暖": "韩系轻潮", "春浅": "温柔知性", "春亮": "韩系轻潮",
        "夏浅": "日系极简", "夏柔": "温柔知性", "夏冷": "通勤高级感",
        "秋柔": "韩系轻潮", "秋深": "美式复古", "秋暖": "美式复古",
        "冬冷": "通勤高级感", "冬深": "通勤高级感", "冬亮": "韩系轻潮",
    }
    theme_name = style_map.get(season, "韩系轻潮")
    theme = STYLE_THEMES.get(theme_name, STYLE_THEMES["韩系轻潮"])
    
    # 01 风格主题
    theme_title = theme.get("name", "韩系轻潮")
    theme_title_en = theme.get("name_en", "Korean Clean Street")
    theme_desc = theme.get("desc", "以干净廓形为基础，融合韩系简约与日系街头感")
    
    # 02 核心变化点 (6项)
    key_upgrades = ["轮廓更利落", "比例更优化", "层次更完整", "配饰更精致", "整体更上镜", "风格更明确"]
    
    # 03 色系选择 (60/30/10)
    color_main = theme.get("color_palette", {}).get("main_60", [("炭灰", "#3D3D3D"), ("米白", "#F5F0E8"), ("军绿", "#4B5320")])
    color_support = theme.get("color_palette", {}).get("support_30", [("牛仔蓝", "#4A6B8A"), ("卡其灰", "#C4A882")])
    color_accent = theme.get("color_palette", {}).get("accent_10", [("金属银", "#C0C0C0")])
    
    # 04 材质构成
    materials = theme.get("materials", [
        ("纯棉", "透气舒适", "#F5F0E8"), ("尼龙", "顺滑耐磨", "#4A4A4A"),
        ("牛仔", "经典耐穿", "#4A6B8A"), ("针织", "柔软亲肤", "#D4BFA4"), ("皮革", "质感高级", "#5C4033")
    ])
    
    # 05 廓形策略
    silhouette = theme.get("silhouette_rules", [
        "上短下长（优化身材比例）", "外松内紧（松弛有度）",
        "肩部合身（挺括不垮）", "裤装垂坠（拉长腿部线条）", "整体干净利落（松弛但不邋遢）"
    ])
    
    # 06 推荐Look (3套)
    looks = theme.get("looks", [
        ("LOOK 01", "日常通勤", "深色夹克+深色长裤", "简约干净舒适利落"),
        ("LOOK 02", "周末出街", "牛仔外套+白色休闲裤", "松弛有度层次丰富"),
        ("LOOK 03", "约会漫步", "米色针织外套+深色长裤", "温柔质感干净高级"),
    ])
    
    # 07 关键单品
    pieces = theme.get("key_pieces", [
        ("短款夹克", "挺括有型"), ("质感T恤", "干净百搭"), ("直筒西裤", "垂坠显腿长"),
        ("斜挎包", "实用有型"), ("复古运动鞋", "质感加分"), ("银色项链", "精致点缀")
    ])
    
    # 08 细节说明
    details = theme.get("detail_notes", [
        "领口干净不拖沓", "层次丰富内+外", "裤长盖鞋面自然垂坠",
        "配饰项链+包提升精致感", "外套长度及腰优化比例", "鞋子复古款提升整体质感"
    ])
    
    # 09 总结
    summary = theme.get("summary", "通过廓形优化、色彩升级和细节搭配，在保留个人气质的同时，让整体造型更有层次感和质感。")
    
    # Before问题
    issues = theme.get("issues_before", ["版型宽松没型", "颜色单调", "缺乏层次感", "缺少配饰", "整体不够精致"])
    
    # After升级点
    after_upgrades = ["轮廓更利落", "比例更优化", "层次更完整", "配饰更精致", "整体更上镜", "风格更明确"]

    # Build HTML components
    issues_html = "".join(
        f'<li style="font-size:12px;color:#8B7355;margin:4px 0;padding-left:16px;position:relative">'
        f'<span style="position:absolute;left:0;color:#C0392B;font-weight:bold">✕</span>{issue}</li>'
        for issue in issues
    )
    
    upgrades_html = "".join(
        f'<li style="font-size:12px;color:#555;margin:4px 0;padding-left:16px;position:relative">'
        f'<span style="position:absolute;left:0;color:#27AE60;font-weight:bold">✓</span>{up}</li>'
        for up in after_upgrades
    )
    
    color_main_html = "".join(
        f'<div class="color-circle" style="background:{hex}"><span class="cc-label">{name}</span></div>'
        for name, hex in color_main
    )
    color_support_html = "".join(
        f'<div class="color-circle sm" style="background:{hex}"><span class="cc-label">{name}</span></div>'
        for name, hex in color_support
    )
    color_accent_html = "".join(
        f'<div class="color-circle xs" style="background:{hex}"><span class="cc-label">{name}</span></div>'
        for name, hex in color_accent
    )
    
    materials_html = "".join(
        f'<div class="mat-item"><div class="mat-swatch" style="background:{hex}"></div>'
        f'<div class="mat-name">{name}</div><div class="mat-desc">{desc}</div></div>'
        for name, desc, hex in materials
    )
    
    silhouette_html = "".join(
        f'<li style="font-size:12px;color:#555;margin:4px 0;padding-left:16px;position:relative">'
        f'<span style="position:absolute;left:0;color:#3498DB">✓</span>{rule}</li>'
        for rule in silhouette
    )
    
    looks_html = "".join(
        f'<div class="look-card"><div class="look-photo">👤</div>'
        f'<div class="look-id">{lid}</div><div class="look-scene">{scene}</div>'
        f'<div class="look-desc">{desc}</div></div>'
        for lid, scene, desc, _ in looks
    )
    
    pieces_html = "".join(
        f'<div class="piece-item"><div class="piece-icon">👔</div>'
        f'<div class="piece-name">{name}</div><div class="piece-desc">{desc}</div></div>'
        for name, desc in pieces
    )
    
    details_html = "".join(f'<div class="detail-item">{i+1}. {note}</div>' for i, note in enumerate(details))

    html = f'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>AI 衣品升级改造报告 - {user_name}</title>
<style>
* {{ margin:0; padding:0; box-sizing:border-box; }}
body {{ font-family:"PingFang SC","Hiragino Sans GB","Microsoft YaHei",sans-serif;
       background:#F8F9FA; color:#2C3E50; max-width:900px; margin:0 auto;
       padding:20px; line-height:1.6; }}
.header {{ background:#FFF; border-radius:16px 16px 0 0; padding:24px; }}
.header h1 {{ font-size:26px; color:#1B3A5C; font-weight:600; }}
.header .sub {{ font-size:12px; color:#7F8C8D; }}
.header .slogan {{ font-size:20px; color:#3498DB; font-style:italic; margin-top:8px; }}
.section {{ background:#FFF; border-radius:16px; padding:24px; margin:0 0 16px 0;
           box-shadow:0 2px 12px rgba(0,0,0,0.04); }}

/* B/A comparison */
.ba-section {{ display:grid; grid-template-columns:1fr auto 1fr; gap:20px; align-items:start; }}
.ba-photo {{ border-radius:12px; overflow:hidden; background:#F0F0F0; aspect-ratio:3/4;
              display:flex; align-items:center; justify-content:center; position:relative;
              border:2px solid #E0E0E0; }}
.ba-photo img {{ width:100%; height:100%; object-fit:cover; }}
.ba-label {{ position:absolute; bottom:12px; left:12px; padding:4px 12px; border-radius:6px; font-size:12px; font-weight:600; color:#FFF; }}
.ba-label.before {{ background:#7F8C8D; }}
.ba-label.after {{ background:#27AE60; }}
.ba-arrow {{ display:flex; flex-direction:column; align-items:center; padding:30px 8px; }}
.ba-arrow .arrow {{ font-size:32px; color:#3498DB; }}

/* Theme box */
.theme-box {{ background:#EBF5FB; border-radius:10px; padding:16px; border-left:3px solid #3498DB; }}
.theme-box h3 {{ font-size:15px; color:#1B3A5C; }}
.theme-box p {{ font-size:12px; color:#5D6D7E; }}

/* Upgrade grid */
.upgrade-grid {{ display:grid; grid-template-columns:repeat(3,1fr); gap:10px; }}
.upgrade-item {{ background:#F8F9FA; border-radius:8px; padding:10px; text-align:center; }}
.upgrade-item .u-icon {{ font-size:16px; }}
.upgrade-item .u-text {{ font-size:11px; color:#333; margin-top:4px; }}

/* Colors */
.color-section {{ margin:12px 0; }}
.color-section h4 {{ font-size:12px; color:#555; margin-bottom:6px; }}
.color-row {{ display:flex; gap:10px; flex-wrap:wrap; }}
.color-circle {{ width:48px; height:48px; border-radius:50%; border:2px solid #E0E0E0; display:flex; align-items:flex-end; justify-content:center; position:relative; }}
.color-circle.sm {{ width:40px; height:40px; }}
.color-circle.xs {{ width:32px; height:32px; }}
.cc-label {{ font-size:8px; color:#666; position:absolute; bottom:-16px; white-space:nowrap; }}

/* Materials */
.mat-row {{ display:flex; gap:10px; flex-wrap:wrap; }}
.mat-item {{ text-align:center; }}
.mat-swatch {{ width:56px; height:40px; border-radius:6px; border:1px solid #E0E0E0; margin:0 auto 4px; }}
.mat-name {{ font-size:11px; color:#333; font-weight:500; }}
.mat-desc {{ font-size:9px; color:#999; }}

/* Looks */
.looks-row {{ display:flex; gap:12px; flex-wrap:wrap; }}
.look-card {{ flex:1; min-width:120px; text-align:center; background:#F8F9FA; border-radius:10px; padding:12px; }}
.look-photo {{ height:80px; background:#E0E0E0; border-radius:8px; display:flex; align-items:center; justify-content:center; font-size:28px; margin-bottom:6px; }}
.look-id {{ font-size:10px; color:#95A5A6; }}
.look-scene {{ font-size:12px; color:#1B3A5C; font-weight:500; }}
.look-desc {{ font-size:10px; color:#666; }}

/* Pieces */
.pieces-row {{ display:flex; gap:10px; flex-wrap:wrap; }}
.piece-item {{ text-align:center; flex:1; min-width:80px; }}
.piece-icon {{ font-size:24px; margin-bottom:4px; }}
.piece-name {{ font-size:11px; color:#333; font-weight:500; }}
.piece-desc {{ font-size:9px; color:#999; }}

/* Details */
.detail-row {{ display:grid; grid-template-columns:repeat(3,1fr); gap:6px; }}
.detail-item {{ font-size:11px; color:#666; padding:4px 8px; background:#F8F9FA; border-radius:6px; }}

/* Summary */
.summary-box {{ background:#F8F9FA; border-radius:10px; padding:16px; border-left:3px solid #27AE60; margin:12px 0; }}
.summary-box p {{ font-size:13px; color:#555; }}
.summary-icons {{ display:flex; gap:16px; justify-content:center; margin-top:12px; }}
.summary-icon {{ text-align:center; font-size:20px; }}
.summary-icon span {{ font-size:10px; color:#666; display:block; margin-top:2px; }}
.footer {{ text-align:center; padding:20px; color:#95A5A6; font-size:11px; background:#FFF; border-radius:0 0 16px 16px; }}
</style>
</head>
<body>
<div class="header">
    <h1>AI 衣品升级改造报告</h1>
    <div class="sub">Before & After Style Upgrade Report</div>
    <div class="slogan">更有型 · 更时髦 · 更上镜</div>
</div>

<div class="section">
    <div class="theme-box">
        <h3>01 风格主题 / STYLE THEME</h3>
        <h3>{theme_title} / {theme_title_en}</h3>
        <p>{theme_desc}</p>
    </div>
</div>

<div class="section">
    <div class="section-title">02 核心变化点 / KEY UPGRADES</div>
    <div class="upgrade-grid">
        {"".join(f'<div class="upgrade-item"><div class="u-icon">✓</div><div class="u-text">{up}</div></div>' for up in key_upgrades)}
    </div>
</div>

<div class="section">
    <div class="ba-section">
        <div>
            <div class="ba-photo">
                <img src="data:image/jpeg;base64,{photo_base64}" alt="Before" onerror="this.style.display='none';this.parentElement.innerHTML='👤'">
                <div class="ba-label before">BEFORE 改造前</div>
            </div>
            <div style="margin-top:12px">
                <div style="font-size:13px;color:#C0392B;font-weight:500;margin-bottom:8px">基础问题 / Issues</div>
                <ul style="list-style:none;padding:0">{issues_html}</ul>
            </div>
        </div>
        <div class="ba-arrow"><div class="arrow">➤➤</div></div>
        <div>
            <div class="ba-photo">
                <img src="data:image/jpeg;base64,{photo_base64}" alt="After" onerror="this.style.display='none';this.parentElement.innerHTML='✨'">
                <div class="ba-label after">AFTER 改造后</div>
            </div>
            <div style="margin-top:12px">
                <div style="font-size:13px;color:#27AE60;font-weight:500;margin-bottom:8px">STYLE UPGRADE</div>
                <ul style="list-style:none;padding:0">{upgrades_html}</ul>
            </div>
        </div>
    </div>
</div>

<div class="section">
    <div class="section-title">03 色系选择 / COLOR PALETTE</div>
    <div class="color-section"><h4>主色 (60%)</h4><div class="color-row">{color_main_html}</div></div>
    <div class="color-section"><h4>辅色 (30%)</h4><div class="color-row">{color_support_html}</div></div>
    <div class="color-section"><h4>点缀色 (10%)</h4><div class="color-row">{color_accent_html}</div></div>
</div>

<div class="section">
    <div class="section-title">04 材质构成 / MATERIALS</div>
    <div class="mat-row">{materials_html}</div>
</div>

<div class="section">
    <div class="section-title">05 廓形 / 比例策略 / SILHOUETTE STRATEGY</div>
    <ul style="list-style:none;padding:0">{silhouette_html}</ul>
</div>

<div class="section">
    <div class="section-title">06 推荐 Look / OUTFIT IDEAS</div>
    <div class="looks-row">{looks_html}</div>
</div>

<div class="section">
    <div class="section-title">07 关键单品升级 / KEY PIECES</div>
    <div class="pieces-row">{pieces_html}</div>
</div>

<div class="section">
    <div class="section-title">08 细节说明 / DETAIL NOTES</div>
    <div class="detail-row">{details_html}</div>
</div>

<div class="section">
    <div class="section-title">09 总结 / SUMMARY</div>
    <div class="summary-box"><p>{summary}</p></div>
    <div class="summary-icons">
        {"".join(f'<div class="summary-icon"><span>{{"👔💃👠👜✨"[i%5]}}</span><span>{{kw}}</span></div>' for i, kw in enumerate(["更有型", "更时髦", "更上镜", "更质感", "更自信"]))}
    </div>
</div>

<div class="footer">
    <p>文府 AI 形象诊断系统 · {datetime.datetime.now().strftime("%Y-%m-%d %H:%M")}</p>
    <p>本报告为风格建议，实际穿搭请结合个人喜好和场合需求</p>
</div>
</body>
</html>'''
    return html



def run_diagnosis(user_name="用户", photo_path=None, mode="full", ai_analysis=None,
                  undertone=None, value=None, saturation=None, contrast=None,
                  gender="female", face_shape=None):
    """
    运行形象诊断
    
    Args:
        user_name: 用户名称
        photo_path: 照片路径（可选）
        mode: "color" / "image" / "facial" / "style" / "hairstyle" / "master" / "full"
        undertone/value/saturation/contrast: 手动指定参数（可选）
    """
    photo_base64 = ""
    if photo_path and os.path.exists(photo_path):
        try:
            with open(photo_path, "rb") as f:
                photo_base64 = base64.b64encode(f.read()).decode()
        except Exception as e:
            print(f"[WARN] 照片读取失败: {e}")
    
    results = {}
    output_files = []
    
    # 自动判定季型（如果提供了参数或AI分析）
    if undertone and value and saturation and contrast:
        season = determine_season(undertone, value, saturation, contrast)
    else:
        season = "秋柔"  # 默认值，实际应用中由AI分析
    
    # 如果是AI模式，使用AI分析结果覆盖默认值
    if ai_analysis:
        season = ai_analysis.get("season", season)
    
    analysis = {
        "season": season,
        "user_name": user_name,
        "timestamp": datetime.datetime.now().isoformat(),
        "gender": gender,
        "face_shape": face_shape or "oval",
        "style_keywords": ai_analysis.get("style_keywords", []) if ai_analysis else [],
        "base_colors": {},
        "makeup": ai_analysis.get("makeup", {}) if ai_analysis else {},
        "outfit_styles": [(o.get("scene",""), o.get("outfit",""), o.get("note","")) for o in ai_analysis.get("outfit_styles", [])] if ai_analysis else [],
        "hairstyles": [(h.get("name",""), h.get("desc","")) for h in ai_analysis.get("hairstyles", [])] if ai_analysis else [],
        "hair_color_hex": [(h.get("name",""), h.get("hex","")) for h in ai_analysis.get("hair_colors", [])] if ai_analysis else [],
        "accessories": ai_analysis.get("accessories", {}) if ai_analysis else {},
        "key_recommendations": [(r.get("title",""), r.get("desc","")) for r in ai_analysis.get("key_recommendations", [])] if ai_analysis else [],
        "avoids": [(a.get("name",""), a.get("reason","")) for a in ai_analysis.get("avoid_colors", [])[:5]] if ai_analysis else [],
        "facial": {
            "observations": {
                "眉毛": FACIAL_ANALYSIS_TEMPLATES["眉毛"]["observations"][:2],
                "眼部": FACIAL_ANALYSIS_TEMPLATES["眼部"]["observations"][:2],
                "鼻部": FACIAL_ANALYSIS_TEMPLATES["鼻部"]["observations"][:2],
                "面部轮廓": FACIAL_ANALYSIS_TEMPLATES["面部轮廓"]["observations"][:2],
                "唇部": FACIAL_ANALYSIS_TEMPLATES["唇部"]["observations"][:2],
                "皮肤": FACIAL_ANALYSIS_TEMPLATES["皮肤"]["observations"][:2],
            },
            "suggestions": {
                "眉毛": FACIAL_ANALYSIS_TEMPLATES["眉毛"]["suggestions"][:2],
                "眼部": FACIAL_ANALYSIS_TEMPLATES["眼部"]["suggestions"][:2],
                "鼻部": FACIAL_ANALYSIS_TEMPLATES["鼻部"]["suggestions"][:2],
                "面部轮廓": FACIAL_ANALYSIS_TEMPLATES["面部轮廓"]["suggestions"][:2],
                "唇部": FACIAL_ANALYSIS_TEMPLATES["唇部"]["suggestions"][:2],
                "皮肤": FACIAL_ANALYSIS_TEMPLATES["皮肤"]["suggestions"][:2],
            },
            "priorities": {
                "priority": ["眼部", "皮肤管理", "轮廓线"],
                "can_try": ["鼻部修饰", "唇部优化", "眉毛优化"],
                "can_evaluate": ["口周改善", "肤色均匀"],
                "high_caution": ["骨相类项目", "明显侵入性手术"],
            }
        }
    }
    
    ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    
    # 生成报告
    if mode in ["color", "full"]:
        color_html = generate_color_report(user_name, photo_base64, analysis)
        color_path = OUTPUT_DIR / f"color_card_{user_name}_{ts}.html"
        with open(color_path, "w", encoding="utf-8") as f:
            f.write(color_html)
        output_files.append(str(color_path))
        results["color_card"] = str(color_path)
    
    if mode in ["image", "full"]:
        image_html = generate_image_report(user_name, photo_base64, analysis)
        image_path = OUTPUT_DIR / f"image_report_{user_name}_{ts}.html"
        with open(image_path, "w", encoding="utf-8") as f:
            f.write(image_html)
        output_files.append(str(image_path))
        results["image_report"] = str(image_path)
    
    if mode in ["facial", "full"]:
        facial_html = generate_facial_report(user_name, photo_base64, analysis)
        facial_path = OUTPUT_DIR / f"facial_report_{user_name}_{ts}.html"
        with open(facial_path, "w", encoding="utf-8") as f:
            f.write(facial_html)
        output_files.append(str(facial_path))
        results["facial_report"] = str(facial_path)
    
    if mode in ["style", "full"]:
        style_html = generate_style_report(user_name, photo_base64, analysis)
        style_path = OUTPUT_DIR / f"style_report_{user_name}_{ts}.html"
        with open(style_path, "w", encoding="utf-8") as f:
            f.write(style_html)
        output_files.append(str(style_path))
        results["style_report"] = str(style_path)
    
    if mode in ["hairstyle", "full"]:
        hair_html = generate_hairstyle_report(user_name, photo_base64, analysis, gender)
        hair_path = OUTPUT_DIR / f"hairstyle_report_{user_name}_{ts}.html"
        with open(hair_path, "w", encoding="utf-8") as f:
            f.write(hair_html)
        output_files.append(str(hair_path))
        results["hairstyle_report"] = str(hair_path)
    
    if mode in ["master", "full"]:
        master_html = generate_master_report(user_name, photo_base64, analysis)
        master_path = OUTPUT_DIR / f"master_report_{user_name}_{ts}.html"
        with open(master_path, "w", encoding="utf-8") as f:
            f.write(master_html)
        output_files.append(str(master_path))
        results["master_report"] = str(master_path)
    
    # 保存分析数据
    data_path = OUTPUT_DIR / f"analysis_data_{user_name}_{ts}.json"
    with open(data_path, "w", encoding="utf-8") as f:
        json.dump(analysis, f, ensure_ascii=False, indent=2)
    output_files.append(str(data_path))
    results["data"] = str(data_path)
    
    return results


def list_seasons():
    """列出所有12季型"""
    print("\n=== 四季色彩 12 季型 ===")
    for key, data in COLOR_SEASONS.items():
        print(f"  {key:4s} | {data['subtype']:16s} | {data['undertone']}调 {data['value']}明 {data['saturation']}彩 {data['contrast']}对比 | {data['keywords']}")
    print()


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="文府 AI 形象诊断系统 v5.0")
    parser.add_argument("--name", default="用户", help="用户名称")
    parser.add_argument("--photo", help="照片路径")
    parser.add_argument("--mode", choices=["color", "image", "facial", "style", "hairstyle", "master", "full"], default="full")
    parser.add_argument("--undertone", choices=["暖", "冷", "暖中性", "冷中性"])
    parser.add_argument("--value", choices=["浅", "中", "中深", "深"])
    parser.add_argument("--saturation", choices=["柔和", "明亮", "中", "中高", "高", "极高"])
    parser.add_argument("--contrast", choices=["低", "中", "中高", "高", "极高"])
    parser.add_argument("--gender", choices=["female", "male"], default="female", help="性别")
    parser.add_argument("--face-shape", choices=["oval", "round", "square", "long", "heart", "diamond"], help="脸型")
    parser.add_argument("--style-theme", choices=list(STYLE_THEMES.keys()), help="指定风格主题")
    parser.add_argument("--ai", action="store_true", help="使用 GPT-4o Vision 自动分析照片")
    parser.add_argument("--api-key", help="OpenAI API Key (或使用环境变量 OPENAI_API_KEY)")
    parser.add_argument("--after-image", action="store_true", help="使用 GPT Image 2 生成 After 效果图")
    parser.add_argument("--list", action="store_true", help="列出12季型")
    parser.add_argument("--list-styles", action="store_true", help="列出风格主题")
    parser.add_argument("--list-faces", action="store_true", help="列出脸型分类")
    
    args = parser.parse_args()
    
    if args.list:
        list_seasons()
        sys.exit(0)
    
    if args.list_styles:
        print("\n=== 风格主题 ===")
        for key, theme in STYLE_THEMES.items():
            print(f"  {key:6s} | {theme['name']} | {theme['keywords']}")
        print()
        sys.exit(0)
    
    if args.list_faces:
        print("\n=== 脸型分类 ===")
        for g in ["female", "male"]:
            print(f"\n  {'女士' if g=='female' else '男士'}:")
            for k, v in HAIRSTYLE_DATA[g].items():
                print(f"    {k:8s} | {v['face_name']} | {v['face_desc']}")
        print()
        sys.exit(0)
    
    # AI 模式
    ai_analysis = None
    if args.ai and args.photo:
        api_key = args.api_key or os.environ.get("OPENAI_API_KEY", "")
        if not api_key:
            mode_choice, api_key = get_api_key_interactive()
            if mode_choice == "rules":
                print("  使用规则模式...")
            else:
                ai_analysis = analyze_photo_with_gpt4o(args.photo, api_key)
        else:
            ai_analysis = analyze_photo_with_gpt4o(args.photo, api_key)
        
        # 生成 After 效果图
        if args.after_image and ai_analysis and api_key:
            style = ai_analysis.get("outfit_styles", [{}])[0].get("outfit", "stylish casual")
            colors = ", ".join([c.get("name", "") for c in ai_analysis.get("hair_colors", [])[:3]])
            prompt = GPT_IMAGE2_PROMPT.format(style=style, colors=colors, vibe="elegant and refined")
            after_path = generate_after_image_with_gpt2(args.photo, prompt, api_key)
    
    result = run_diagnosis(
        user_name=args.name,
        photo_path=args.photo,
        mode=args.mode,
        ai_analysis=ai_analysis,
        undertone=args.undertone,
        value=args.value,
        saturation=args.saturation,
        contrast=args.contrast,
        gender=args.gender,
        face_shape=args.face_shape
    )
    
    print("\n✅ 诊断完成！生成文件：")
    for name, path in result.items():
        print(f"  {name}: {path}")
    print()
