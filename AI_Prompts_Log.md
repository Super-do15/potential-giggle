# AI 结对编程与 Vibe Coding 过程记录

> 本文件按作业要求新建于仓库根目录，记录成员向 AI 提问的**最具代表性的 3 次提示词、AI 原始输出，以及人工介入微调/修复的部分**。
> 记录人：勇文斌（UI 界面模块，分支 `feature/ui-a2`）。
> 关联交付物：`docs/prompt-ui-a2.md`（完整系统提示词原文）、`src/base_converter.py`（最终源码，360 行）、PR #1 / PR #2。
> 说明：AI 原始输出篇幅较大时以「摘要 + 关键片段」呈现，完整产物可在上述文件中查阅；所有「现象 / 根因 / 修改 / 验证」均来自实际开发与排查记录，未做虚构。

---

## 交互一：用结构化系统提示词生成程序骨架

### 提示词（Prompt）

将 `docs/prompt-ui-a2.md` 全文放入 AI 编程助手的**系统提示词 / 项目规则**位置（不是作为普通聊天消息），随后发送一句生成指令：

```
请严格按系统提示词的要求，生成完整的「进位制转换步骤演示器」程序，
输出可直接运行的单文件 Python 源码，含详细中文注释与模块化结构。
```

系统提示词的四段结构（节选关键约束）：

```
# 角色设定
你是一名资深 Python GUI 开发者，同时具备计算机组成原理教学经验……
# 具体需求
使用 Python（标准库 tkinter）绘制一个 800x600 的桌面窗口程序……
3. 步骤展示区：逐行展示完整推导过程，而不是只给最终结果。
   - 非十进制转十进制：按权展开，逐位显示「位值 × 位权 = 贡献值」及累加过程。
   - 十进制转其他进制：除基取余法，逐行显示「商 ÷ 基数 = 新商 … 余数」。
   - 其他进制互转：以十进制为中间桥梁，分两段展示上述过程。
# 约束条件
- 仅使用 Python 标准库，不引入任何第三方依赖，单文件即可运行。
- 代码结构模块化，至少分为三层：convert / ui / main，算法层不得直接操作任何界面控件。
- 步骤数据结构化（如列表 + 字段），便于界面层逐行渲染。
- 代码必须包含详细的中文注释。
# 输出要求
先简要说明设计思路（不超过 5 行），再给出完整可运行的 Python 源码，
最后列出运行方式与 3 组可验证的输入示例。
```

### AI 原始输出（摘要）

AI 先给出 5 行设计思路，再输出完整单文件源码，结构与约束逐条对应：

- 三层划分：`ConvertLayer`（纯算法层）/ `ConverterUI`（界面层）/ `main()`（入口层）；
- 步骤用字典列表表示，字段 `phase`（阶段）、`kind`（行类型）、`text`（中文文字），界面层只逐行渲染；
- 算法覆盖三类推导：按权展开累加、除基取余逆序、以十进制为桥的两段转换；
- 结果带进制前缀 `0b / 0o / 0x`，输入校验覆盖空输入、非法字符、超长位数；
- 界面为 800x600，含输入区、操作区、结果区、可滚动的步骤展示区，文字全中文。

生成的源码最终落在 `src/base_converter.py`。

### 人工介入修改

**现象**：AI 初版把图形库写在模块顶层：

```python
import tkinter as tk
from tkinter import ttk, messagebox
```

这样只要 `import base_converter` 就会立刻要求本机有 tkinter，算法层无法脱离图形环境做单元测试；与提示词里「算法层不得直接操作任何界面控件」「步骤数据结构化便于后续扩展」的约束有冲突——**界面依赖被提升到了整个模块的加载期**。

**根因**：AI 把「程序需要 tkinter」直接实现成「模块顶层导入 tkinter」，混淆了「运行入口的依赖」和「算法层的依赖」。

**修改**（人工，已提交进 `a5aff49`）：

1. 删除模块顶层的三行 import，改为在 `main()` 内**按需导入**，并用 `global` 声明供界面层类使用：
   ```python
   def main():
       """程序入口：创建窗口、把算法层与界面层接起来、进入事件循环。"""
       global tk, ttk, messagebox
       import tkinter as tk
       from tkinter import ttk, messagebox
   ```
2. 增加 `from __future__ import annotations`，让类型注解延迟求值，类定义时不需要 `tk` 这个名字真实存在；
3. 在文件头注释中写明「算法层可脱离图形环境单独测试」的设计意图，避免后续维护者把 import 又挪回顶层。

**收益**：算法层成为纯 Python 模块，可在无图形库的解释器上直接加载测试；界面层与算法层的耦合只发生在 `main()` 组装处，更符合提示词的模块化约束。

### 验证

| 验证项 | 结果 |
|---|---|
| `python -m py_compile src/base_converter.py` | 语法编译通过 |
| 正确换算 5 组（`1010` 2→10、`13` 10→2、`FF` 16→2、`77` 8→16、`0` 10→16） | 结果与预期一致，步骤 8～15 行 |
| 输入校验 4 类（空 / 非法字符 `12` 选 2 进制 / `G` 选 16 进制 / 超 24 位） | 均返回中文错误提示，程序不崩溃 |
| 步骤结构字段（每条含 `phase` / `kind` / `text`） | 全部满足 |
| 按权展开含「累加」、除基取余含「余」、互转含「第一段」「第二段」 | 全部满足 |
| 界面层桩模块冒烟测试（构建、事件绑定、结果渲染、错误提示、清空） | 通过 |

---

## 交互二：把"程序跑不起来"反馈给 AI，区分环境缺失与代码缺陷（含「识别 AI 幻觉」）

### 提示词（Prompt）

以下为实际排查中采集到的现象与错误日志，整理为可向 AI 反馈的 Vibe Debug 提示词：

```
我在 Windows 上执行 py src/base_converter.py 前，先检查解释器：
  python -c "import tkinter" → ModuleNotFoundError: No module named 'tkinter'
  py -0p → 只列出 WorkBuddy 内置的 python 3.13.12 与 uv 的 CPython 3.15
  where python → 第一个指向 D:\AI和agent\WorkBuddy\.workbuddy\binaries\python\...

请判断：这是代码写错了，还是运行环境缺东西？给出可验证的解决步骤，
不要让我改掉程序里的 tkinter 用法（界面必须用 tkinter）。
附：src/base_converter.py 的算法层已能独立加载并通过全部换算用例。
```

### AI 原始输出（摘要）

AI 的典型回答方向是：报错来自解释器安装时未勾选 **tcl/tk and IDLE**，属于环境缺失而非代码缺陷；建议安装完整版 Python、勾选 `Add python.exe to PATH`，并用 `python -c "import tkinter; print(tkinter.TkVersion)"` 验证；在 VSCode 里需注意 `Python: Select Interpreter` 别选到内置解释器。

### 人工介入修改（含「识别 AI 幻觉」）

- **幻觉/隐性错误假设**：AI 生成代码时隐含假设「运行环境的 Python 自带 tcl/tk」，却没有把这个前提写进输出。这在标准 CPython 安装包里通常成立，但在**精简版 / 嵌入式 / 工具内置解释器**上不成立。若盲目复制粘贴直接双击运行，会误判为「AI 写的代码有 Bug」。
- **发现方式**：没有直接改代码去「绕过」tkinter，而是先做环境分层排查——对比 `where python`、`py -0p`、`sys.executable`，确认三个解释器来源不同；再结合交互一已把 tkinter 导入收进 `main()` 的事实，判定「算法层无问题、界面层代码无问题、缺的是解释器组件」。
- **修正决策**：保持代码不变，补齐环境依赖——安装带 **tcl/tk and IDLE** 的完整 Python 3.14.11 至 `D:\编码工具\`，并确认 `py` 启动器默认指向它。
- **未采纳的替代方案**：把界面换成非 tkinter 实现、或删掉 GUI 只留命令行，都会违背提示词「使用 tkinter 绘制 800x600 窗口」的硬约束，属于为了消掉报错而牺牲需求，故不采用。
- **顺带修正的操作习惯**：不双击 `.py` 文件（Windows 文件关联可能指向无 tkinter 的解释器），改用 `py src/base_converter.py` 或在 VSCode 中显式选择 `D:\编码工具\python.exe`。

### 验证

```
D:\编码工具\python.exe -c "import tkinter; print(tkinter.TkVersion)"  → 9.0
py -V                                                                  → Python 3.14.11
```

用该解释器重跑 4 组换算全部通过；随后启动 GUI：

```
"/d/编码工具/python.exe" "D:/导论/potential-giggle/src/base_converter.py"
```

窗口正常显示，人工操作后关闭，**退出码 0，全程无输出无异常堆栈，运行 3 分 51 秒**。三组可复核输入：`1010`(2→10) 看按权展开累加、`13`(10→2) 看除基取余逆序、`FF`(16→2) 看两段桥接。

---

## 交互三：把推送报错反馈给 AI，定位证书吊销检查（含「识别不安全的修复建议」）

### 提示词（Prompt）

以下为 `git push` 的实际错误日志，整理为反馈给 AI 的排查提示词：

```
在 Windows 上执行 git push -u origin feature/ui-a2 报：
  fatal: unable to access 'https://github.com/Super-do15/potential-giggle.git/':
  schannel: next InitializeSecurityContext failed: CRYPT_E_NO_REVOCATION_CHECK
  (无法检查证书的吊销状态)
curl -I https://github.com 可连通，说明网络本身没问题。
请给出排查顺序和最小改动的修复方式，要求不要降低 HTTPS 的安全性。
```

### AI 原始输出（摘要）

AI 给出的常见建议按激进程度递增：关闭 Schannel 吊销检查 `http.schannelCheckRevoke false` → 切换 `http.sslBackend openssl` → 临时 `-c http.sslVerify=false` 完全跳过证书校验；并提示可能是本机代理/加速器做了中间转发。

### 人工介入修改（含「识别 AI 低级/不安全建议」）

- **逐条实测而非直接采纳**：依次验证 `curl -I --ssl-no-revoke`、代理环境变量 `env | grep -i proxy`、`git config --show-origin` 的配置来源、以及 Windows 凭据缓存 `cmdkey /list`，确认问题是**证书吊销状态查询被中间网络阻断**，不是账号、不是仓库权限、不是代理配置错误。
- **拒绝最省事但最危险的一条**：`http.sslVerify=false` 虽然能让 push 立刻通过，但它**全局关闭了整个证书链校验**，等于放弃 HTTPS 的身份验证，属于典型的「为消掉报错而引入安全退化」。试过一次用于定位后即弃用，未写入任何配置。
- **同样回滚了 `http.sslBackend openssl`**：切换后端会改变整机 Git 对所有仓库的 TLS 行为，影响面过大，实测后 `git config --global --unset http.sslBackend` 恢复默认。
- **最终采用的最小改动**：只关闭吊销状态检查，并把作用域**限制在本仓库**，而不是写进 `--global`：
  ```
  git config http.sslBackend schannel          # 仓库本地配置
  git config http.schannelCheckRevoke false    # 仓库本地配置
  ```
  保留证书链与域名校验，影响范围仅 `potential-giggle` 一个仓库。
- **认证环节单独处理**：`User canceled device code authentication` 一次设备码登录被取消后，改用浏览器 OAuth 授权完成，凭据由 Git Credential Manager 缓存，与证书问题区分开，避免把两类报错混为一谈。

### 验证

```
git push -u origin feature/ui-a2   → 成功
远程分支 refs/heads/feature/ui-a2 → a5aff49（后续 dc6497c / a5aff49 均经 PR 合入 main）
```

---

## 附：代码审查中发现的两处「名实不符」（识别幻觉型错误）

在对照作业题目与仓库内容时，人工发现两处不是代码 Bug、但会直接影响评分的错误，属于「AI / 文档输出与事实不一致」的典型情形：

1. **README 选题不符**：`README.md` 仍写「逻辑移位与算术移位演示程序」，而本组选定题目为「进位制转换步骤演示器」（清晰展示不同进位制之间转换的详细步骤）。发现方式是逐条对照作业 PDF 第三节与 README 标题。需由负责人走 PR 修订，**不直接推 main**。
2. **队友分支文件名与实现不符**：`feature/core-liuyuhe` 上文件名为「进位制转换步骤演示器」，但代码实为 C/Win32 的逻辑移位/算术移位演示（提交信息 `Add shift operation demonstration application`）。发现方式是 `git ls-tree` + `git show` 读源码，而不是只看文件名或提交信息。已在团队沟通中提出，待全队统一题目。

这两条说明：**提示词与 AI 产物、以及团队文档，都必须人工核对到实际内容**，不能只看标题和文件名。

---

## 自检对照（对齐作业评分点）

| 作业要求 | 本文件对应位置 |
|---|---|
| 最具代表性的 3 次提示词 | 交互一（系统提示词生成）、交互二（错误日志反馈）、交互三（推送报错反馈） |
| AI 原始输出 | 各交互「AI 原始输出（摘要）」，完整产物见 `src/base_converter.py` |
| 人工介入微调/修复 | 交互一（导入位置与延迟注解）、交互二（补装 tcl/tk、不改代码绕过）、交互三（拒绝全局关闭证书校验，改仓库本地最小配置） |
| 识别并修正 AI「幻觉」或低级错误 | 交互二（隐性环境假设）、交互三（不安全的 `sslVerify=false`）、附注（两处名实不符） |
| 非盲目复制粘贴 | 三次交互均有「实测 → 判定根因 → 有取舍地修改 → 验证」闭环 |

---

## 其他成员记录待补

本文件目前仅覆盖 UI 界面模块（`feature/ui-a2`）。按作业要求，其余成员可在本文件后续追加各自的代表性交互与人工介入记录，建议沿用「提示词 / AI 原始输出 / 人工介入修改 / 验证」四段结构：

- `feature/core-liuyuhe`（核心计算模块）
- `feature/core-wangaokun`（核心计算模块）
- `feature/event-lsm`、`feature/event-wangzihan`（事件响应模块）
- `feature/integration`（集成与 README 维护）
