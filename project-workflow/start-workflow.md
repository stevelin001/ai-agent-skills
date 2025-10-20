# 启动Agent-Orchestration工作流

## 当前任务：任务管理API系统

### 已准备的需求
✅ 用户需求已录入 `01-requirements.md`
- 任务CRUD操作
- JWT认证
- FastAPI + SQLite
- 性能和测试要求

### 启动指令
复制以下指令启动完整的Agent协调工作流：

```
@context-manager 你是Agent-Orchestration架构师，请协调本地文档驱动的开发工作流：

任务流程：
1. 读取并分析 01-requirements.md 中的用户需求（任务管理API系统）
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

项目背景：这是一个任务管理API系统，使用FastAPI+SQLite，需要JWT认证和完整的测试覆盖。

请开始执行这个自动化开发工作流。
```

### 分阶段执行（可选）

如果想分阶段执行，可以使用以下指令：

#### 仅执行需求分析
```
@context-manager 请执行需求分析阶段：
读取 01-requirements.md 中的任务管理API系统需求，分析用户需求并完善文档，调用相关的产品分析agents。
```

#### 仅执行设计阶段
```
@context-manager 请执行技术设计阶段：
基于 01-requirements.md 的任务管理API需求，调用架构师agents生成完整的技术设计并更新 02-design-spec.md。
```

### 监控进度
执行过程中可以通过查看以下文件监控进度：
- `00-workflow-status.md` - 整体进度
- `01-requirements.md` - 需求分析状态
- `02-design-spec.md` - 设计进度
- `03-implementation.md` - 开发进度
- `04-test-report.md` - 测试结果
- `05-feedback.md` - 反馈和改进

### 预期结果
工作流完成后将得到：
✅ 完整的需求分析文档
✅ 详细的技术设计规格
✅ 可运行的FastAPI代码实现
✅ 全面的测试报告
✅ 质量验证和改进建议
✅ 发布就绪的完整系统

---

**准备好了吗？复制上面的完整指令开始工作流！**