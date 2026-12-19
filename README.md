# paper-revision

本地 LaTeX 论文写作工作流：**先审逻辑 → 红字标改 → git diff 逐句过稿 → 编译跳页 → 终稿核验文献**。

跨论文通用的步骤收在 `SKILL.md`（全局 Skill），每篇论文自己的术语、指标与模板禁忌收在
论文仓库根目录的 `AGENTS.md`。两份文件分层，换论文只换 `AGENTS.md`。

## 目录结构

```
paper-revision/
├── SKILL.md                    # 全局 Skill 本体（装到 ~/.agents/skills/paper-revision/）
├── CHECKLIST.md                # 终稿人工验收表 + hallucinator-cli 命令
├── templates/
│   └── AGENTS.md               # 单篇论文护栏模板（复制到论文仓库根目录后替换示例）
├── scripts/
│   ├── doctor.py               # 环境与仓库自检（跨平台，仅标准库）
│   ├── build_sync.ps1          # Windows：latexmk 编译 + SumatraPDF 跳页
│   └── build_sync.sh           # macOS：latexmk + Skim 跳页（Linux 用 zathura）
└── examples/
    └── demo-paper/             # 最小可编译示例：\draftmode + \red + 一行一句
        ├── AGENTS.md
        ├── main.tex
        └── sections/evaluation.tex
```

## 1. 安装全局 Skill

任选其一（两份都装也可以）：

```bash
# Codex / Antigravity 等读取的通用目录
mkdir -p ~/.agents/skills/paper-revision && cp SKILL.md ~/.agents/skills/paper-revision/SKILL.md

# 或者在 WorkBuddy 里也用：~/.workbuddy/skills/paper-revision/SKILL.md
```

```powershell
# Windows PowerShell 等价写法
New-Item -ItemType Directory -Force "$HOME\.agents\skills\paper-revision" | Out-Null
Copy-Item .\SKILL.md "$HOME\.agents\skills\paper-revision\SKILL.md" -Force
```

## 2. 用在自己的论文仓库

```bash
# a. 复制护栏模板并替换示例术语（关键一步：把示例表格换成你论文的真实术语/指标/单位）
cp templates/AGENTS.md ../my-paper/AGENTS.md

# b. 自检：git、主 .tex、xcolor / \red 宏、AGENTS.md、反例扫描、工具链
python scripts/doctor.py --paper-dir ../my-paper

# c. 在论文仓库里提交一次基线，后续 git diff 才有意义
cd ../my-paper && git init && git add -A && git commit -m "baseline before AI revision"
```

然后对 AI 说：

```text
请使用 paper-revision 检查 Evaluation 第一节。
先通过 git diff 同步我刚才的手工修改，再对照实验数据核对这一节。
保留已确认的黑字句子，只修改证据不足、术语不统一或表达不够直接的地方，并用 \red{} 标出你的新增或改写。
改完后重新编译，只检查受影响的 PDF 页面。
```

## 3. 先跑通 demo

```bash
python scripts/doctor.py                      # 默认检查 examples/demo-paper
bash scripts/build_sync.sh -s sections/evaluation.tex -l 12          # macOS / Linux
powershell -ExecutionPolicy Bypass -File scripts/build_sync.ps1 -Source sections/evaluation.tex -Line 12   # Windows
```

- `doctor.py` 会告诉你缺什么；全绿后再跑 build_sync。
- 改一句 demo 里的正文，红字会直接出现在编译出的 PDF 里；把 `main.tex` 里的
  `\newcommand{\draftmode}{}` 注释掉再编译，全篇立刻变纯黑。
- 要验证 git 过稿，先复制一份 demo 出来用（`cp -r examples/demo-paper ../my-paper`），
  不要在仓库里直接改示例，否则 `git diff` 会混入示例改动。

## 4. 环境要求

| 组件 | 说明 |
|---|---|
| TeX 发行版（含 `latexmk`） | 论文编译必需。Windows 推荐 TeX Live（自带 latexmk + perl）；MiKTeX 需另装 latexmk 包。C 盘紧张时可把 TeX Live 装到其他盘（自定义安装路径）。 |
| PDF 阅读器 | Windows：SumatraPDF（`winget install --id SumatraPDF.SumatraPDF`，支持 SyncTeX 跳页）；macOS：Skim；Linux：zathura。 |
| git | 红字过稿依赖 `git diff --word-diff=plain`。 |
| `hallucinator-cli` | 终稿核验参考文献用，非必须但交付前应装（用法见 `CHECKLIST.md`）。 |

## 5. 说明

- `\red` 宏需要导言区有 `\usepackage{xcolor}`；若主文件已定义同名命令，先重命名再注入。
- 模板用 `\ifdefined\draftmode`，pdfLaTeX / XeLaTeX / LuaLaTeX 均可用。
- `build_sync.*` 的 `-Source` 是相对主 `.tex` 所在目录的路径；SyncTeX 记录的是编译时的路径，
  两者要一致，跳页才能命中。
- 本仓库的流程改写自 Echo文和 EP.18《本地 LaTeX 写论文：我的写作"焚决"》，仅作个人写作
  工作流使用，不要二次分发付费内容。
