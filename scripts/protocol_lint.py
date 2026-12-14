#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""protocol_lint.py —— 把「协作协议」里能被机器拦的部分变成检查。

用法：
    python3 scripts/protocol_lint.py 文件...            # 检查一个或多个文本/markdown
    python3 scripts/protocol_lint.py --json 文件...     # 机器可读输出
    cat 稿子.md | python3 scripts/protocol_lint.py -    # 从标准输入读

三条检查（对应协议 §0 §4 §8）：
  1. 空词：交付稿里不该出现的行话（赋能/抓手/组合拳…）
  2. 证据：说"做完了"就必须带证据标记（实测/运行输出/截图/录屏/对比/未验证/核：）
  3. 一次一问：结尾同时抛出多个问句 → 违反「一次只问一个问题」

退出码：0 = 通过；1 = 有错误（空词 or 缺证据）；2 = 用法错误。
"""
from __future__ import annotations

import argparse
import json
import re
import sys

# 1) 空词：纯装饰、无信息量的行话。注意「闭环 / 链路」在运营语境里是实义词，不列入。
EMPTY_WORDS = [
    "赋能", "抓手", "组合拳", "护城河", "顶层设计", "颗粒度",
    "降本增效", "数智化", "生态位", "拉通对齐", "形成合力", "价值闭环传导",
]

# 2) 证据标记：任一命中即视为给了实证（或明确声明未验证）。
EVIDENCE_MARKERS = [
    "实测", "运行输出", "运行结果", "跑通", "截图", "录屏", "对比数据",
    "未验证", "核：", "日志", "exit code", "退出码", "复现步骤",
]

# 3) 「一次一问」：只看最后几行（结论/下一步区）。
TAIL_LINES = 8
QUESTION_RE = re.compile(r"[?？]")

MAX_LINES = 150


def check_text(name: str, text: str) -> dict:
    errors: list[str] = []
    warnings: list[str] = []
    lines = text.splitlines()

    for word in EMPTY_WORDS:
        if word in text:
            errors.append(f"空词「{word}」出现 {text.count(word)} 次 —— 换成具体动作或删掉")

    if not any(marker in text for marker in EVIDENCE_MARKERS):
        errors.append("没有任何证据标记（实测/运行输出/截图/录屏/对比/未验证）—— 说完成必须带证据")

    tail = "\n".join(lines[-TAIL_LINES:]) if lines else ""
    questions = len(QUESTION_RE.findall(tail))
    if questions > 1:
        warnings.append(f"结尾有 {questions} 个问句 —— 协议要求一次只问一个问题")

    if len(lines) > MAX_LINES:
        warnings.append(f"{len(lines)} 行 —— 超过 {MAX_LINES} 行，考虑拆成结论+证据+附录")

    return {"file": name, "lines": len(lines), "errors": errors, "warnings": warnings}


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description="协作协议机器检查")
    parser.add_argument("files", nargs="+", help="要检查的文件；`-` 表示标准输入")
    parser.add_argument("--json", action="store_true", help="输出 JSON")
    args = parser.parse_args(argv)

    reports = []
    for path in args.files:
        if path == "-":
            reports.append(check_text("<stdin>", sys.stdin.read()))
        else:
            try:
                with open(path, encoding="utf-8") as handle:
                    reports.append(check_text(path, handle.read()))
            except OSError as exc:
                print(f"读取失败 {path}: {exc}", file=sys.stderr)
                return 2

    failed = any(report["errors"] for report in reports)

    if args.json:
        print(json.dumps({"ok": not failed, "reports": reports}, ensure_ascii=False, indent=2))
        return 1 if failed else 0

    for report in reports:
        status = "FAIL" if report["errors"] else ("WARN" if report["warnings"] else "PASS")
        print(f"[{status}] {report['file']}（{report['lines']} 行）")
        for item in report["errors"]:
            print(f"  ✗ {item}")
        for item in report["warnings"]:
            print(f"  ! {item}")
    print(f"\n结果：{len(reports)} 个文件，{'有错误' if failed else '通过'}")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
