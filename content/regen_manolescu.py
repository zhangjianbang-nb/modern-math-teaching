#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Regenerate paper-manolescu-2016 from verified facts (arXiv:1303.2354).

Correct facts:
  * Manolescu defines Pin(2)-equivariant Seiberg-Witten Floer homology for
    rational homology 3-spheres with spin structure.
  * The alpha invariant is an integer-valued homology cobordism invariant
    whose mod 2 reduction is the Rokhlin invariant.
  * Main theorem: there is no homology 3-sphere Y with Rokhlin invariant one
    such that Y # Y bounds an acyclic smooth 4-manifold.
  * By Galewski-Stern and Matumoto, this implies non-triangulable
    high-dimensional manifolds (dimension >= 5).
  * The triangulation conjecture is true in dimensions <= 3, open in
    dimension 4, and false in dimensions >= 5.
"""
import concurrent.futures
import json
import os
import re
import urllib.request

RUN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(RUN, "content", "out", "papers", "paper-manolescu-2016")
URL = "http://192.168.3.178:8080/v1/chat/completions"
KEY = "fWRItqdHSW1Pv2UPbZba4AxCb12kas"
MODEL = "qwen4"

FACT = """【必须遵守的事实清单】
1. 论文：Ciprian Manolescu, "Pin(2)-equivariant Seiberg-Witten Floer homology and the triangulation conjecture", arXiv:1303.2354（2013 年预印本），Journal of the American Mathematical Society 30 (2017), 147–176（2016 年在线发表）。本讲义按 2016 年 JAMS 版本讲。
2. 三角剖分猜想：每个拓扑 n-流形是否都容许单纯剖分（triangulation）？n≤3 为真：Radó 1924（曲面）、Moise 1952（三维流形）。n=4 至今开放。n≥5 为假，由 Manolescu 证明。
3. 高维归约：Galewski–Stern（1977/1980）与 Matumoto（1978）把 n≥5 的三角剖分猜想归约为一个同调 3-球面问题：是否存在 Rokhlin 不变量为 1 的同调 3-球面 Y，使得 Y # Y 光滑地界定一个零调（acyclic）4-流形？若这样的 Y 不存在，则存在不可三角剖分的高维流形。
4. 工具：Manolescu 对带 spin 结构的 rational homology 3-sphere 定义 Pin(2)-等变 Seiberg–Witten Floer 同调。Pin(2) 是 SU(2) 中的子群，由单位圆与共轭元组成（U(1) ⋊ Z/2）。
5. α 不变量：取值于整数，是同伦配边（homology cobordism）不变量；它的模 2 约化等于 Rokhlin 不变量。它是 Frøyshov 修正项（correction term）在 Pin(2)-等变设置下的类比。
6. 主定理：不存在 Rokhlin 不变量为 1 的同调 3-球面 Y，使得 Y # Y 光滑地界定一个零调 4-流形。证明用 α 的配边性质与可加性：若 Y#Y 界定零调 W，则 α(Y#Y)=0；而 α(Y#Y)=2α(Y)；又 α(Y) mod 2 = Rokhlin(Y)=1，故 α(Y) 为奇数，2α(Y)≠0，矛盾。
7. 推论：由 Galewski–Stern/Matumoto 归约，存在不可三角剖分的高维流形（维数 ≥5）；高维三角剖分猜想被否定。
8. 四维情形仍然开放：不能把 Manolescu 的结论说成"构造了不可三角剖分的四维流形"。Freedman 1982 分类了 simply-connected 闭拓扑四维流形；Donaldson 1983 证明正定交截形式必为标准对角形式，因此 E8 流形不可光滑化；但"不可光滑化"不等于"不可三角剖分"，四维可三角剖分性没有解决。
9. 技术细节：Seiberg–Witten 方程、Pin(2) 等变谱、等变 Floer 同调、blow-up 公式、配边映射、Frøyshov 型修正项。不要写"Manolescu 显式构造了四维流形的坐标卡"。
10. 影响：解决高维三角剖分猜想；推动等变 Floer 同调与同伦配边不变量；四维仍是开放问题。

【严禁出现的错误说法】
- 不得说 Manolescu 构造了不可三角剖分的四维流形；不得说四维三角剖分猜想已被否定。
- 不得说 Milnor 1956 构造了不可三角剖分的四维流形；Milnor 1956 是异种 7-球面。
- 不得说三角剖分猜想对所有维数被否定；只在 n≥5 被否定。
- 不得说 α 不变量是四维流形的交截形式不变量；α 是三维同调球面的不变量。
- 不得把 Rokhlin 不变量与 Kirby–Siebenmann 不变量混为一谈。
- 不得出现自我怀疑或自我修正的句子。
"""

SECTIONS = [
    ("s01", "一、问题史与上一代方法的瓶颈", """写第一节，约 4500 字。内容顺序：
(1) 三角剖分猜想：每个拓扑 n-流形是否容许单纯剖分；Radó 1924（曲面）、Moise 1952（三维）；
(2) 四维：至今开放；Freedman 1982 分类、Donaldson 1983 正定交截形式定理、E8 流形不可光滑化，但不可光滑化不等于不可三角剖分；
(3) 高维：Galewski–Stern（1977/1980）与 Matumoto（1978）的归约：是否存在 Rokhlin 不变量为 1 的同调 3-球面 Y 使 Y#Y 界定零调 4-流形；若不存在则有不可三角剖分的高维流形；
(4) 为什么高维反而更难：surgery、Kirby–Siebenmann、Rokhlin 不变量、同调配边；
(5) 上一代工具：Kronheimer–Mrowka 的 Seiberg–Witten Floer 同调、Frøyshov 修正项，为何不够；
(6) 一张维度-状态表（维数/是否可三角剖分/关键定理/年份），表头用 <th>；
(7) 小结：Manolescu 的贡献是提供 α 不变量，关闭高维归约。
必须至少 1 张带表头的表、至少 2 个 $$...$$ 公式。"""),

    ("s02", "二、核心思想与架构：把什么换成了什么", """写第二节，约 4500 字。核心是三层替换：
第一层：普通 Seiberg–Witten Floer 同调 → Pin(2)-等变 Seiberg–Witten Floer 同调；解释 Pin(2)=U(1)⋊Z/2 的作用；
第二层：Frøyshov 修正项 → α 不变量（整数值、同伦配边不变量、mod 2 等于 Rokhlin 不变量）；
第三层：四维 surgery 障碍 → 三维同调球面的配边性质；说明 α 的可加性 α(Y#Y)=2α(Y) 与零调配边消失。
然后一张“三层替换”表（层次/旧对象/新对象/关键性质/失效条件），表头用 <th>。
再写为什么高维归约只需要三维不变量；四维情形为什么仍开放。
必须至少 2 张带表头的表、至少 3 个 $$...$$ 公式。"""),

    ("s03", "三、主公式、变量与推导", """写第三节，约 4500 字。围绕：
$$\\alpha(Y)\\in\\mathbb{Z},\\qquad \\alpha(Y)\\bmod 2=\\mu(Y)$$
其中 μ(Y) 是 Rokhlin 不变量；以及主定理
$$Y\\#Y=\\partial W,\\ W\\ \\text{acyclic smooth}\\ \\Longrightarrow\\ \\alpha(Y\\#Y)=0.$$
展开：
(1) rational homology 3-sphere、spin 结构、Pin(2)-等变 SWFH 的定义；
(2) α 的构造：等变 Floer 同调的某个元素/修正项；
(3) α 的性质：同伦配边不变、可加性、mod 2 = Rokhlin；
(4) 主定理的推导：若 Y#Y 界定零调 W，则 α(Y#Y)=0；可加性给 2α(Y)；Rokhlin=1 给 α(Y) 奇数；矛盾；
(5) 变量表（符号/含义/取值/角色），表头用 <th>；
(6) 与 Galewski–Stern/Matumoto 归约的接口；
(7) 边界条件：Y 必须是同调球面、W 必须零调且光滑、α 只给整数不变量。
必须至少 2 张带表头的表、至少 4 个 $$...$$ 公式。"""),

    ("s04", "四、带数字的走查", """写第四节，约 4500 字。用具体例子走查：
第一步：取 Poincaré 同调球面 Σ(2,3,5)，Rokhlin 不变量为 1；
第二步：由 α mod 2 = Rokhlin，α(Σ) 必为奇数；
第三步：考虑 Y#Y；α(Y#Y)=2α(Y) 为偶数且非零；
第四步：若 Y#Y 界定零调光滑 W，配边不变性迫使 α(Y#Y)=0，矛盾；
第五步：因此不存在这样的 Y；由 Galewski–Stern/Matumoto，存在不可三角剖分的高维流形；
第六步：说明四维情形不能由此推出，四维仍开放。
然后一张数值汇总表：对象/Y/α(Y)/Rokhlin/是否零调配边/结论，表头用 <th>。
再写最容易错的一步（把 α 当成四维交截形式不变量、把高维结论推广到四维）。
必须至少 2 张带表头的表、至少 3 个 $$...$$ 公式。"""),

    ("s05", "五、证据链、与前序工作的差异", """写第五节，约 4500 字。把论证拆成五环并逐环审查：
(1) Pin(2)-等变 SWFH 的定义与 well-definedness；
(2) α 不变量是同伦配边不变量；
(3) α mod 2 = Rokhlin 不变量；
(4) 可加性 α(Y#Y)=2α(Y)；
(5) 主定理与 Galewski–Stern/Matumoto 归约推出高维不可三角剖分。
每一环给出“前提/计算/结论/可能的漏洞”。
然后一张与前序工作的差异表：Frøyshov（修正项）、Kronheimer–Mrowka（SWFH）、Galewski–Stern/Matumoto（归约）、Manolescu（α 不变量 + 高维结论）；表头用 <th>。
再写继承与改写：Seiberg–Witten 方程、Floer 同调、等变上同调、Rokhlin 不变量；哪些是继承、哪些是改写。
最后写证据链闭环与局限（四维开放、α 的计算困难）。
必须至少 2 张带表头的表、至少 2 个 $$...$$ 公式。"""),

    ("s06", "六、创新、局限、影响与三问自测", """写第六节，约 4500 字。
(1) 三条创新：Pin(2)-等变 SWFH；α 不变量；关闭高维三角剖分猜想；
(2) 局限：不解决四维；α 的计算依赖具体流形；只给存在性不给显式三角剖分障碍；高维结论依赖 Galewski–Stern/Matumoto 归约；
(3) 影响：高维三角剖分猜想被否定；等变 Floer 同调成为工具；四维仍开放；对同伦配边不变量理论的影响；
(4) 三问自测：为什么结论只在 n≥5？为什么 α mod 2 等于 Rokhlin？为什么四维不能照搬？
必须至少 1 张带表头的表（创新/局限/影响三列）、至少 2 个 $$...$$ 公式。"""),
]


def call(prompt, max_tokens=7000):
    body = json.dumps({
        "model": MODEL,
        "messages": [{"role": "user", "content": prompt}],
        "max_tokens": max_tokens, "temperature": 0.2, "top_p": 0.9,
        "chat_template_kwargs": {"enable_thinking": False},
    }).encode()
    req = urllib.request.Request(URL, data=body, headers={
        "Content-Type": "application/json", "Authorization": "Bearer " + KEY})
    with urllib.request.urlopen(req, timeout=420) as r:
        return json.loads(r.read())["choices"][0]["message"]["content"].strip()


def clean(text):
    t = re.sub(r"^```(?:html)?\s*", "", text.strip())
    t = re.sub(r"\s*```$", "", t)
    i = t.find("<h3>")
    if i > 0:
        t = t[i:]
    return t


def gen(item):
    sid, title, brief = item
    prompt = f"""你在为现代数学教学站写论文精读。论文是 Manolescu 2016（arXiv:1303.2354）。
{FACT}
现在写 {sid} 这一节，标题必须是 <h3>{title}</h3>。
{brief}
写作要求：中文，具体、有年份/人名/定理名，不写空话；段落用 <p>，小标题用 <h4>；
公式用 $$...$$（display）或 $...$（inline），LaTeX 反斜杠正常写；
表格用 <div class="table-wrap"><table><thead><tr><th>...</th></tr></thead><tbody>...</tbody></table></div>；
不要输出 <html>/<body>，不要解释，只输出 HTML 片段。
再次强调：结论只在高维（n≥5）；四维三角剖分猜想仍开放；禁止说 Manolescu 构造了四维反例。"""
    text = clean(call(prompt))
    return sid, text


def main():
    os.makedirs(os.path.join(OUT, "chunks"), exist_ok=True)
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as ex:
        results = dict(ex.map(gen, SECTIONS))
    for sid, text in results.items():
        with open(os.path.join(OUT, "chunks", sid + ".html"), "w", encoding="utf-8") as f:
            f.write(text)
        print(sid, len(text), flush=True)
    b1 = "\n".join([results["s01"], results["s02"], results["s03"], "<!--FIG:pipeline-->"])
    b2 = "\n".join([results["s04"], results["s05"], results["s06"], "<!--FIG:evidence-->"])
    with open(os.path.join(OUT, "body1.html"), "w", encoding="utf-8") as f:
        f.write(b1)
    with open(os.path.join(OUT, "body2.html"), "w", encoding="utf-8") as f:
        f.write(b2)
    print("body1", len(b1), "body2", len(b2))


if __name__ == "__main__":
    main()
