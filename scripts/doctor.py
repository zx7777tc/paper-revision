#!/usr/bin/env python3
"""paper-revision 环境与仓库自检（跨平台，只用标准库）。

用法:
    python scripts/doctor.py                       # 默认检查 examples/demo-paper
    python scripts/doctor.py --paper-dir ../my-paper

检查项：git 仓库、主 .tex、latexmk / TeX 引擎、xcolor 与 \\red 宏、AGENTS.md、
        红字嵌套与 caption 后 \\vspace 等反例、PDF 阅读器、hallucinator-cli。
退出码 0 = 全部通过（允许有 WARN）；1 = 存在 FAIL。
"""
from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
OK, WARN, FAIL = "OK", "WARN", "FAIL"
results: list[tuple[str, str, str, str]] = []  # (level, item, detail, hint)


def add(level: str, item: str, detail: str, hint: str = "") -> None:
    results.append((level, item, detail, hint))


def run(cmd: list[str], cwd: Path) -> tuple[int, str]:
    try:
        p = subprocess.run(cmd, cwd=str(cwd), capture_output=True, text=True, timeout=20)
        return p.returncode, (p.stdout + p.stderr).strip()
    except Exception as exc:  # noqa: BLE001
        return 1, str(exc)


def strip_tex_comments(text: str) -> str:
    out = []
    for line in text.splitlines():
        out.append(re.sub(r"(?<!\\)%.*$", "", line))
    return "\n".join(out)


def find_main_tex(paper_dir: Path) -> Path | None:
    main = paper_dir / "main.tex"
    if main.is_file():
        return main
    best: Path | None = None
    for tex in paper_dir.rglob("*.tex"):
        try:
            head = tex.read_text(encoding="utf-8", errors="ignore")[:4000]
        except OSError:
            continue
        if "\\documentclass" in head:
            if best is None or len(tex.parts) < len(best.parts):
                best = tex
    return best


def find_reader() -> tuple[str | None, str]:
    if sys.platform.startswith("win"):
        local = Path.home() / "AppData" / "Local"
        candidates = [
            Path(r"C:\Program Files\SumatraPDF\SumatraPDF.exe"),
            Path(r"C:\Program Files (x86)\SumatraPDF\SumatraPDF.exe"),
            local / "SumatraPDF" / "SumatraPDF.exe",
            local / "Programs" / "SumatraPDF" / "SumatraPDF.exe",
            local / "Microsoft" / "WinGet" / "Links" / "SumatraPDF.exe",
        ]
        for c in candidates:
            if c.is_file():
                return str(c), "SumatraPDF"
        exe = shutil.which("SumatraPDF.exe") or shutil.which("SumatraPDF")
        if exe:
            return exe, "SumatraPDF"
        return None, "winget install --id SumatraPDF.SumatraPDF"
    if sys.platform == "darwin":
        skim = Path("/Applications/Skim.app/Contents/SharedSupport/displayline")
        if skim.exists():
            return str(skim), "Skim"
        return None, "brew install --cask skim"
    zathura = shutil.which("zathura")
    if zathura:
        return zathura, "zathura"
    return None, "install zathura (or use Skim on macOS)"


def main() -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:  # noqa: BLE001
        pass

    parser = argparse.ArgumentParser(description="paper-revision preflight check")
    parser.add_argument("--paper-dir", default=str(REPO_ROOT / "examples" / "demo-paper"),
                        help="论文仓库根目录（默认 examples/demo-paper）")
    args = parser.parse_args()
    paper_dir = Path(args.paper_dir).expanduser().resolve()

    # 1) 目录与 git
    if not paper_dir.is_dir():
        print(f"[FAIL] paper dir not found: {paper_dir}")
        return 1
    git = shutil.which("git")
    if not git:
        add(WARN, "git", "git not found in PATH", "install Git for Windows / Xcode command line tools")
    else:
        code, out = run([git, "rev-parse", "--is-inside-work-tree"], paper_dir)
        if code == 0 and out.strip() == "true":
            add(OK, "git", f"tracked by a git repo: {paper_dir}")
        else:
            add(WARN, "git", "paper dir is NOT inside a git repo; git diff workflow unavailable",
                "run: git init && git add -A && git commit -m 'baseline'")

    # 2) 主 .tex
    main_tex = find_main_tex(paper_dir)
    if main_tex is None:
        add(FAIL, "main .tex", "no .tex file with \\documentclass found", "pass --paper-dir to the paper root")
        preamble = ""
        tex_files: list[Path] = []
    else:
        rel_main = main_tex.relative_to(paper_dir)
        add(OK, "main .tex", str(rel_main))
        text = main_tex.read_text(encoding="utf-8", errors="ignore")
        preamble = strip_tex_comments(text.split("\\begin{document}")[0])
        tex_files = sorted(paper_dir.rglob("*.tex"))

    # 3) 导言区：xcolor / draftmode / red
    if preamble:
        if re.search(r"\\usepackage(\[[^\]]*\])?\{[^}]*\b(xcolor|color)\b[^}]*\}", preamble):
            add(OK, "xcolor", "color package loaded in preamble")
        else:
            add(FAIL, "xcolor", "\\usepackage{xcolor} not found in preamble",
                "add \\usepackage{xcolor} to the preamble")
        if re.search(r"\\(newcommand|renewcommand|providecommand|def)\s*\{?\\draftmode\b", preamble):
            add(OK, "draftmode", "\\draftmode switch defined")
        else:
            add(WARN, "draftmode", "\\draftmode not defined",
                "add: \\newcommand{\\draftmode}{}")
        if re.search(r"\\(newcommand|renewcommand|providecommand|def)\s*\{?\\red\b", preamble):
            add(OK, "red macro", "\\red{...} defined")
        else:
            add(FAIL, "red macro", "\\red{...} not defined in preamble",
                "add: \\newcommand{\\red}[1]{\\ifdefined\\draftmode\\textcolor{red}{#1}\\else#1\\fi}")

    # 4) 反例扫描
    red_count = 0
    nested, cap_vspace = [], []
    for tex in tex_files:
        body = strip_tex_comments(tex.read_text(encoding="utf-8", errors="ignore"))
        red_count += len(re.findall(r"\\red\s*\{", body))
        if re.search(r"\\(ul|ithead|hl|uline)\s*\{[^{}]*\\red\b", body):
            nested.append(str(tex.relative_to(paper_dir)))
        if re.search(r"\\caption\s*(\[[^\]]*\])?\s*\{.*\}\s*\\vspace", body):
            cap_vspace.append(str(tex.relative_to(paper_dir)))
    add(OK if not nested else FAIL, "red nesting",
        f"no \\red inside \\ul/\\ithead ({red_count} \\red{{...}} in source)" if not nested
        else "found \\red nested in \\ul/\\ithead: " + ", ".join(nested),
        "keep the original command (e.g. \\ithead{...}) and review via git diff instead")
    add(OK if not cap_vspace else FAIL, "caption+vspace",
        "no \\vspace right after \\caption" if not cap_vspace else "found in: " + ", ".join(cap_vspace),
        "remove \\vspace after \\caption")

    # 5) AGENTS.md
    agents = paper_dir / "AGENTS.md"
    if not agents.is_file():
        add(FAIL, "AGENTS.md", "missing in paper dir", "copy templates/AGENTS.md to the paper root and fill it in")
    else:
        content = agents.read_text(encoding="utf-8", errors="ignore")
        placeholders = [p for p in ["paper-short-name", "你的核心系统名", "<模板名，如", "<如 experiments/"]
                        if p in content]
        if placeholders:
            add(WARN, "AGENTS.md", "template placeholders not replaced: " + ", ".join(placeholders),
                "replace the example terms with this paper's real terms before using the skill")
        else:
            add(OK, "AGENTS.md", "present in paper dir")

    # 6) TeX 工具链
    latexmk = shutil.which("latexmk")
    if latexmk:
        add(OK, "latexmk", latexmk)
    else:
        add(FAIL, "latexmk", "not found in PATH",
            "install TeX Live (recommended) or MiKTeX; reopen the terminal afterwards")
    engines = [e for e in ("pdflatex", "xelatex", "lualatex", "tectonic") if shutil.which(e)]
    add(OK if engines else FAIL, "TeX engine", ", ".join(engines) if engines else "no TeX engine in PATH",
        "install TeX Live or MiKTeX")

    # 7) PDF 阅读器 / hallucinator-cli
    reader, reader_hint = find_reader()
    add(OK if reader else WARN, "PDF reader", reader or "not found", reader_hint)
    hallucinator = shutil.which("hallucinator-cli")
    add(OK if hallucinator else WARN, "hallucinator-cli", hallucinator or "not found in PATH",
        "install it before final submission (see CHECKLIST.md)")

    # 输出
    label = {OK: "[ OK ]", WARN: "[WARN]", FAIL: "[FAIL]"}
    print(f"paper-revision doctor  |  paper dir: {paper_dir}")
    print("-" * 72)
    for level, item, detail, hint in results:
        print(f"{label[level]}  {item:<15} {detail}")
        if hint and level != OK:
            print(f"        {'':<15} -> {hint}")
    print("-" * 72)
    n_ok = sum(1 for r in results if r[0] == OK)
    n_warn = sum(1 for r in results if r[0] == WARN)
    n_fail = sum(1 for r in results if r[0] == FAIL)
    print(f"summary: {n_ok} ok, {n_warn} warn, {n_fail} fail")
    if n_fail:
        print("action : fix FAIL items above, then run doctor again.")
        return 1
    print("action : ready. Next -> python scripts/doctor.py --paper-dir <repo>  then run build_sync")
    return 0


if __name__ == "__main__":
    sys.exit(main())
