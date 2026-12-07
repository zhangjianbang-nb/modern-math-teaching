#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Apply literal factual corrections to generated chunks/bodies/meta.json.

Reads content/corrections.json and rewrites every matching file under
content/out/papers. Also replaces the Hironaka comparison table with a
corrected version (Zariski 1944 / Abhyankar 1957 / Hironaka 1964), because
the original table wrongly credited Walker (1959) with a 3-dimensional
global resolution.
"""
import glob
import json
import os
import re

RUN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(RUN, "content", "out", "papers")
CORR = os.path.join(RUN, "content", "corrections.json")

HIRONAKA_BLOCK = r'''<p>Hironaka 的工作并非凭空出现，而是在 Zariski、Abhyankar、Walker 等人的前序成果之上发展而来。下表逐项比较了 Hironaka 与前序工作在关键维度上的差异：</p>

<div class="table-wrap">
<table>
<thead>
<tr>
<th>比较维度</th>
<th>Zariski (1944)</th>
<th>Abhyankar (1957)</th>
<th>Hironaka (1964)</th>
</tr>
</thead>
<tbody>
<tr>
<td>覆盖维数</td>
<td>$d \leq 3$（曲面与三维，char 0）</td>
<td>$d = 2$（曲面，任意特征）</td>
<td>任意 $d \geq 1$（char 0）</td>
</tr>
<tr>
<td>域的特征</td>
<td>$\operatorname{char}(k) = 0$</td>
<td>任意特征（局部）</td>
<td>$\operatorname{char}(k) = 0$</td>
</tr>
<tr>
<td>消解类型</td>
<td>全局消解（$\leq 3$ 维）</td>
<td>局部 uniformization（曲面）</td>
<td>局部与全局均覆盖</td>
</tr>
<tr>
<td>核心工具</td>
<td>二次变换迭代、正规化</td>
<td>局部坐标爆破</td>
<td>特征多面体 + 许可中心 + 维数归纳</td>
</tr>
<tr>
<td>归纳机制</td>
<td>低维直接处理</td>
<td>部分归纳</td>
<td>严格的维数归纳，以上包络技术控制终止</td>
</tr>
<tr>
<td>奇点复杂度度量</td>
<td>重数（multiplicity）</td>
<td>Hilbert–Samuel 函数</td>
<td>特征多面体（组合不变量）</td>
</tr>
<tr>
<td>爆破中心选择</td>
<td>逐点或逐曲线</td>
<td>局部坐标轴</td>
<td>许可中心（系统刻画存在性条件）</td>
</tr>
<tr>
<td>终止性保证</td>
<td>低维直接验证</td>
<td>有限步（曲面）</td>
<td>良序原理保证（任意维数）</td>
</tr>
<tr>
<td>证明规模</td>
<td>数十页</td>
<td>约 50 页</td>
<td>近 200 页</td>
</tr>
</tbody>
</table>
</div>

<p>从上表可以清晰地看出几个关键差异。首先，在覆盖维数上，Zariski 在特征零下解决了维数 $\leq 3$ 的全局消解，Abhyankar 在正特征下处理了曲面的局部 uniformization；Hironaka 首次在特征零下把全局消解推广到任意维数，这是质的飞跃。其次，在归纳机制上，前序工作在低维情形下可以依靠直接计算或特殊论证，但当维数升高时，这些方法完全失效——高维奇点的结构复杂性使得“逐个处理”不再可行。Hironaka 引入的特征多面体与上包络技术，正是为了在任意维数下建立统一的归纳控制。第三，在爆破中心的选择上，前序工作缺乏系统性的选择准则，而 Hironaka 的“许可中心”理论首次给出了一个可操作的、保证不恶化奇点的爆破目标刻画。</p>'''


def apply_literals(path, items):
    with open(path, encoding="utf-8") as f:
        text = f.read()
    old = text
    for it in items:
        if it["scope"] and it["scope"] not in path:
            continue
        text = text.replace(it["from"], it["to"])
    if text != old:
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)
        return sum(1 for it in items if it["from"] in old and (not it["scope"] or it["scope"] in path))
    return 0


def fix_hironaka(path):
    with open(path, encoding="utf-8") as f:
        text = f.read()
    pat = re.compile(
        r'<p>Hironaka 的工作并非凭空出现[\s\S]*?</p>\s*'
        r'<div class="table-wrap">[\s\S]*?</div>\s*'
        r'<p>从上表[\s\S]*?</p>')
    new, n = pat.subn(lambda m: HIRONAKA_BLOCK, text, count=1)
    if n:
        with open(path, "w", encoding="utf-8") as f:
            f.write(new)
    return n


def main():
    items = json.load(open(CORR, encoding="utf-8"))["corrections"]
    files = sorted(glob.glob(os.path.join(OUT, "**", "*.html"), recursive=True)
                   + glob.glob(os.path.join(OUT, "**", "meta.json"), recursive=True))
    changed = 0
    for p in files:
        changed += apply_literals(p, items)
    print("literal replacements applied to", changed, "occurrences")

    hit = 0
    for p in (os.path.join(OUT, "paper-hironaka-1964", "chunks", "s05.html"),
              os.path.join(OUT, "paper-hironaka-1964", "body2.html")):
        if os.path.exists(p):
            hit += fix_hironaka(p)
    print("hironaka tables replaced:", hit)

    # report leftovers of the most dangerous strings
    for needle in ("高桥启介", "高橋", "Armstrong", "Hubble 零点", "1998 年 Fields",
                   "导出环", "典型流形", "Walker (1959)"):
        left = []
        for p in files:
            with open(p, encoding="utf-8") as f:
                if needle in f.read():
                    left.append(os.path.relpath(p, OUT))
        if left:
            print("LEFT", needle, "->", left[:6])


if __name__ == "__main__":
    main()
