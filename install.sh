#!/usr/bin/env bash
# 安装协作协议到本机 AI 工具（Cursor / DSH 通用）
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SKILL_DIR="${HOME}/.cursor/skills/working-protocol"
RULE_DIR="${HOME}/.cursor/rules"

mkdir -p "$SKILL_DIR" "$RULE_DIR"

cp "$HERE/SKILL.md" "$SKILL_DIR/SKILL.md"
cp "$HERE/rules/boss-protocol.mdc" "$RULE_DIR/boss-protocol.mdc"
mkdir -p "$SKILL_DIR/scripts"
cp "$HERE/scripts/protocol_lint.py" "$SKILL_DIR/scripts/protocol_lint.py"
chmod +x "$SKILL_DIR/scripts/protocol_lint.py"

echo "已安装："
echo "  技能: $SKILL_DIR/SKILL.md"
echo "  规则: $RULE_DIR/boss-protocol.mdc（alwaysApply）"
echo "  检查: $SKILL_DIR/scripts/protocol_lint.py"
echo
echo "自检："
python3 "$SKILL_DIR/scripts/protocol_lint.py" "$SKILL_DIR/SKILL.md" || true
