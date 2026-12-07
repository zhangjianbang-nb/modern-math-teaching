#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Rewrite paper-manolescu-2016 meta.json with verified facts."""
import json
import os

RUN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = os.path.join(RUN, "content", "out", "papers", "paper-manolescu-2016", "meta.json")

d = json.load(open(P, encoding="utf-8"))
d.update({
    "venue": "Journal of the American Mathematical Society 30(1), 147–176（2017；2016 年在线发表）",
    "background": (
        "三角剖分猜想问：每个拓扑 $n$-流形是否都容许单纯剖分？二维由 Radó（1924）证明，"
        "三维由 Moise（1952）证明。四维至今开放。高维情形在 1970 年代被 Galewski–Stern（1977/1980）"
        "与 Matumoto（1978）归约为一个同调 3-球面问题：是否存在 Rokhlin 不变量为 1 的同调 3-球面 $Y$，"
        "使得 $Y\\#Y$ 光滑地界定一个零调（acyclic）4-流形？若这样的 $Y$ 不存在，则存在不可三角剖分的高维流形。"
        "此前 Kronheimer–Mrowka 的 Seiberg–Witten Floer 同调与 Frøyshov 修正项只能给出部分同伦配边障碍，"
        "不足以排除这样的 $Y$。Manolescu 的贡献是引入 Pin(2)-等变 Seiberg–Witten Floer 同调，"
        "并从中提取一个整数不变量 $\\alpha$，从而关闭这一归约。"
    ),
    "problem": (
        "证明不存在 Rokhlin 不变量为 1 的同调 3-球面 $Y$，使得 $Y\\#Y$ 光滑地界定一个零调 4-流形；"
        "等价地，由 Galewski–Stern/Matumoto 归约，证明高维（$n\\ge 5$）三角剖分猜想为假。"
        "四维情形不在本文结论范围内，至今仍开放。"
    ),
    "core_idea": (
        "把普通 Seiberg–Witten Floer 同调提升为 Pin(2)-等变同调。Pin(2) 是 $SU(2)$ 中由单位圆与共轭元组成的子群，"
        "它的等变结构给出比 $\\mathbb{Z}[U]$-模更精细的代数信息。Manolescu 由此定义整数不变量 $\\alpha(Y)$："
        "它是 Frøyshov 修正项在等变设置下的类比，满足同伦配边不变性、可加性 $\\alpha(Y\\#Y)=2\\alpha(Y)$，"
        "且模 2 约化等于 Rokhlin 不变量 $\\mu(Y)$。若 $Y\\#Y$ 界定零调光滑 4-流形 $W$，配边不变性迫使 "
        "$\\alpha(Y\\#Y)=0$；但 Rokhlin 不变量为 1 时 $\\alpha(Y)$ 为奇数，故 $2\\alpha(Y)\\neq 0$，矛盾。"
    ),
    "architecture": (
        "论文分三层。第一层是等变稳定同调：建立 Pin(2)-等变谱、表示环与上同调的计算框架。"
        "第二层是规范理论：把三维 Seiberg–Witten 方程与 Floer 同调提升到 Pin(2)-等变设置，"
        "定义等变 Floer 同调并证明其基本性质（blow-up 公式、配边映射）。第三层是同伦配边应用："
        "从等变 Floer 同调中提取 $\\alpha$ 不变量，证明其模 2 约化等于 Rokhlin 不变量，"
        "再结合可加性与零调配边的消失性，排除满足 Galewski–Stern/Matumoto 条件的 $Y$，"
        "最后由归约得到高维不可三角剖分流形。"
    ),
    "modules": [
        "Pin(2)-等变稳定同调与表示环计算",
        "三维 Seiberg–Witten 方程的 Pin(2)-等变提升",
        "Pin(2)-等变 Seiberg–Witten Floer 同调的定义与配边映射",
        "$\\alpha$ 不变量：整数性、同伦配边不变性、可加性",
        "$\\alpha \\bmod 2 = \\mu$（Rokhlin 不变量）的证明",
        "Galewski–Stern/Matumoto 归约与高维不可三角剖分结论"
    ],
    "pipeline": [
        "建立 Pin(2)-等变谱与表示环框架",
        "把 SW 方程提升为 Pin(2)-等变 Floer 同调",
        "证明等变 Floer 同调的同伦配边不变性",
        "定义 α 不变量并证明其整数性与可加性",
        "证明 α mod 2 等于 Rokhlin 不变量",
        "排除满足归约条件的 Y，推出高维不可三角剖分"
    ],
    "formula": "$$\\alpha(Y)\\in\\mathbb{Z},\\qquad \\alpha(Y)\\bmod 2=\\mu(Y)$$",
    "variables": [
        {"sym": "Y", "meaning": "带 spin 结构的 rational homology 3-sphere（同调 3-球面）"},
        {"sym": "\\mu(Y)", "meaning": "Y 的 Rokhlin 不变量，取值于 $\\mathbb{Z}/2$"},
        {"sym": "\\alpha(Y)", "meaning": "Pin(2)-等变 SWFH 给出的整数不变量，同伦配边不变"},
        {"sym": "W", "meaning": "以 $Y\\#Y$ 为边界的零调（acyclic）光滑 4-流形"},
        {"sym": "\\mathrm{Pin}(2)", "meaning": "$U(1)\\rtimes\\mathbb{Z}/2$，Seiberg–Witten 方程的自同构群"}
    ],
    "training": (
        "本文是纯数学论文，不涉及机器学习训练。阅读前需要：三维流形拓扑（同调球面、Rokhlin 不变量、"
        "Kirby–Siebenmann 不变量）、Seiberg–Witten 方程与 Floer 同调（Kronheimer–Mrowka）、"
        "等变稳定同调与谱序列、同伦配边群 $\\Theta^3_{\\mathbb{Z}}$ 的基本性质。"
        "技术核心是把等变上同调的代数结构翻译为三维配边障碍。"
    ),
    "hyperparams": [
        {"name": "等变群", "value": "Pin(2) = U(1) ⋊ Z/2", "role": "提供比普通 SWFH 更精细的等变结构"},
        {"name": "系数", "value": "Z/2 或 Z", "role": "决定 Floer 同调的系数与 α 的整性"},
        {"name": "分级", "value": "由 spin 结构与等变谱分级给出", "role": "保证配边映射的次数与可加性"}
    ],
    "walkthrough": (
        "取 Poincaré 同调球面 $\\Sigma(2,3,5)$，其 Rokhlin 不变量 $\\mu=1$。由主定理 $\\alpha\\bmod 2=\\mu$，"
        "$\\alpha(\\Sigma)$ 必为奇数。考虑连通和 $Y=\\Sigma\\#\\Sigma$：可加性给 $\\alpha(Y)=2\\alpha(\\Sigma)$，"
        "这是非零偶数。若 $Y$ 光滑地界定一个零调 4-流形 $W$，配边不变性要求 $\\alpha(Y)=0$，矛盾。"
        "因此不存在这样的 $Y$；由 Galewski–Stern/Matumoto 归约，存在不可三角剖分的高维流形。"
        "注意：这一步只给出 $n\\ge 5$ 的结论；四维的三角剖分问题仍需单独处理，本文没有构造四维反例。"
    ),
    "pseudocode": [
        "1. 输入：带 spin 结构的同调 3-球面 Y",
        "2. 构造 Pin(2)-等变 Seiberg–Witten Floer 同调 SWFH^Pin(2)(Y)",
        "3. 从等变同调提取整数 α(Y)",
        "4. 验证 α 在同伦配边下不变，且 α(Y#Y)=2α(Y)",
        "5. 验证 α(Y) mod 2 = Rokhlin(Y)",
        "6. 若 Rokhlin(Y)=1，则 α(Y) 为奇数，α(Y#Y)≠0",
        "7. 若 Y#Y 界定零调光滑 W，则 α(Y#Y)=0，矛盾",
        "8. 由 Galewski–Stern/Matumoto 归约，得到高维不可三角剖分流形"
    ],
    "experiments": {
        "datasets": ["Poincaré 同调球面 Σ(2,3,5)", "Rokhlin 不变量为 1 的同调 3-球面族", "Galewski–Stern/Matumoto 归约所涉的高维流形"],
        "baselines": ["Frøyshov 修正项", "Kronheimer–Mrowka 普通 SWFH", "Galewski–Stern/Matumoto 归约"],
        "results": (
            "主定理：不存在 Rokhlin 不变量为 1 的同调 3-球面 $Y$ 使 $Y\\#Y$ 界定零调光滑 4-流形。"
            "推论：高维（$n\\ge 5$）存在不可三角剖分的闭拓扑流形，三角剖分猜想在高维为假。"
            "四维情形仍开放。"
        ),
        "ablations": (
            "若去掉 Pin(2)-等变结构，普通 SWFH 只能给出 Frøyshov 型修正项，无法排除所有候选 $Y$；"
            "若去掉可加性或 mod 2 = Rokhlin 的证明，主定理的 contradiction 不成立。"
        ),
        "limits": (
            "结论不覆盖四维；α 的显式计算依赖具体流形，缺少通用算法；高维结论经由 Galewski–Stern/Matumoto 归约，"
            "不是显式三角剖分障碍。"
        )
    },
    "innovation": [
        "首次把 Pin(2)-等变对称性系统引入三维 Seiberg–Witten Floer 同调",
        "定义整数 α 不变量并证明 α mod 2 = Rokhlin 不变量",
        "关闭 Galewski–Stern/Matumoto 归约，否定高维三角剖分猜想"
    ],
    "strengths": [
        "把等变稳定同调、规范理论与同伦配边三个领域的方法整合为一条完整证明链",
        "结论干净：一个整数不变量的奇偶性直接决定高维三角剖分是否存在",
        "为等变 Floer 同调提供了可复用的技术框架"
    ],
    "limitations": [
        "不解决四维三角剖分问题，四维至今开放",
        "α 的显式计算困难，缺少通用算法",
        "结论依赖 Galewski–Stern/Matumoto 归约，不是显式的三角剖分障碍构造"
    ],
    "future_work": [
        "把 Pin(2)-等变 SWFH 推广到更一般的三维流形与配边",
        "发展 α 不变量的可计算版本",
        "探索四维三角剖分与光滑结构的独立障碍"
    ],
    "impact": (
        "Manolescu 的工作否定了高维三角剖分猜想，是低维拓扑与规范理论交叉领域的里程碑。"
        "它把 Pin(2)-等变 Floer 同调变成研究同伦配边不变量的标准工具，并重新点燃了四维三角剖分问题的研究。"
        "论文获 2019 年 Oswald Veblen 奖，并持续影响等变稳定同调的发展。"
    ),
    "summary": (
        "Manolescu 在 2016 年在线发表的 JAMS 论文中，通过 Pin(2)-等变 Seiberg–Witten Floer 同调定义整数不变量 α，"
        "证明 α mod 2 等于 Rokhlin 不变量，并利用可加性与零调配边的消失性排除 Galewski–Stern/Matumoto 归约所要求的同调 3-球面。"
        "由此得到高维（$n\\ge 5$）不可三角剖分的闭拓扑流形，否定高维三角剖分猜想；四维情形仍开放。"
    ),
    "diff_from_prev": (
        "与 Kronheimer–Mrowka 的普通 SWFH 相比，本文引入 Pin(2)-等变结构，得到更精细的等变同调与整数 α 不变量；"
        "与 Frøyshov 修正项相比，α 的模 2 约化直接等于 Rokhlin 不变量，从而与 Galewski–Stern/Matumoto 归约精确对接。"
    ),
    "self_check": [
        "为什么 Manolescu 的结论只适用于 n≥5，而不能推出四维不可三角剖分？",
        "α 不变量的可加性 α(Y#Y)=2α(Y) 在证明中起什么作用？",
        "α mod 2 = Rokhlin 不变量为什么是关键接口？"
    ]
})
json.dump(d, open(P, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("meta rewritten")
