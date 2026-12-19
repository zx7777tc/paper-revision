# 论文写作与修改约定

> 这是 `examples/demo-paper` 的**已填好示例**，用来跑通 doctor 与红字过稿流程。
> 真实论文请从仓库 `templates/AGENTS.md` 复制，替换成自己的术语与编译入口。

## 0. 项目速查

| 项 | 值 |
|---|---|
| 论文代号 / 短名 | cache-policy-demo |
| 主 `.tex` 文件 | `main.tex` |
| 编译入口 | `latexmk -pdf -synctex=1 -interaction=nonstopmode -halt-on-error main.tex` |
| 模板 / 会议或期刊 | `article`（示例） |
| 实验脚本 / 数据目录 | 本 demo 无 |
| 本地 PDF 阅读器 | macOS: Skim / Windows: SumatraPDF |

## 1. 正式术语表（示例，按本文替换）

| 概念 | 正文统一写法 | 禁用旧写法 / 黑话 | 说明 |
|---|---|---|---|
| 实验测量过程 | measurement | test run / runtime | 指代测试与性能评测过程 |
| 缓存命中率 | cache hit rate | hit ratio | 命中请求数除以总请求数 |
| 百分点绝对差 | percentage points | pp | 后值减前值的绝对差 |
| 对照基线 | Baseline-A | cfg_v2_final | 禁止直接写代码或配置变量名 |
| 对照策略 | the proposed policy | our method / Ours | 指本文提出的缓存替换策略 |

## 2. 英文学术表达硬规矩

- 每段首句直接给出问题、目标或核心发现；每句话只保留一个语法主语。
- 禁用强语气强制词（反例：`must`），改用 `should`、`needs to` 或直接陈述机制。
- 图表编号自然融入句子成分（如 `Fig.~\ref{...} shows`、`in Table~\ref{...}`），
  禁止放在圆括号 `(...)` 中作附带引用。
- 实验测量过程统一用 `measurement` / `measurements`；百分点绝对差完整写成
  `percentage points`（不用 `pp` 缩写），避免与相对百分比混淆。
- 少用冒号、破折号与空泛强调语；不为凑短句而删掉关键实验条件。
- 实验只测了命中率，就不能据此声称时延也降低。

## 3. 过稿与排版规范

- 动笔前先跑 `git diff -- '*.tex'` 同步作者手工改动；已确认黑字默认锁定，无语法或事实
  错误禁止改动。
- 源码正文一行一句，段内句间使用单独一行 `%` 分隔，自然段之间留空行。
- 新增与改写句一律包 `\red{...}`（定义见 `main.tex` 导言区）。
- 严禁把 `\red{...}` 嵌套在 `\ul{...}` 或 `\ithead{...}` 内部。
- 严禁在 `\caption` 后添加 `\vspace`。
- 默认编译命令：
  `latexmk -pdf -synctex=1 -interaction=nonstopmode -halt-on-error main.tex`

## 4. 审校阶段开关

- 审校：保留导言区 `\newcommand{\draftmode}{}`。
- 预览终稿：临时注释 `\draftmode` 那一行，全篇变纯黑看整体排版。
- 正式验收：彻底删除源码里的 `\red{...}` 包装与遗留空花括号 `{}`。

## 5. 示范：一行一句 + 句间独立 `%`

```latex
The measurement used a fixed request trace.
%
Table~\ref{tab:cache} reports the cache hit rate for each policy.
%
\red{The new policy improved the cache hit rate by 5 percentage points.}
```
