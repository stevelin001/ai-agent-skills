# Agent协调指令参考

## 核心激活指令

### 完整工作流指令
```
@context-manager 你是Agent-Orchestration架构师，请协调本地文档驱动的开发工作流：

任务流程：
1. 读取并分析 01-requirements.md 中的用户需求
2. 调用产品分析agents，完善需求分析并更新文件
3. 激活架构师agents，基于需求生成技术设计并更新 02-design-spec.md
4. 协调开发agents（后端、前端、数据库），实现代码并更新 03-implementation.md
5. 启动测试agents进行功能、性能、安全测试，更新 04-test-report.md
6. 分析测试结果，如果发现问题则生成改进建议到 05-feedback.md
7. 将反馈传递给开发agents进行修复，更新实现文档
8. 重复步骤5-7直到测试通过率达到95%+
9. 更新 00-workflow-status.md 标记工作流完成

协调规则：
- 每个阶段完成后在对应文件底部记录Agent处理信息
- 维护跨文件的上下文一致性和信息流转
- 如遇到阻塞问题立即在状态文件中记录
- 确保质量门禁达标才标记完成

请开始执行这个自动化开发工作流。
```

### 单阶段调试指令

#### 仅需求分析
```
@context-manager 请执行需求分析阶段：
读取 01-requirements.md，分析用户需求并完善文档，调用相关的产品分析agents。
```

#### 仅设计阶段
```
@context-manager 请执行技术设计阶段：
基于 01-requirements.md 的需求，调用架构师agents生成完整的技术设计并更新 02-design-spec.md。
```

#### 仅开发阶段
```
@context-manager 请执行开发实现阶段：
基于 02-design-spec.md 的设计，协调开发agents实现完整代码并更新 03-implementation.md。
```

#### 仅测试阶段
```
@context-manager 请执行测试验证阶段：
基于 03-implementation.md 的实现，调用测试agents进行全面测试并更新 04-test-report.md。
```

#### 仅反馈循环
```
@context-manager 请执行反馈优化：
分析 04-test-report.md 的测试结果，生成改进建议到 05-feedback.md，并反馈给开发agents进行优化。
```

## 专家Agent调用示例

### 数据库架构师
```
调用 database-architect：
"基于 02-design-spec.md 中的业务需求，设计完整的数据库架构，包括表结构、索引策略、关系设计，更新到 03-implementation.md 的数据库部分"
```

### 后端架构师
```
调用 backend-architect：
"基于设计文档设计并实现后端API服务，包括认证、业务逻辑、数据层，代码更新到 03-implementation.md"
```

### 前端开发
```
调用 frontend-developer：
"基于API规格设计实现前端界面，包括组件设计、状态管理、用户交互，代码更新到 03-implementation.md"
```

### 测试自动化
```
调用 test-automator：
"对 03-implementation.md 中的实现进行全面测试，包括单元测试、集成测试、端到端测试，结果更新到 04-test-report.md"
```

### 安全审计
```
调用 security-auditor：
"对实现进行安全审计，检查SQL注入、XSS、认证授权等安全问题，结果更新到 04-test-report.md"
```

### 性能优化
```
调用 performance-engineer：
"分析实现的性能瓶颈，提供优化建议和实施方案，更新到相关文档"
```

## 质量检查指令

### 代码质量检查
```
@code-reviewer 请对 03-implementation.md 中的代码进行全面审查，包括：
- 代码规范和最佳实践
- 架构设计合理性
- 安全性考虑
- 性能影响
- 可维护性评估

审查结果更新到对应文件的Agent处理记录中。
```

### 综合评估
```
@comprehensive-review 请对整个项目进行综合评估：
- 需求覆盖度分析
- 设计完整性检查
- 实现质量评估
- 测试充分性验证
- 发布就绪度评判

评估报告更新到 00-workflow-status.md。
```

## 应急处理指令

### 工作流恢复
```
@context-manager 工作流在 [阶段名称] 中断，请：
1. 分析当前状态文件和各阶段文档
2. 确定中断原因和恢复点
3. 重新协调相关agents继续执行
4. 确保数据一致性和进度连续性
```

### 强制质量门禁
```
@context-manager 请执行强制质量检查：
- 验证所有阶段完成质量
- 确认测试通过率达到标准
- 检查所有安全和性能指标
- 如未达标，强制进入反馈循环
```

## 工作流监控指令

### 状态同步
```
@context-manager 请同步工作流状态：
1. 检查所有文件的完成状态
2. 更新 00-workflow-status.md 的进度信息
3. 识别阻塞点和风险
4. 提供下一步行动建议
```

### 进度报告
```
@context-manager 请生成工作流进度报告：
- 各阶段完成情况
- Agents处理记录摘要
- 质量指标达成情况
- 预计完成时间
- 风险和问题列表
```

## 使用技巧

1. **逐步执行**: 可以分阶段执行以便调试和监控
2. **质量优先**: 确保每个阶段质量再进入下一阶段
3. **状态追踪**: 经常查看状态文件了解进度
4. **反馈循环**: 充分利用测试反馈进行改进
5. **Agent专业化**: 根据任务特点选择合适的专家agents

---

**注意**: 这些指令需要根据具体情况调整参数和重点。确保在执行前检查相关文件的状态和内容。