# potential-giggle

> 团队项目仓库 —— AI 结对编程作业（逻辑移位与算术移位演示程序）

## 目录

- [快速开始](#快速开始)
- [团队协作流程](#团队协作流程)
- [分支说明](#分支说明)
- [提交信息规范](#提交信息规范)

## 快速开始

```bash
# 1. 克隆仓库
git clone https://github.com/Super-do15/potential-giggle.git
cd potential-giggle

# 2. 创建并切换到自己的功能分支
git checkout -b feature/你的分支名

# 3. 修改、提交、推送
git add .
git commit -m "feat: 完成 XX 模块"
git push -u origin feature/你的分支名
```

## 团队协作流程

### 1. 仓库初始化（负责人）

- 在 GitHub 上创建项目仓库，初始化 `README.md` 与 `.gitignore`。
- 在仓库设置中将团队成员添加为开发者（Developer），赋予读写权限。

### 2. 克隆与分支（所有成员）

- 使用 `git clone` 将仓库克隆到本地。
- 各自创建并切换到自己的功能分支。
- 在功能分支上完成开发与提交，通过 Pull Request（合并请求）合入主分支。

## 分支说明

三人一组、两人结对，共六条成员分支，另加创始人集成分支：

| 分支名 | 模块 | 角色 |
| --- | --- | --- |
| `feature/ui-driver` | UI 界面 | 驾驶者 |
| `feature/ui-validator` | UI 界面 | 验证者 |
| `feature/core-driver` | 核心计算 | 驾驶者 |
| `feature/core-validator` | 核心计算 | 验证者 |
| `feature/event-driver` | 事件响应 | 驾驶者 |
| `feature/event-validator` | 事件响应 | 验证者 |
| `feature/integration` | 集成 | 创始人（装配主程序、汇总记录） |

合并顺序：核心计算 → UI 界面 → 事件响应 → 集成。

## 提交信息规范

推荐使用 `type: 描述` 格式：

- `feat:` 新增功能
- `fix:` 修复问题
- `docs:` 文档变更
- `style:` 格式调整（不影响逻辑）
- `refactor:` 代码重构
- `test:` 测试相关
