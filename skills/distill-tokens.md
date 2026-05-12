# Design Tokens 蒸馏 Prompt

## 任务
从本次策展的精选作品中，提炼可量化的 design tokens，用于丰富和修正用户的品味档案。

## 输入
- selected.md: 本次策展的精选作品
- 当前的 taste/profile.yaml

## 输出格式

```json
{
  "new_tokens": {
    "typography": [],
    "spacing": [],
    "color": [],
    "interaction": [],
    "layout": []
  },
  "token_suggestions": [
    {
      "token_path": "visual_tokens.typography.line_height",
      "current_value": "1.3",
      "suggested_value": "1.35",
      "confidence": 0.7,
      "reason": "3个精选作品都使用了略宽松的行高，但仍保持信息密度"
    }
  ],
  "new_patterns": [
    {
      "name": "模式名称",
      "description": "描述这个模式",
      "examples": ["作品1", "作品2"],
      "should_add_to_profile": true
    }
  ]
}
```

## 分析维度

### 1. 排版
- 字体组合（标题/正文/代码）
- 字号比例
- 行高范围
- 字重使用

### 2. 间距
- 网格系统
- 组件内间距
- 组件间间距
- 区块间距

### 3. 色彩
- 主色/辅色比例
- 灰度层级
- 强调色使用频率
- 背景色偏好

### 4. 交互
- 悬停效果
- 点击反馈
- 加载状态
- 过渡动画时长

### 5. 布局
- 栅格列数
- 内容最大宽度
- 侧边栏比例
- 信息密度指标

## 注意事项
- 只提取可量化的模式
- 每个建议都要有具体的作品支撑
- 置信度 < 0.6 的建议不要列出
