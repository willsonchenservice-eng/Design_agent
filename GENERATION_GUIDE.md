# 生图工具使用指南

基于设计品味的 AI 生图工作流

## 快速开始

### 1. 测试 API
```bash
python3 scripts/test_api.py
```

### 2. 生成提示词
```bash
python3 scripts/prompt_engineer.py
```

可选分类：
- `dashboard` / `ui` - 仪表盘/UI界面
- `mobile` - 移动端 APP
- `landing` - Landing Page
- `logo` / `brand` - Logo/品牌

### 3. 生成图片
```bash
python3 scripts/generate_image.py [ui|mobile|landing|logo]
```

---

## 设计品味提示词库

### UI / Dashboard 设计
```
UI interface design, dashboard design, high information density, functionalist aesthetics, function first, concise and restrained, gray color palette, warm gray background (#f5f5f5, #fafafa), delicate hierarchical relationships, establish hierarchy through font weight and spacing, no strong contrast, subtle rounded corners (2-6px), subtle borders and shadows, modern minimalism, data visualization, clear information architecture, high quality UI, product design, high information density, light interface, function-oriented design, subtle gradients, soft shadows, clean typography
```

### 移动端 APP 设计
```
mobile app design, iOS interface, high information density, clean and concise, functionalist design, restrained color palette, warm gray background, subtle hierarchy, slight rounded corners (4-6px), minimal decoration, clear information architecture, modern UI design, product design, SF Pro font, subtle shadows, no excessive animation, information dense layout
```

### Landing Page 设计
```
landing page design, website design, high information density, functionalist aesthetics, clean layout, warm gray and neutral color palette, subtle hierarchy through typography and spacing, slight rounded corners, restrained use of accent colors, modern web design, clear content hierarchy, minimal decorative elements, content-focused design
```

### Logo / 品牌设计
```
brand logo design, minimal and modern, functionalist aesthetics, geometric shapes, restrained color palette (black, white, warm grays), subtle details, no excessive decoration, timeless design, clear and memorable, high quality brand design, minimalist logo
```

---

## 工作流程

1. **灵感收集** → 在 Eagle 中保存参考
2. **品味沉淀** → 更新 taste/profile.yaml
3. **提示词生成** → 运行 prompt_engineer.py
4. **生成图片** → 调用火山引擎 API
5. **评估反馈** → 给出评价，迭代品味

---

## 输出目录结构

```
generations/
└── run_20260422_143022/
    ├── result.json    # API 原始返回
    ├── prompt.txt     # 提示词
    └── image.png      # 生成的图片
```
