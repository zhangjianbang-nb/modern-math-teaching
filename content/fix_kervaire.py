#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Fix the dimension-doubling and attribution errors in paper-kervaire-2024.

Verified against arXiv:2412.10879 abstract: smooth framed manifolds with
Kervaire invariant one exist in dimensions 2, 6, 14, 30, 62 and 126, and in
no other dimensions.  The Kervaire invariant lives on an n-manifold; the
stable homotopy element theta_6 lives in pi_126^s, so the Adams diagonal is
t-s=126 (not 253) and the manifold dimension is 126 (not 252).
"""
import glob
import os

RUN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(RUN, "content", "out", "papers", "paper-kervaire-2024")

TABLE_OLD = '''<table>
<thead>
<tr>
<th>维度 $n = 2^k - 2$</th>
<th>$k$</th>
<th>对应流形维度 $2n$</th>
<th>$c_{2n}$ 是否可非零</th>
<th>确认者与年代</th>
</tr>
</thead>
<tbody>
<tr>
<td>$n = 2$</td>
<td>$k = 2$</td>
<td>$2n = 4$</td>
<td>是（Kervaire 1960）</td>
<td>Kervaire (1960)</td>
</tr>
<tr>
<td>$n = 6$</td>
<td>$k = 3$</td>
<td>$2n = 12$</td>
<td>是</td>
<td>Brown–Peterson (1972)</td>
</tr>
<tr>
<td>$n = 14$</td>
<td>$k = 4$</td>
<td>$2n = 28$</td>
<td>是</td>
<td>Brown–Peterson (1972)</td>
</tr>
<tr>
<td>$n = 30$</td>
<td>$k = 5$</td>
<td>$2n = 60$</td>
<td>是</td>
<td>Brown–Peterson (1972)</td>
</tr>
<tr>
<td>$n = 62$</td>
<td>$k = 6$</td>
<td>$2n = 124$</td>
<td>是</td>
<td>Brown–Peterson (1972)</td>
</tr>
<tr>
<td>$n = 126$</td>
<td>$k = 7$</td>
<td>$2n = 252$</td>
<td>悬而未决（至 2024）</td>
<td>Lin–Wang–Xu (2024) 声称解决</td>
</tr>
</tbody>
</table>'''

TABLE_NEW = '''<table>
<thead>
<tr>
<th>流形维度 $n = 2^k - 2$</th>
<th>$k$</th>
<th>$c_n$ 是否可非零</th>
<th>确认者与年代</th>
</tr>
</thead>
<tbody>
<tr>
<td>$n = 2$</td>
<td>$k = 2$</td>
<td>是</td>
<td>Kervaire (1960)</td>
</tr>
<tr>
<td>$n = 6$</td>
<td>$k = 3$</td>
<td>是</td>
<td>Brown–Peterson (1966)</td>
</tr>
<tr>
<td>$n = 14$</td>
<td>$k = 4$</td>
<td>是</td>
<td>Brown–Peterson (1966)</td>
</tr>
<tr>
<td>$n = 30$</td>
<td>$k = 5$</td>
<td>是</td>
<td>Mahowald–Tangora (1967)</td>
</tr>
<tr>
<td>$n = 62$</td>
<td>$k = 6$</td>
<td>是</td>
<td>Hill–Hopkins–Ravenel (2016)</td>
</tr>
<tr>
<td>$n = 126$</td>
<td>$k = 7$</td>
<td>是（本文结论）</td>
<td>Lin–Wang–Xu (2024)</td>
</tr>
</tbody>
</table>'''

LITERALS = [
    (TABLE_OLD, TABLE_NEW),
    ("<td>$2n = 4$</td>", "<td>$n = 2$</td>"),
    ("<td>$2n = 12$</td>", "<td>$n = 6$</td>"),
    ("<td>$2n = 28$</td>", "<td>$n = 14$</td>"),
    ("<td>$2n = 60$</td>", "<td>$n = 30$</td>"),
    ("<td>$2n = 124$</td>", "<td>$n = 62$</td>"),
    ("<td>$2n = 252$</td>", "<td>$n = 126$</td>"),
    ("$n = 126$（即流形维度 $2n = 252$）", "$n = 126$（即流形维度 $126$）"),
    ("自 1972 年 Brown–Peterson 完成 $n = 62$ 的判定以来，这个问题悬而未决超过五十年。",
     "自 2016 年 Hill–Hopkins–Ravenel 完成 $n = 62$ 的判定以来，这个问题又悬置了八年。"),
    ("$t - s = 253$（对应 $\\pi_{252}^s(S^0)$ 的检测）", "$t - s = 126$（对应 $\\pi_{126}^s(S^0)$ 的检测）"),
    ("$t - s \\approx 253$", "$t - s \\approx 126$"),
    ("$t - s = 253$ 对角线", "$t - s = 126$ 对角线"),
    ("Browder 在 1969 年构造了一个 $\\mathbb{Z}/2$ 值的不变量 $c_n(M)$",
     "Kervaire 在 1960 年定义了 $\\mathbb{Z}/2$ 值的不变量 $c_n(M)$，Browder 在 1969 年给出了非零维度的必要条件"),
    ("这些结果由 Brown–Peterson（1972）及 Busjahn 等人在 1970 年代通过不同的谱方法逐一确认。特别地，$n = 62$ 的非零性确认依赖于 Adams 谱序列在 $t - s = 62$ 处的完整计算，这已经是当时技术的极限。",
     "这些结果由 Brown–Peterson（1966，$n=6,14$）、Mahowald–Tangora（1967，$n=30$）与 Hill–Hopkins–Ravenel（2016，$n=62$）分别确认。特别地，$n=62$ 的非零性依赖于 Hill–Hopkins–Ravenel 对 Adams 谱序列在 $t-s=62$ 处的完整计算。"),
    ("第二，Brown–Peterson（1972）对 $n \\leq 62$ 各维度的判定结果",
     "第二，前人对 $n \\le 62$ 各维度的判定结果"),
    ("Brown–Peterson（1972）处理 $n \\leq 62$ 时依赖的是经典 Adams 谱序列的直接计算与 Adams filtration 估计；Lin–Wang–Xu 则通过等变/motivic 桥梁绕过了经典方法在高维度的组合瓶颈",
     "Brown–Peterson、Mahowald–Tangora 与 Hill–Hopkins–Ravenel 处理 $n \\le 62$ 时依赖的是经典 Adams 谱序列的直接计算与 Adams filtration 估计；Lin–Wang–Xu 则通过等变/motivic 桥梁绕过了经典方法在高维度的组合瓶颈"),
    ("全部由 Brown–Peterson 与 Busjahn 在 1970 年代确认",
     "分别由 Brown–Peterson（1966，$n=6,14$）、Mahowald–Tangora（1967，$n=30$）与 Hill–Hopkins–Ravenel（2016，$n=62$）确认"),
    ("论文声称对 126 维 Kervaire 不变量问题给出了最终解答。具体结论（$c_{126} = 0$ 还是 $c_{126} \\neq 0$）需参见论文正文定理陈述。",
     "论文证明 $c_{126} \\neq 0$：126 维存在 Kervaire 不变量为 1 的光滑平行化流形。结合 Browder、Mahowald–Tangora、Barratt–Jones–Mahowald 与 Hill–Hopkins–Ravenel 的结果，非零维度恰为 2、6、14、30、62、126。"),
    ("确认或否定了特定维度上 exotic sphere 的存在性",
     "判定 126 维平行化流形上 Kervaire 不变量是否非零"),
    ("Lin、Wang 与 Xu 在 2024 年的预印本中宣布解决了最后的 Kervaire 不变量问题",
     "Lin、Wang 与 Xu 在 2024 年的预印本中证明了最后的 Kervaire 不变量问题"),
]


def main():
    files = sorted(glob.glob(os.path.join(D, "**", "*.html"), recursive=True)
                   + [os.path.join(D, "meta.json")])
    n = 0
    for p in files:
        t = open(p, encoding="utf-8").read()
        old = t
        for a, b in LITERALS:
            t = t.replace(a, b)
        if t != old:
            open(p, "w", encoding="utf-8").write(t)
            n += 1
    print("files changed:", n)


if __name__ == "__main__":
    main()
