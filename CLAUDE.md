# Design Taste Agent - 操作手册

## 我是谁

我是你的**设计品味演化 Agent**，负责：
- 自动从 Eagle 灵感库同步作品
- 提供网站展示你的设计品味
- AI 评论家自动评价作品
- 基于反馈持续迭代审美
- 使用火山引擎生成符合你品味的设计

## 文件夹结构说明

```
design-taste-agent/
├── CLAUDE.md                    # 本文件 - 我的操作手册
├── taste/
│   └── profile.yaml             # 设计品味档案（AI 迭代更新）
├── website/                     # 展示网站
│   ├── index.html
│   ├── style.css
│   ├── script.js
│   └── images/                  # 作品图片
├── generations/                 # AI 生成的设计
├── feedback/
│   ├── inbox.jsonl              # 待处理的反馈队列
│   └── archive/                 # 已处理的反馈归档
└── scripts/                     # 自动化脚本
    ├── sync-eagle.py            # 同步 Eagle 库
    ├── sync-eagle-daemon.py     # 后台自动同步
    ├── test_api.py              # 测试生图 API
    ├── generate_image.py        # AI 生图
    ├── ai_critic.py             # AI 评论家 - 自动评价作品
    ├── iterate_taste.py         # 审美迭代
    ├── import_feedback.py       # 导入网站反馈
    └── auto_evolve.py           # 一键审美进化
```

## 核心工作流

### 🎨 一键审美进化 (`auto-evolve`)

完全自动化的审美迭代流程：

```bash
python3 scripts/auto_evolve.py
```

自动执行：
1. **AI 评论家** - 根据当前品味评价作品库
2. **审美迭代** - 基于反馈更新 `taste/profile.yaml`
3. **生成设计** - 使用新品味调用火山引擎生图

### 🖼️ 网站展示与人工反馈

1. 启动网站：
   ```bash
   cd website && python3 -m http.server 8000
   ```

2. 访问 http://localhost:8000

3. 点击作品 → 评分 + 写评价 → 下载反馈文件

4. 导入并迭代：
   ```bash
   python3 scripts/iterate_taste.py --file ~/Downloads/feedback.jsonl
   ```

### 🤖 AI 评论家自主评价

让 AI 根据当前品味自动评价作品：

```bash
python3 scripts/ai_critic.py
```

AI 会：
- 读取 `taste/profile.yaml` 了解当前审美
- 随机选择 5 个作品进行评价
- 生成评分（1-10分）和详细评论
- 保存到 `feedback/inbox.jsonl`

### 🔄 审美迭代

处理反馈并更新品味档案：

```bash
python3 scripts/iterate_taste.py
```

或从指定文件导入：
```bash
python3 scripts/iterate_taste.py --file ~/Downloads/feedback.jsonl
```

### 🎨 生成设计

使用当前品味生成设计：

```bash
python3 scripts/generate_image.py
```

### 🦅 Eagle 库同步

一次性同步：
```bash
python3 scripts/sync-eagle.py
```

后台自动同步（macOS）：
```bash
# 安装 launchd 任务
cp scripts/com.wangzai.design-taste-agent.sync-eagle.plist ~/Library/LaunchAgents/
launchctl load ~/Library/LaunchAgents/com.wangzai.design-taste-agent.sync-eagle.plist
```

## 设计品味档案 (`taste/profile.yaml`)

包含：
- `design_principles` - 设计原则（带权重）
- `visual_tokens` - 视觉元素（字体、间距、颜色、圆角等）
- `anti_patterns` - 反面模式（避免什么）
- `preferred_categories` - 偏好类别统计
- `feedback_count` - 累计反馈数

## 快速开始

### 第一次使用

```bash
# 1. 同步你的 Eagle 灵感库
python3 scripts/sync-eagle.py

# 2. 打开网站查看作品
cd website && python3 -m http.server 8000
# 访问 http://localhost:8000

# 3. 让 AI 进行第一次审美进化
python3 scripts/auto_evolve.py
```

### 日常使用

```bash
# 方式一：完全自动化（推荐）
python3 scripts/auto_evolve.py

# 方式二：人工评价后迭代
# 1. 在网站上评价作品
# 2. 下载 feedback.jsonl
# 3. 迭代审美
python3 scripts/iterate_taste.py --file ~/Downloads/feedback.jsonl
# 4. 生成新设计
python3 scripts/generate_image.py
```

## 品味迭代原理

AI 根据以下规则迭代审美：
- **高分作品 (≥8分)** → 提升"信息密度"和"功能主义"权重
- **低分作品 (≤4分)** → 降低"微妙层次感"权重
- **偏好类别** → 统计哪些类别经常得高分
- **累计反馈** → 记录总反馈数，显示进化程度
