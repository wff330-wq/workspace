#!/bin/bash
# 統計小說章節字數

cd /root/.openclaw/workspace/ceo_novel

echo "=== 《暗夜帝王》章節字數統計 ==="
echo ""

total=0
for f in chapter_*.txt; do
    chars=$(wc -c < "$f")
    echo "$f: $chars 字"
    total=$((total + chars))
done

echo ""
echo "總字數: $total"
