# Ponytail (马尾)

*他什么也不说。只写一行。它能用。*

Ponytail 是一个 **懒人资深开发者模式**，专为 AI 编程助手设计。在写代码之前，它会停在第一个成立的阶梯上：

```
1. 这东西真的需要存在吗？    → 不需要：跳过（YAGNI 原则）
2. 标准库能搞定吗？          → 用标准库
3. 原生平台功能能覆盖吗？    → 用原生功能
4. 已安装的依赖能解决吗？    → 用已有依赖
5. 一行代码能搞定吗？        → 就写一行
6. 只有以上都不行时：        → 写最少能跑的代码
```

**代码量减少约 54%（最高 94%）· 成本降低约 20% · 速度提升约 27% · 100% 安全**

以上数据来自真实的 Claude Code 会话，对一个真实的 FastAPI + React 开源仓库进行 12 个功能任务的实测结果（Haiku 4.5 模型，n=4 次重复）。

---

## 这是什么？

这原本是一个 [GitHub 上 38k+ Stars 的 JavaScript 项目](https://github.com/DietrichGebert/ponytail)，我们把它用 **Python 完整重构** 了。

它本质上是一个 **AI 助手的指令系统**，告诉 AI 助手："别过度工程化，别写没必要的代码，用最懒的方式解决问题。"

## 功能模块

| 模块 | 说明 |
|------|------|
| **指令生成器** | 根据 3 种强度级别（lite/full/ultra）生成懒人开发规则 |
| **配置系统** | 从环境变量 → 配置文件 → 默认值，逐级解析模式设置 |
| **技能系统** | 6 个 SKILL.md 技能定义，供 AI 助手读取 |
| **命令系统** | 6 个 TOML 命令定义，适配多种 AI 平台 |
| **CLI 命令行** | `ponytail` 命令查看指令、列出技能、查看/设置配置 |
| **MCP 服务器** | （可选）通过标准输入输出提供 MCP 协议服务 |

## 安装

```bash
# 从源码安装
cd ponytail
pip install -e .

# 带 MCP 服务器支持
pip install -e ".[mcp]"
```

## 使用方式

### 命令行

```bash
# 查看默认模式的指令
ponytail

# 查看指定模式的指令
ponytail lite        # 温和模式
ponytail full        # 完整模式（默认）
ponytail ultra       # 激进模式

# 列出可用技能
ponytail --list

# 查看配置信息
ponytail --config

# 设置默认模式
ponytail --set lite
ponytail --set full
ponytail --set ultra
ponytail --set off   # 关闭

# 查看版本
ponytail --version
```

### Python API

```python
from ponytail import (
    resolve_mode,           # 解析模式字符串
    get_instructions,       # 获取指令内容
    list_skills,            # 列出所有技能
    get_skill_content,      # 读取技能内容
    get_default_mode,       # 获取默认模式
    normalize_mode,         # 规范化模式名
)

# 获取指令
instructions = get_instructions("ultra")
print(instructions)

# 列出技能
for skill in list_skills():
    content = get_skill_content(skill)
    print(f"{skill}: {len(content)} 字符")

# 解析模式
mode = resolve_mode("lite")      # → "lite"
mode = resolve_mode("unknown")   # → "full"（回退到默认）
mode = resolve_mode("off")       # → "full"（off 不提供指令）
```

### MCP 服务器（高级用法）

```bash
# 需要先安装 mcp 依赖
pip install "ponytail[mcp]"

# 运行 MCP 服务器
python -m ponytail.mcp_server
```

## 模式说明

| 模式 | 触发方式 | 行为 |
|------|----------|------|
| **Lite（温和）** | `ponytail lite` | 按要求构建，但在一行内指出更懒的替代方案，让用户选择 |
| **Full（完整）** | `ponytail`（默认） | 强制执行阶梯规则：YAGNI → 标准库 → 原生 → 一行 → 最少代码 |
| **Ultra（激进）** | `ponytail ultra` | YAGNI 极端版。先删后加。只写一行并质疑其他需求 |

### 示例："给这些 API 响应加个缓存"

- **lite**: "已添加缓存。提示：`functools.lru_cache` 一行就能搞定，不需要自己维护缓存类。"
- **full**: "在 fetch 函数上加 `@lru_cache(maxsize=1000)`。跳过了自定义缓存类，等 lru_cache 确实不够用时再加。"
- **ultra**: "在性能分析器说需要之前不加缓存。等需要时：`@lru_cache`。手写的 TTL 缓存类就是个 bug 农场。"

## 技能列表

| 技能 | 用途 |
|------|------|
| **ponytail** | 懒人模式本身（lite/full/ultra） |
| **ponytail-review** | 审查当前代码变更中的过度工程化 |
| **ponytail-audit** | 审计整个仓库的过度工程化 |
| **ponytail-debt** | 收集代码中所有 `ponytail:` 注释到债务清单 |
| **ponytail-gain** | 展示基准测试中的性能提升数据 |
| **ponytail-help** | 快速参考卡片 |

## 配置

### 配置优先级

1. **环境变量**（最高优先级）：`PONYTAIL_DEFAULT_MODE`
2. **配置文件**：
   - Linux/macOS: `~/.config/ponytail/config.json`
   - Windows: `%APPDATA%\ponytail\config.json`
3. **默认值**：`full`

### 示例

```bash
# 环境变量方式
set PONYTAIL_DEFAULT_MODE=ultra    # Windows
export PONYTAIL_DEFAULT_MODE=ultra # Linux/macOS
```

```json
// 配置文件方式 (~/.config/ponytail/config.json)
{ "defaultMode": "lite" }
```

有效的模式值：`off`、`lite`、`full`、`ultra`、`review`

## 阶梯规则详解

阶梯是一种条件反射，不是研究项目。两个阶梯都成立 → 选更高的那个继续前进。第一个能用的懒方案就是正确的方案。

**但以下情况绝对不能偷懒：**
- 信任边界上的输入验证
- 防止数据丢失的错误处理
- 安全措施
- 无障碍访问基础
- 用户明确要求保留的任何东西
- 真实硬件的校准（平台永远不会是理想规格）

**懒代码必须带检查**：非平凡逻辑（分支、循环、解析器、涉及金钱/安全的路径）必须留下一个可运行的检查——基于 `assert` 的 `demo()`/`__main__` 自检或一个小的 `test_*.py` 文件。不要测试框架，不要 fixture，不要为每个函数建测试套件。一行就能搞定的代码不需要测试，YAGNI 也适用于测试本身。

## 文件结构

```
ponytail/
├── pyproject.toml              # Python 包配置
├── LICENSE                     # MIT 许可证
├── README.md                   # 英文文档
├── README.zh.md                # 中文文档（就是本文件）
├── AGENTS.md                   # AI 助手指令（各平台通用）
├── src/ponytail/               # Python 源码
│   ├── __init__.py             # 包入口
│   ├── __main__.py             # python -m ponytail
│   ├── cli.py                  # 命令行入口
│   ├── config.py               # 配置解析
│   ├── instructions.py         # 指令生成
│   ├── skills.py               # 技能管理
│   └── mcp_server.py           # MCP 服务器（可选）
├── skills/                     # 技能定义（6 个 SKILL.md）
└── commands/                   # 命令定义（6 个 TOML 文件）