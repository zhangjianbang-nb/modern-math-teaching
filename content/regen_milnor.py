#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Regenerate the six sections of paper-milnor-1956 from a verified fact sheet.

Correct facts (verified against Milnor, Annals 64 (1956) 399-405):
  * M^7_k is the total space of an S^3-bundle over S^4 with quaternionic
    clutching f_k(u)(v) = u^k v; k odd => M_k is homeomorphic to S^7;
    k=1 is the standard Hopf bundle, k=3 is the first exotic sphere.
  * lambda(M) = sigma(W)/8 mod 7 for W a compact *parallelizable* 8-manifold
    with boundary M. Well-defined because a closed parallelizable 8-manifold
    has all Pontryagin classes zero, hence signature 0.
  * lambda(M_k) = k^2 - 1 mod 7; sigma(W_3)=8, lambda=1.
"""
import concurrent.futures
import json
import os
import re
import urllib.request

RUN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(RUN, "content", "out", "papers", "paper-milnor-1956")
URL = "http://192.168.3.178:8080/v1/chat/completions"
KEY = "fWRItqdHSW1Pv2UPbZba4AxCb12kas"
MODEL = "qwen4"

FACT = """【必须遵守的事实清单】
1. 论文：John Milnor, "On manifolds homeomorphic to the 7-sphere", Annals of Mathematics 64 (1956), 399–405。
2. 构造：对奇数 k，取两个 D^4×S^3，沿边界 S^3×S^3 用 (u,v) ↦ (u, u^k v) 粘合，其中 u∈S^3⊂H 是四元数单位球面，v∈S^3。得到 7 维流形 M^7_k。它是 S^4 上的 S^3-纤维丛，粘合映射 f_k: S^3→SO(4)，f_k(u)(v)=u^k v，即四元数左乘 u^k。π_3(SO(4)) ≅ Z⊕Z，f_k 的同伦类由左乘的 k 与右乘的 1 决定。
3. k 为奇数时 M^7_k 同胚于 S^7（twisted sphere，两个 7-圆盘沿 S^6 粘合）。k=1 时 M^7_1 就是标准 Hopf 丛，即标准 S^7；k=3 时 M^7_3 是第一个异种 7 球面。
4. 不变量：设 W^8 是以 M^7 为边界的紧平行化（parallelizable，切丛平凡）8-流形。定义 λ(M)=σ(W)/8 mod 7，σ 是 W 的符号差。良定义性：若 W_1,W_2 都以 M 为边界，则 W_1∪(-W_2) 是闭平行化 8-流形；闭平行化 8-流形的所有 Pontryagin 类为零，由 Hirzebruch 符号差定理得 σ=0，故 σ(W_1)=σ(W_2)。平行化 8-流形的符号差被 8 整除（Milnor 的引理），故 σ/8 是整数，再取模 7。
5. Milnor 计算 λ(M^7_k) ≡ k^2 - 1 (mod 7)。k=1: λ=0；k=3: λ=1；k=5: λ=3；k=7: λ=6。对应的边界流形符号差为 σ(W_k)=k^2-1，λ=σ/8；因为 8≡1 (mod 7)，所以 λ 也等于 k^2-1 mod 7。
6. 对 k=3，取 W^8 为 8 个 S^4 上 D^4-丛的 plumbing（相交形式 E8），σ(W)=8，故 λ=8/8=1≠0；标准 S^7 取 W=D^8，σ=0，λ=0。因此 M^7_3 与 S^7 不微分同胚。
7. 结论：Θ_7 非平凡。Milnor 因此获得 1962 年 Fields 奖。Kervaire–Milnor 1963 证明 |Θ_7|=28（这不是 Milnor 1956 的结论）。
8. 背景：Θ_n 是定向同伦 n-球面在连通和下构成的有限交换群。Θ_1=Θ_2=Θ_3=0；Θ_5=Θ_6=0；S^4 的光滑 Poincaré 猜想至今未解决。S^1,S^3,S^7 平行化，分别来自 C,H,O 的乘法；八元数不满足结合律、也不满足交换律。Adams 1960 证明只有 S^1,S^3,S^7 是平行化球面；Bott–Milnor 1958 用 Clifford 代数给出必要条件 n=1,3,7。
9. Pontryagin 在 1950 年代用示性类与同伦群研究球面微分结构，曾宣布 S^5、S^6 上的异种结构，但计算有误；7 维情形在 1956 年前未解决。Milnor 的贡献是第一个正确的显式构造。Θ_5=Θ_6=0 由后续工作（Kervaire–Milnor 1963）确认。
10. Smale 的 h-配边定理（1961）晚于本文；它给出高维 Poincaré 猜想，并澄清同伦球面的地位。Milnor 1956 的构造不依赖 h-配边定理。

【严禁出现的错误说法】
- 不得说底空间是 S^6；不得说用八元数 O 定义粘合映射；不得说 π_5(SO(4))、π_6(SO(3))、π_6(SO(7))。
- 不得说 λ=σ mod 7；正确是 λ=σ/8 mod 7。
- 不得说 W 是 spin 流形、不得讨论 p_1、p_2、Hirzebruch L-多项式、Rokhlin 定理、mod 16、链接数。
- 不得说“闭 spin 8-流形 σ 被 7 整除”；正确是“闭平行化 8-流形 σ=0”。
- 不得说 k=1 是异种球面；k=1 是标准 S^7，k=3 是异种。
- 不得说 Milnor 证明了 |Θ_7|=28；那是 Kervaire–Milnor 1963。
- 不得出现自我怀疑或自我修正的句子（“不，让我重新计算”“等等”“让我修正”“实际上……”）；一次写对，不要边写边推翻自己。
"""

SECTIONS = [
    ("s01", "一、问题史与上一代方法的瓶颈", """写第一节，约 4500 字。内容顺序：
(1) 光滑结构唯一性问题：Poincaré 1904、Radó 1924（二维）、Moise 1952（三维）、四维光滑 Poincaré 猜想仍未解决；
(2) 异种球面群 Θ_n 的定义（定向同伦 n-球面模连通和），Θ_1=Θ_2=Θ_3=0、Θ_5=Θ_6=0；
(3) S^7 的平行化：八元数乘法给出 7 个全局向量场（注意：八元数不结合、不交换）；Adams 1960 证明 S^1,S^3,S^7 是仅有的平行化球面；Bott–Milnor 1958 用 Clifford 代数给出必要条件 n=1,3,7；
(4) Pontryagin 的尝试：示性类与同伦群，曾宣布 S^5/S^6 的异种结构但计算有误，7 维仍开放；
(5) 为什么障碍理论看不见光滑结构：切丛平凡导致示性类为零，同伦不变量对光滑结构不敏感；
(6) 为什么 7 维是最低维：低维唯一性、S^4 开放、S^5/S^6 为零、S^7 首次出现；
(7) 一张方法对比表（方法/工具/适用维度/在 S^7 上为何失效/提出者），表头用 <th>；
(8) 从存在到分类：Milnor 1956 给出非平凡元素，Kervaire–Milnor 1963 定 |Θ_7|=28；
(9) 历史语境与小结：1956 年前后拓扑学的大事，Milnor 1962 Fields。
必须至少 1 张带表头的表、至少 2 个 $$...$$ 公式。"""),

    ("s02", "二、核心思想与架构：把什么换成了什么", """写第二节，约 4500 字。核心是三层替换：
第一层：光滑结构问题 → S^4 上 S^3-丛的粘合映射。写出 Hopf 丛 S^3→S^7→S^4，四元数 H^2 单位球面，π: (q1,q2)↦q1 q2^{-1}；然后写 Milnor 的族 f_k(u)(v)=u^k v，两个 D^4×S^3 沿 S^3×S^3 用 (u,v)↦(u,u^k v) 粘合；说明 π_3(SO(4))≅Z⊕Z；k 奇数 ⇒ 同胚于 S^7；k=1 标准，k=3 异种。
第二层：微分同胚问题 → 符号差 λ(M)=σ(W)/8 mod 7。说明 W 是紧平行化 8-流形（不是 spin，不要提 p1/p2）；闭平行化 8-流形所有 Pontryagin 类为零，Hirzebruch 定理给 σ=0，所以两个边界流形符号差相同；平行化 8-流形 σ 被 8 整除，故 λ=σ/8 为整数再取模 7；k=3 时 σ(W)=8、λ=1；S^7 时 σ=0、λ=0。
第三层：抽象存在性 → 显式四元数构造。对比 Pontryagin 的非显式方法；四元数乘法可纸笔验证；λ 把微分同胚问题化为模 7 整数。
然后一张“四层论证对应关系”表（论证层次/输入/输出/核心替换/关键工具/失效条件），表头用 <th>。
再写失效条件（k 偶数、λ 只 mod 7、只检测部分元素、维度特殊性）与 Pontryagin 方法论差异，最后写 λ 的推导逻辑（闭平行化 σ=0、边界流形符号差被 8 整除、E8 plumbing）。
必须至少 2 张带表头的表、至少 3 个 $$...$$ 公式。"""),

    ("s03", "三、主公式、变量与推导", """写第三节，约 4500 字。围绕主公式
$$\\lambda(M^7)=\\frac{\\sigma(W^8)}{8}\\pmod 7$$
展开：
(1) 构造出发点：四元数 H、S^3、f_k(u)(v)=u^k v、π_3(SO(4))≅Z⊕Z；
(2) 从丛到闭流形：M^7_k 是 twisted sphere；W^8 是以 M 为边界的紧平行化 8-流形；k=3 时取 E8 plumbing，σ(W)=8；
(3) 主公式逐符号解释表（符号/含义/取值/角色），表头用 <th>；
(4) 推导：W 平行化 ⇒ 所有 Pontryagin 类为零；两个边界流形之差是闭平行化 8-流形，Hirzebruch 给 σ=0，故 σ(W1)=σ(W2)；平行化 8-流形的 σ 被 8 整除，λ=σ/8 mod 7 良定义；Milnor 计算 λ(M_k)=k^2-1 mod 7；
(5) 数值：k=1 λ=0，k=3 λ=1，k=5 λ=3，k=7 λ=6；k=3 与 S^7 的 λ 不同，故不微分同胚；
(6) 推导四步链条；
(7) 边界条件：k 必须奇数、W 必须平行化、λ 只给 mod 7 信息、plumbing 的相交形式必须偶。
必须至少 2 张带表头的表、至少 4 个 $$...$$ 公式。"""),

    ("s04", "四、带数字的走查", """写第四节，约 4500 字。用 k=3 做完整数字走查：
第一步：取两个 D^4×S^3，边界 S^3×S^3；粘合 (u,v)↦(u,u^3 v)；检查光滑性与群作用。
第二步：识别丛：底 S^4，纤维 S^3，结构群 SO(4)；π_3(SO(4))≅Z⊕Z；f_3 的类为 (3,1)。
第三步：证明 M^7_3 同胚于 S^7：它是 twisted sphere（两个 7-圆盘沿 S^6 粘合），故同胚。
第四步：构造 W^8：8 个 S^4 上 D^4-丛的 plumbing，相交形式 E8，σ(W)=8；说明 W 是平行化 8-流形（不要提 spin/p1/p2）。
第五步：算 λ=σ/8=8/8=1 mod 7；标准 S^7 用 D^8，σ=0，λ=0；λ 不同 ⇒ 不微分同胚。
然后一张数值汇总表：k=1,3,5,7 的 f_k 类、是否同胚、σ(W_k)=k^2-1、λ=σ/8、λ mod 7、结论；表头用 <th>。
再写与论文定理的对照（Milnor 定理：M^7_3 同胚但不同胚于 S^7）、失效条件、最容易错的一步（把同胚当微分同胚、把 λ 当成 σ 而非 σ/8、把 k=1 当异种）。
必须至少 2 张带表头的表、至少 3 个 $$...$$ 公式。"""),

    ("s05", "五、证据链、与前序工作的差异", """写第五节，约 4500 字。把论证拆成五环并逐环审查：
(1) 四元数粘合映射 f_k 光滑、良定义，π_3(SO(4)) 类为 (k,1)；
(2) M^7_k 是 twisted sphere，k 奇数时同胚于 S^7；
(3) 构造平行化 8-流形 W，k=3 时 E8 plumbing，σ(W)=8；
(4) 证明 λ=σ/8 mod 7 良定义（闭平行化 8-流形 σ=0；平行化边界流形 σ 被 8 整除）；
(5) 计算 λ(M_3)=8/8=1≠0=λ(S^7)，得出不微分同胚。
每一环给出“前提/计算/结论/可能的漏洞”。不要讨论 spin、p1、p2。
然后一张与前序工作的差异表：Pontryagin（示性类/同伦群，非显式，S^5/S^6 计算有误）、Hopf（标准丛，无扭曲）、Kervaire–Milnor 1963（分类到 28）、Smale h-配边（1961，晚于本文）；表头用 <th>。
再写继承与改写：四元数乘法（Hamilton 1843）、Hopf 丛（1931）、Hirzebruch 符号差定理（1954）、Milnor 的新组合；哪些是继承、哪些是改写。
最后写证据链闭环与局限。
必须至少 2 张带表头的表、至少 2 个 $$...$$ 公式。"""),

    ("s06", "六、创新、局限、影响与三问自测", """写第六节，约 4500 字。
(1) 三条创新：第一个显式异种球面；把微分同胚问题化为 σ/8 mod 7 的计算；开创“代数构造 + 拓扑不变量”的范式。
(2) 局限：只给出存在性，未分类；λ 只 mod 7，只检测部分元素；构造依赖 7 维平行化与四元数；k 必须奇数；W 必须平行化。
(3) 影响：Kervaire–Milnor 1963（|Θ_7|=28）、Smale h-配边定理 1961、高维 Poincaré 猜想、手术理论、四维规范场论（Donaldson/Seiberg–Witten）对光滑结构的进一步揭示；Milnor 1962 Fields。
(4) 三问自测：问题 + 标准答案 + 评分点。三问分别是：为什么底空间是 S^4 而不是 S^6？为什么 λ=σ/8 mod 7 是良定义的？为什么 k=1 是标准 S^7 而 k=3 是异种？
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
    prompt = f"""你在为现代数学教学站写论文精读。论文是 Milnor 1956。
{FACT}
现在写 {sid} 这一节，标题必须是 <h3>{title}</h3>。
{brief}
写作要求：中文，具体、有年份/人名/定理名，不写空话；段落用 <p>，小标题用 <h4>；
公式用 $$...$$（display）或 $...$（inline），LaTeX 反斜杠正常写；
表格用 <div class="table-wrap"><table><thead><tr><th>...</th></tr></thead><tbody>...</tbody></table></div>；
不要输出 <html>/<body>，不要解释，只输出 HTML 片段。
再次强调：λ=σ/8 mod 7，W 是平行化 8-流形；禁止提 spin、p1、p2、mod 16、链接数；禁止自我怀疑式改写。"""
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
