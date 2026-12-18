# potential-giggle

> 团队项目仓库 —— AI 结对编程作业：**进位制转换步骤演示器**（含逻辑移位 / 算术移位）
>
> 单文件 Python 程序，入口 `src/base_converter.py`，只用标准库 tkinter，无需 `pip install` 任何依赖。
> 程序含「进位制转换」与「移位运算」两个标签页：前者逐行展示按权展开 / 除基取余推导，后者对比逻辑移位与算术移位的符号位处理。

## 目录

- [快速开始](#快速开始)
- [文档索引](#文档索引)
- [团队协作流程](#团队协作流程)
- [分支说明](#分支说明)
- [提交信息规范](#提交信息规范)

## 快速开始

```bash
# 1. 克隆仓库
git clone https://github.com/Super-do15/potential-giggle.git
cd potential-giggle

# 2. 直接运行（Python 3.8+，无需安装任何依赖）
python src/base_converter.py

# 3. 开发时先建自己的功能分支
git checkout -b feature/你的分支名
```

## 文档索引

所有项目文档统一放在 `docs/` 下，按「要看什么」来找：

| 文档 | 内容 |
| --- | --- |
| [项目需求与设计文档](docs/项目需求与设计文档.md) | 需求、三层架构、接口约定、分工、开发环境、模块细化、程序流程 |
| [项目简介](docs/项目简介.md) | 项目定位、功能清单、运行方式 |
| [测试记录](docs/测试记录.md) | 功能测试用例与结果 |
| [难点分析与项目总结](docs/难点分析与项目总结.md) | 4 个技术难点、测试效果、项目总结 |
| [AI 结对编程记录](AI_Prompts_Log.md) | 3 次代表性提示词、AI 原始输出、人工修改（按作业要求置于仓库根目录） |
| [UI 模块功能提案](docs/ui-a2-proposal.md) | UI 模块功能划分提案 |
| [UI 提示词原文](docs/prompt-ui-a2.md) | 生成程序骨架时使用的系统提示词全文 |
| [冲突演练记录](docs/冲突演练记录.md) | 合并冲突的制造、解决与验证全过程 |

## 运行截图

**进位制转换**（输入 22，从十进制转二进制，逐行展示除基取余过程）：

![进位制转换运行截图](docs/images/run-convert.png)

**移位运算**（0xFFFFFFF8 算术右移 1 位，对比逻辑/算术移位的符号位处理）：

![移位运算运行截图](docs/images/run-shift.png)

其他配图（系统架构图、测试结果图）统一放在 `docs/images/`。

## 团队协作流程

### 1. 仓库初始化（负责人）

- 在 GitHub 上创建项目仓库，初始化 `README.md` 与 `.gitignore`。
- 在仓库设置中将团队成员添加为开发者（Developer），赋予读写权限。

### 2. 克隆与分支（所有成员）

- 使用 `git clone` 将仓库克隆到本地，`git pull` 保证与 `main` 同步。
- 各自创建并切换到自己的功能分支，**一个分支只做一件事**。
- 完成开发后提交并推送，通过 Pull Request 合入 `main`。

### 3. 合并顺序

核心计算 → UI 界面 → 事件响应 → 文档 → 集成。每次合并前先把最新 `main` 合进自己的分支，解完冲突再提审核。

## 分支说明

| 分支名 | 模块 | 状态 |
| --- | --- | --- |
| `main` | 可运行版本 | 只接受 PR 合并，禁止直接提交 |
| `feature/ui-a2` | UI 界面 + 程序骨架 | 已合并（PR #1 / #2 / #5） |
| `feature/core-wangaokun` | 核心计算 | 已合并（PR #6） |
| `feature/event-wangzihan` | 事件响应 + 文档 | 已合并（PR #7） |
| `feature/event-lsm` | 文档 / 难点与总结 | 已合并（PR #8） |
| `feature/integration` | 集成装配 | 已合并（PR #3 / #9 / #10） |
| `feature/core-liuyuhe` | 移位运算模块 | 已并入 main（Python 版移位页） |
| `feature/ui-screen-size` | 界面尺寸 / 冲突演练 | 已合并（合并冲突已解决，见冲突演练记录） |

## 提交信息规范

推荐使用 `type: 描述` 格式：

- `feat:` 新增功能
- `fix:` 修复问题
- `docs:` 文档变更
- `style:` 格式调整（不影响逻辑）
- `refactor:` 代码重构
- `test:` 测试相关