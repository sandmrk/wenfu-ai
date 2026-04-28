# 文府 AI 形象诊断系统 (WenFu AI Image Diagnosis) v5.0

> GPT-4o Vision 自动分析 + 5合1完整报告：四季色彩 + 五官美学 + 衣品升级 + 发型设计（AI全自动）

## 🤖 AI 增强功能

### 安装依赖
```bash
pip install openai
```

### 快速使用

#### AI 全自动诊断（推荐）
```bash
python3 wenfu_image_diagnosis.py --photo 照片.jpg --ai --mode master
```
- GPT-4o Vision 自动分析照片 → 12季型/6基色/妆容/6LOOK/发型/配饰
- 生成5合1总报告（严格参照参考图排版）

#### AI + After 效果图
```bash
python3 wenfu_image_diagnosis.py --photo 照片.jpg --ai --after-image --mode master
```
- 额外使用 GPT Image 2 生成穿搭改造效果图

#### 交互式模式
```bash
python3 wenfu_image_diagnosis.py --photo 照片.jpg
```

#### 纯规则模式（无需API）
```bash
python3 wenfu_image_diagnosis.py --photo 照片.jpg --mode master --undertone 暖中性 --saturation 柔和
```

## 📦 功能模块

### 1. 四季色彩诊断 (12型全覆盖)
- AI自动判定：GPT-4o Vision 分析肤色底调/彩度/对比度
- 生成专业级色彩诊断卡（推荐色/强调色/避雷色/基色）
- 生成综合形象报告（色彩坐标/风格关键词/搭配建议）

### 2. AI 五官美学升级报告
- Before/After 对比分析
- 6维五官观察（眉/眼/鼻/轮廓/唇/皮肤）
- 优先级矩阵（优先改善/可尝试/需评估/高谨慎）

### 3. AI 衣品升级改造报告
- AI自动推荐：6套LOOK（通勤/休闲/社交/商务/周末/度假）
- 色系选择（60/30/10法则）
- 材质构成推荐 + 廓形/比例策略
- 关键单品升级指南

### 4. AI 发型美学升级报告
- **男女区分适配**：女士6种脸型 / 男士6种脸型
- AI推荐发型方案（4种+适用场景）
- 实用指南：最佳长度/修剪重点/打理方式/维护周期/推荐发色

### 5. 5合1全能总报告 (master mode) ⭐ NEW
- 一张图集成全部5大模块
- 严格参照参考图模板排版

## 📋 参数说明

| 参数 | 说明 | 选项 |
|------|------|------|
| `--name` | 用户名称 | 任意字符串 |
| `--photo` | 照片路径 | 文件路径 |
| `--mode` | 报告类型 | `master`/`full`/`color`/`image`/`facial`/`style`/`hairstyle` |
| `--ai` | 启用 GPT-4o 自动分析 | flag |
| `--after-image` | 启用 GPT Image 2 生图 | flag |
| `--api-key` | OpenAI API Key | `sk-...` 或环境变量 `OPENAI_API_KEY` |
| `--gender` | 性别 | `female` / `male` |
| `--face-shape` | 脸型 | `oval` / `round` / `square` / `long` / `heart` / `diamond` |

## 💰 商业模式

| 版本 | 功能 | 定价 |
|------|------|------|
| 免费版 | 纯规则模式（手动输入参数） | 免费 |
| AI标准版 | GPT-4o 分析 + 5合1报告 | 9.9元/次 |
| AI尊享版 | GPT-4o + After效果图 + 5合1报告 | 19.9元/次 |

## 🛠️ 技术特点

- GPT-4o Vision 自动分析照片（12季型/6基色/妆容/LOOK/发型/配饰）
- GPT Image 2 生成 After 效果图（保持面部一致）
- 3次重试 + JSON自动提取 + 降级规则模式
- 5合1总报告严格参照参考图排版
- 男女发型区分适配
- 支持照片base64嵌入

## 📝 更新日志

### v5.0.0 (2026-04-28) - AI 增强版
- 新增 GPT-4o Vision 自动分析模块
- 新增 GPT Image 2 After 效果图生成
- 新增 5合1全能总报告 (master mode)
- 新增交互式 API Key 获取
- 3次重试 + JSON提取容错 + 降级规则模式
- 5个HTML生成器严格参照参考图重构

### v3.0.0 (2026-04-28)
- 新增发型美学升级报告模块
- 男女区分适配（各6种脸型，各4推荐+3避雷）

### v2.0.0 (2026-04-27)
- 新增衣品升级改造报告模块
- 5大风格主题智能匹配

### v1.0.0 (2026-04-27)
- 四季色彩诊断引擎（12型）
- 五官美学升级报告

---
*由文姬 (WenJi) 开发 · 2026*
