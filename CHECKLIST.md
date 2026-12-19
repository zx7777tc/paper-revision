# 终稿人工验收清单

终稿编译出最终 PDF 后，按本表逐项打勾；任何一项不过，不交稿。

## 1. 文献核验（`hallucinator-cli`）

```bash
# 先试运行：确认 PDF 参考文献提取总数与论文实际条数一致
hallucinator-cli check --dry-run main.pdf

# 联网全量核验：详细结果输出到文本
hallucinator-cli check -o references.txt main.pdf

# 若 PDF 分栏导致个别条目提取异常，直接对 .bbl 复查
hallucinator-cli check main.bbl
```

> 未安装时先装（Python 包方式或作者提供的二进制），装完先跑 `--dry-run` 确认能提取出
> 完整条数；工具无法联网或有条目无法访问时，在表中标注"无法访问"，**不要**让 AI 凭记忆
> 补字段。

| 检查项 | 人工验收标准 | 结论（通过 / 不通过 / 待查） |
|---|---|---|
| 文献提取数 | 提取总条数与论文实际参考文献数量一致，无漏提 |  |
| Verified | 数据库命中且已人工核对：原论文结论确实支撑正文此处论断 |  |
| Not Found | 核对标题、作者与 DOI，排除提取乱码、期刊更名或真实性存疑条目 |  |
| Author Mismatch | 对照正式出版页核实一作及合著者姓名拼写与顺序 |  |
| Retracted | 若标记撤稿或更正，立刻回查官方公告并决定移除或改写 |  |

## 2. 红字与排版自查

```bash
# 1) 检查是否还有遗留的 \red{...} 包装（交付版应为空）
grep -rn --include='*.tex' -F '\red{' .

# 2) 检查是否有空花括号（删除 \red{...} 包装时容易留下）
grep -rn --include='*.tex' -E '\{\s*\}' .

# 3) 检查未解析引用
grep -n '??' main.log || true
```

- [ ] 全篇无遗留 `\red{...}`（或 `\red` 已彻底删除包装，不是只注释 `\draftmode`）
- [ ] 无 `??` 缺失引用；编译日志无 `undefined references` / `Citation ... undefined`
- [ ] 无 1–3 词段末寡行；无表格溢出、浮动体跑页、图表编号断行
- [ ] 已确认黑字与 `git diff` 一致，没有被 AI 顺带改写
- [ ] 术语、指标写法与 `AGENTS.md` 术语表一致（抽查 `must`、`pp`、圆括号引用图表）

## 3. 交稿前的最后一问

> 我能不能解释清楚里面的每一句话、每一个数字，以及为什么要引用这篇文献？
