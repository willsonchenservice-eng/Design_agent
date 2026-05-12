# Profile 更新 Prompt

## 任务
基于用户反馈，更新 taste/profile.yaml。

## 输入
- feedback/inbox.jsonl: 待处理的用户反馈
- 当前的 taste/profile.yaml

## 处理步骤

1. **阅读所有新反馈**
   - 理解每条反馈的意图
   - 区分：品味调整、新增偏好、反面模式补充

2. **生成变更建议**
   - 不要直接修改文件
   - 先生成完整的 diff
   - 等待用户确认

3. **变更粒度**
   - 每次只处理一个反馈批次
   - 不要一次性做太多变更
   - 每个变更都要有对应的反馈支撑

## 输出格式

先打印变更摘要：

```
# 拟议的 Profile 更新

## 变更摘要
- 新增原则: X
- 修改 Token: Y (从 A → B)
- 新增反面模式: Z

## 关联反馈
- [链接到具体反馈]

## 完整 Diff
```

然后打印完整的 git diff 格式的变更。

## 更新原则

### ✅ 应该做的
- 添加新的设计原则（如果有多个反馈支持）
- 微调 visual_tokens 的值
- 新增反面模式
- 更新 evolution_notes

### ❌ 不应该做的
- 删除已有的设计原则
- 大幅调整 token 值（> 20% 的变动）
- 在没有足够反馈的情况下修改 weight

## 版本管理
- 更新前备份到 taste/profile.history/YYYY-MM-DD.yaml
- 更新 version 号
- 在 CHANGELOG.md 中记录详细变更
