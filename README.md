# 团队项目仓库

> 待补充：在这里写项目名称、一句话简介与项目目标。

## 目录

- [快速开始](#快速开始)
- [团队协作流程](#团队协作流程)
- [分支命名规范](#分支命名规范)
- [提交信息规范](#提交信息规范)

## 快速开始

```bash
# 1. 克隆仓库
git clone <仓库地址>
cd <仓库目录>

# 2. 创建并切换到自己的功能分支
git checkout -b docs/feature-proposal

# 3. 修改、提交、推送
git add .
git commit -m "docs: 添加功能提案初稿"
git push -u origin docs/feature-proposal
```

## 团队协作流程

### 1. 仓库初始化（负责人）

- 在 Gitee / GitHub 上创建项目仓库，可设为私有。
- 初始化 `README.md` 与 `.gitignore` 文件。
- 在仓库设置中将团队成员添加为开发者（Developer），赋予读写权限。

### 2. 克隆与分支（所有成员）

- 使用 `git clone <仓库地址>` 将仓库克隆到本地。
- 各自创建并切换到自己的功能分支，例如：`docs/feature-proposal`。
- 在功能分支上完成开发与提交，通过 Pull Request / Pull Request（合并请求）合入主分支。

## 分支命名规范

| 类型 | 格式 | 示例 |
| --- | --- | --- |
| 文档 | `docs/<功能名>` | `docs/feature-proposal` |
| 功能 | `feature/<功能名>` | `feature/user-login` |
| 修复 | `fix/<问题描述>` | `fix/navbar-overlap` |
| 测试 | `test/<模块名>` | `test/payment` |

## 提交信息规范

推荐使用 `type: 描述` 格式：

- `feat:` 新增功能
- `fix:` 修复问题
- `docs:` 文档变更
- `style:` 格式调整（不影响逻辑）
- `refactor:` 代码重构
- `test:` 测试相关

## 待办

- [ ] 补充项目名称与简介
- [ ] 补充技术栈与开发环境要求
- [ ] 补充本地运行步骤
