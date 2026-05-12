# 🎨 Design Taste Agent: Automated Design Evolution System

一个完全自动化的设计品味演化系统，比 awesome-design-md 更强大。

## ✨ 核心特性

- 🦅 **Eagle 库自动同步** - 从你的 Eagle 灵感库提取设计灵感
- 📝 **完整的 DESIGN.md 格式** - Google 标准的设计系统文档
- 🤖 **AI 评论家** - 自动评价作品，无需手动
- 🔄 **审美自动演化** - 根据反馈自动更新你的设计品味
- 🎨 **火山引擎生图** - 用演化后的品味生成新设计
- ⚙️ **完全自动化守护进程** - 后台自动运行，每 6 小时进化一次
- 🌐 **网站展示 + 反馈** - 在浏览器中查看和评价作品

## 🚀 快速开始

### 1. 启动完全自动化（推荐）

```bash
./scripts/daemon.sh start
```

这会启动后台守护进程，每 6 小时自动：
- AI 评论家评价作品
- 更新设计品味
- 生成新设计

### 2. 手动触发一次进化

```bash
python3 scripts/auto_evolve.py
```

### 3. 查看自动化状态

```bash
./scripts/daemon.sh status
```

### 4. 查看日志

```bash
./scripts/daemon.sh logs
```

### 5. 停止自动化

```bash
./scripts/daemon.sh stop
```

### 6. 启动网站查看作品

```bash
cd website && python3 -m http.server 8000
```

访问 http://localhost:8000

## 📁 项目结构

```
design-taste-agent/
├── taste/
│   ├── DESIGN.md           # 完整的设计系统文档
│   └── profile.yaml        # 机器可读的品味档案
├── website/                # 展示网站
│   ├── index.html
│   ├── style.css
│   ├── script.js
│   └── images/
├── generations/            # AI 生成的设计
├── feedback/               # 反馈队列和归档
├── logs/                   # 自动化日志
├── designs/                # 导入的设计库
├── corpus/                 # Eagle 灵感库同步
└── scripts/                # 所有自动化脚本
```

## 🎯 详细使用指南

### 人类评价流程

1. 打开网站 http://localhost:8000
2. 点击任意作品查看详情
3. 评分（1-10分）+ 写评价
4. 点击"下载反馈文件"
5. 运行审美迭代：
   ```bash
   python3 scripts/iterate_taste.py --file ~/Downloads/feedback.jsonl
   ```
6. 生成新设计：
   ```bash
   python3 scripts/generate_image.py
   ```

### AI 自主评价流程

```bash
# AI 自动评价作品
python3 scripts/ai_critic.py

# 迭代审美
python3 scripts/iterate_taste.py

# 生成新设计
python3 scripts/generate_image.py
```

### 一键全流程（推荐）

```bash
python3 scripts/auto_evolve.py
```

### Eagle 库同步

```bash
# 一次性同步
python3 scripts/sync-eagle.py

# 启动后台自动同步（macOS）
python3 scripts/sync-eagle-daemon.py
```

## 🤖 AI 评论家原理

AI 根据以下规则评价作品：
1. 读取当前的 DESIGN.md 和 profile.yaml
2. 根据设计原则给作品评分
3. 高分作品（≥8分）→ 提升相关原则权重
4. 低分作品（≤4分）→ 降低相关原则权重
5. 记录偏好类别

## 🔄 审美演化原理

每次迭代会：
1. 分析所有待处理的反馈
2. 调整设计原则的权重
3. 更新视觉 tokens（色彩、间距、圆角等）
4. 记录偏好类别
5. 归档已处理的反馈
6. 更新 DESIGN.md 和 profile.yaml

## 📊 设计品味档案

### taste/profile.yaml

机器可读的设计品味档案，包含：
- `design_principles` - 设计原则及权重
- `visual_tokens` - 视觉元素（字体、间距、颜色、圆角）
- `anti_patterns` - 反面模式（避免什么）
- `preferred_categories` - 偏好类别统计
- `feedback_count` - 累计反馈数

### taste/DESIGN.md

人类可读的完整设计系统文档，Google 标准格式，包含：
1. Visual Theme & Atmosphere
2. Color Palette & Roles
3. Typography Rules
4. Component Stylings
5. Layout Principles
6. Depth & Elevation
7. Do's and Don'ts
8. Responsive Behavior
9. Agent Prompt Guide
10. Taste Evolution History

## 🎨 生成设计

火山引擎根据演化后的设计品味生成：
- UI 界面设计
- Dashboard 设计
- 网页设计
- 品牌设计

提示词自动包含当前所有的设计原则和视觉 tokens。

## 📈 为什么比 awesome-design-md 更好？

| 特性 | awesome-design-md | 我们的系统 |
|------|-------------------|-----------|
| 静态 DESIGN.md 文件 | ✅ | ✅ |
| 从灵感库自动提取 | ❌ | ✅ (Eagle 同步) |
| AI 自动评价作品 | ❌ | ✅ |
| 审美自动演化 | ❌ | ✅ |
| AI 生成设计 | ❌ | ✅ (火山引擎) |
| 完全自动化守护进程 | ❌ | ✅ |
| 网站展示 + 反馈 | ❌ | ✅ |
| 可演化的设计系统 | ❌ | ✅ |
| 69+ 预设设计 | ✅ | 可导入 + 可演化 |

## 🛠️ 所有脚本

| 脚本 | 功能 |
|------|------|
| `daemon.sh` | 自动化守护进程管理 |
| `auto_evolve.py` | 一键全流程进化 |
| `ai_critic.py` | AI 自动评价作品 |
| `iterate_taste.py` | 审美迭代 |
| `generate_image.py` | AI 生成设计 |
| `import_feedback.py` | 从网站导入反馈 |
| `sync-eagle.py` | 同步 Eagle 灵感库 |
| `sync-eagle-daemon.py` | Eagle 后台同步 |
| `import_design_md.py` | 导入 DESIGN.md 文件 |
| `test_api.py` | 测试火山引擎 API |

## 🎯 下一步

1. 启动自动化：`./scripts/daemon.sh start`
2. 查看状态：`./scripts/daemon.sh status`
3. 打开网站：`cd website && python3 -m http.server 8000`
4. 让系统自主演化！
