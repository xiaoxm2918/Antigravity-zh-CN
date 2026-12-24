# Antigravity-zh-CN

[![Platform](https://img.shields.io/badge/Platform-Windows%20x64-0078D6?logo=windows)](https://github.com)
[![Antigravity](https://img.shields.io/badge/Antigravity-2.36.0%20~%202.43.1-4285F4)](https://github.com)
[![Python](https://img.shields.io/badge/Python-3.9%2B-3776AB?logo=python)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](./third-party/LICENSE)

适用于 **Windows 独立桌面版 Google Antigravity** 的离线简体中文汉化包与管理工具。

本工具在不修改核心二进制文件的前提下，通过校验 `app.asar` 指纹、注入前端运行时翻译脚本与精确替换原生菜单文案，实现对主界面、**完整一级/二级设置界面、下拉选项、弹出菜单、弹窗对话框及原生托盘/右键菜单**的简体中文汉化，并支持一键备份与无损还原。

---

## 核心特性

- **离线运行、零外部依赖**：仅需 Python 3.9+（标准库实现，无需安装任何第三方依赖包），词库、兼容指纹与脚本全部内置。
- **全面覆盖界面与二级设置**：
  - 内置 **6,189 条** 词库（社区基础词库 + 本项目针对 2.36～2.43 的补充词库）。
  - 覆盖主界面、侧边栏、一级与二级设置页面、下拉选择框与弹出选项、模态框/对话框、右键菜单、托盘菜单、Tooltip 提示、插件/自动化/权限/快捷键等子界面。
- **严防误译**：内置严格的 `privateContent` 保护区域，自动跳过对话消息、代码编辑器、终端、文件名、项目名、分支名、模型名、SSH 主机名、环境变量值与用户输入框内容。
- **安全校验与无损还原**：
  - 每次安装前核对 `Antigravity.exe` 版本、`app.asar` 模块 SHA-256 及前端资源指纹，版本或结构不匹配时拒绝写入。
  - 自动在 `%LOCALAPPDATA%\Antigravity-zh-CN\backups` 保存安装前的原始 `app.asar` 与校验回执，支持随时一键无损还原。
  - 采用同目录临时文件 + `fsync` + 原子替换，不创建后台服务或定时任务。
- **支持个人自定义词库**：通过 `custom.json` 覆盖或新增任意译文，优先级最高，升级汉化包时可直接保留。

---

## 支持版本

| 平台 | Antigravity 版本 | 状态 |
| --- | --- | --- |
| Windows x64 | `2.36.0` | 已验证 |
| Windows x64 | `2.37.0` | 已验证 |
| Windows x64 | `2.38.0` | 已验证 |
| Windows x64 | `2.39.0` | 已验证 |
| Windows x64 | `2.40.0` | 已验证 |
| Windows x64 | `2.41.1` | 已验证 |
| Windows x64 | `2.41.3` | 已验证 |
| Windows x64 | `2.42.0` | 已验证 |
| Windows x64 | `2.43.0` | 已验证 |
| Windows x64 | `2.43.1` | 已验证 |

> 说明：工具通过 `compatibility.json` 校验版本及文件指纹。如官方发布新版本且模块指纹变化，安装器会自动跳过写入以保护应用正常启动。

---

## 快速开始

### 环境要求

- Windows 10 / 11 (x64)
- 已安装 **Google Antigravity** 桌面版
- **Python 3.9+**（并已安装 Windows Python 启动器 `py`）

### 安装汉化

1. 下载并完整解压本仓库到本地目录（请保留该目录）。
2. 从系统托盘**完全退出 Antigravity**。
3. 双击运行 **`汉化管理.cmd`**，输入 **`1`** 并回车安装汉化。
4. 安装完成后，直接通过原有的 Antigravity 快捷方式启动即可使用中文界面。

### 自动检查更新并启动（可选）

如果希望每次启动时顺便检查官方更新是否覆盖了汉化，可以直接双击 **`启动中文版.cmd`**（也可为它创建桌面快捷方式）：
- 若官方小版本更新覆盖了汉化且兼容，会自动补装汉化并启动；
- 若遇到新版结构不兼容，会自动跳过汉化并正常打开官方新版应用。

### 一键还原英文原版

1. 从系统托盘完全退出 Antigravity。
2. 双击运行 **`汉化管理.cmd`**，输入 **`3`** 并回车即可还原为安装前的同版本原始 `app.asar`。

---

## 目录结构

```text
Antigravity-zh-CN/
├── 汉化管理.cmd          # 交互式管理菜单（安装 / 状态检查 / 还原）
├── 启动中文版.cmd        # 自动检测补装汉化并启动 Antigravity
├── manage.py             # 核心安装器（ASAR 读写、指纹校验、备份还原）
├── ui.js                 # 注入 preload 的前端 DOM 翻译脚本与安全边界规则
├── dictionary.json       # 社区基础简体中文词库（5,282 条）
├── supplement.json       # 本项目补充词库（覆盖设置项、选项、二级界面等）
├── custom.json           # 用户自定义词库（优先级最高，可按需编辑）
├── native.json           # Electron 原生菜单、托盘、弹窗、WSL/SSH 提示精确替换规则
├── compatibility.json    # 已验证版本的模块与前端资源 SHA-256 指纹配置
├── 使用说明.md           # 离线压缩包附带的简明中文使用说明
└── third-party/          # 上游社区词库来源说明与 MIT 许可证
```

---

## 自定义译文

如需修改或补充某些界面译文，可用 UTF-8 编码编辑根目录下的 `custom.json`，左侧填写界面完整英文，右侧填写目标中文：

```json
{
  "New Conversation": "新建会话",
  "Open Folder": "打开文件夹"
}
```

保存后退出 Antigravity，再次运行 `汉化管理.cmd` 并按 `1` 重新应用即可生效。词库生效优先级为：

`custom.json` > `supplement.json` > `dictionary.json`

---

## 命令行用法

除了双击 `.cmd` 脚本，也可以直接使用命令行操作：

```powershell
# 只读检查当前版本、词库状态与兼容性
py -3 -B manage.py status

# 安装或更新汉化（需先退出 Antigravity）
py -3 -B manage.py install

# 还原当前版本原始资源（需先退出 Antigravity）
py -3 -B manage.py restore

# 提取当前安装版本的模块与前端资源 SHA-256 指纹（用于适配新版）
py -3 -B manage.py inspect

# 对应用副本进行隔离测试（不影响正式安装）
py -3 -B manage.py status --app-dir "D:\path\to\app-copy" --state-dir "D:\path\to\test-backups"
```

---

## 官方更新与版本适配

- **更新后恢复成英文**：运行 `启动中文版.cmd`，或在 `汉化管理.cmd` 中按 `2` 查看兼容状态；兼容时按 `1` 重新安装。
- **提示模块或界面已变化**：说明官方新版修改了受检模块。请先照常使用英文新版，等待维护更新，或按以下步骤自行适配：
  1. 运行 `py -3 -B manage.py inspect` 获取新版指纹；
  2. 核对 `native.json` 中的原生文本及 `ui.js` 的 DOM 选择器是否仍匹配；
  3. 在应用副本上验证安装、启动、界面显示与无损还原；
  4. 将核验通过的指纹配置加入 `compatibility.json`。

---

## 致谢与许可

- 基础词库 `dictionary.json` 提取自社区开源项目 [Antigravity-Chinese-Localization](https://github.com/antigravity-cn-community/Antigravity-Chinese-Localization)（`v2.36.0`），采用 **MIT License**，详见 [third-party/SOURCE.md](./third-party/SOURCE.md) 与 [third-party/LICENSE](./third-party/LICENSE)。
- 本项目仅作离线本地化学习与交流使用，不包含任何 Antigravity 官方二进制或受版权保护的程序文件。
