# 论文写作与修改约定

> 使用说明（给作者，不删也可）：把本文件复制到论文仓库根目录，命名为 `AGENTS.md`。
> 表格里的示例（模型名、指标、单位、术语）**必须换成你这篇论文实际使用的内容**，再交给 AI。
> 全局流程见 `paper-revision` Skill；这里只放"只对这篇论文生效"的约定。

## 0. 项目速查

| 项 | 值 |
|---|---|
| 论文代号 / 短名 | `<paper-short-name>` |
| 主 `.tex` 文件 | `main.tex` |
| 编译入口 | `latexmk -pdf -synctex=1 -interaction=nonstopmode -halt-on-error main.tex` |
| 模板 / 会议或期刊 | `<模板名，如 IEEEtran / acmart / neurips_2026>` |
| 实验脚本 / 数据目录 | `<如 experiments/、results/>` |
| 本地 PDF 阅读器 | `<macOS: Skim / Windows: SumatraPDF / Linux: zathura>` |

## 1. 正式术语表（示例，按本文替换）

| 概念 | 正文统一写法 | 禁用旧写法 / 黑话 | 说明 |
|---|---|---|---|
| 实验测量过程 | measurement | test run / runtime | 指代测试与性能评测过程 |
| 缓存命中率 | cache hit rate | hit ratio | 命中请求数除以总请求数 |
| 百分点绝对差 | percentage points | pp | 后值减前值的绝对差 |
| 对照基线 | Baseline-A | cfg_v2_final | 禁止直接写代码或配置变量名 |
| `<你的核心系统名>` | `<统一写法>` | `<旧名 / 内部代号>` | `<一句话定义>` |

> 维护规则：作者在正文里手工统一了新叫法后，AI 先跑 `git diff` 识别出来，经作者确认再
> 追加到本表；禁止 AI 自行新增缩写或同义替换。

## 2. 英文学术表达硬规矩

- 每段首句直接给出问题、目标或核心发现；每句话只保留一个语法主语。
- 禁用强语气强制词（反例：`must`），改用 `should`、`needs to` 或直接陈述机制。
- 图表编号自然融入句子成分（如 `Fig.~\ref{...} shows`、`in Table~\ref{...}`），
  禁止放在圆括号 `(...)` 中作附带引用。
- 实验测量过程统一用 `measurement` / `measurements`；百分点绝对差完整写成
  `percentage points`（不用 `pp` 缩写），避免与相对百分比混淆。
- 少用冒号、破折号与空泛强调语；不为凑短句而删掉关键实验条件。
- 不确定的因果与推广一律写回实测范围：实验只测了 A，就不能声称 B 也随之改善。

## 3. 过稿与排版规范

- 动笔前先跑 `git diff -- '*.tex'` 同步作者手工改动；已确认黑字默认锁定，无语法或事实
  错误禁止改动。
- 源码正文一行一句，段内句间使用单独一行 `%` 分隔，自然段之间留空行。
- 新增与改写句一律包 `\red{...}`（定义见 `main.tex` 导言区，需要 `\usepackage{xcolor}`）。
- 严禁把 `\red{...}` 嵌套在 `\ul{...}` 或 `\ithead{...}` 内部。
- 严禁在 `\caption` 后添加 `\vspace`。
- 默认编译命令：
  `latexmk -pdf -synctex=1 -interaction=nonstopmode -halt-on-error main.tex`

## 4. 审校阶段开关

- 审校：保留导言区 `\newcommand{\draftmode}{}`，新增/改写句以红字呈现。
- 预览终稿：临时注释 `\draftmode` 那一行，全篇立刻变纯黑，先看整体排版。
- 正式验收：逐句确认后，**彻底删掉**源码里的 `\red{...}` 包装（连同遗留的空花括号 `{}`），
  不能只靠注释 `\draftmode` 交稿。

## 5. 示范：一行一句 + 句间独立 `%`

```latex
The measurement used a fixed request trace.
%
Table~\ref{tab:cache} reports the cache hit rate for each policy.
%
\red{The new policy improved the cache hit rate by 5 percentage points.}
```
