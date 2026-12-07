#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generate the four 640x240 story illustrations as inline SVG (4 stages, clean labels)."""
import os

RUN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(RUN, "content", "out", "stories")

DEFS = """<defs>
<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">
  <stop offset="0" stop-color="#080d20"/><stop offset="0.55" stop-color="#141d3c"/><stop offset="1" stop-color="#241a35"/>
</linearGradient>
<linearGradient id="gold" x1="0" y1="0" x2="1" y2="0">
  <stop offset="0" stop-color="#ffd166"/><stop offset="1" stop-color="#f78c6b"/>
</linearGradient>
<radialGradient id="orb"><stop offset="0" stop-color="#fff6c8"/><stop offset="0.45" stop-color="#ffd166"/><stop offset="1" stop-color="#ffd166" stop-opacity="0"/></radialGradient>
<radialGradient id="glow"><stop offset="0" stop-color="#7ee8fa" stop-opacity="0.75"/><stop offset="1" stop-color="#7ee8fa" stop-opacity="0"/></radialGradient>
<radialGradient id="warm"><stop offset="0" stop-color="#f78c6b" stop-opacity="0.6"/><stop offset="1" stop-color="#f78c6b" stop-opacity="0"/></radialGradient>
</defs>"""

FONT = "PingFang SC,Microsoft YaHei,sans-serif"


def label(x, text, color="#cfe3ff", size=10):
    return (f'<text x="{x}" y="114" text-anchor="middle" font-size="{size}" fill="{color}" '
            f'font-family="{FONT}">{text}</text>')


def wrap(title, subtitle, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 240" role="img" aria-label="{title}">'
            + DEFS + '<rect width="640" height="240" fill="url(#sky)"/>'
            + f'<text x="24" y="30" font-size="17" font-weight="700" fill="#ffe9b0" font-family="{FONT}">{title}</text>'
            + f'<text x="24" y="50" font-size="10" fill="#9fb7d9" font-family="{FONT}">{subtitle}</text>'
            + body + '</svg>')


def windows(x, y, w, h, rows, cols, color="#ffd166"):
    out = []
    for r in range(rows):
        for c in range(cols):
            out.append(f'<rect x="{x + 8 + c * (w - 12) / cols:.1f}" y="{y + 8 + r * (h - 12) / rows:.1f}" '
                       f'width="3" height="4" fill="{color}" opacity="{0.4 + 0.12 * ((r + c) % 3)}"/>')
    return "".join(out)


def sheaf():
    b = ['<path d="M0 202 Q160 186 320 200 T640 196 L640 240 L0 240Z" fill="#0e162b"/>']
    # 1 city
    for x, w, h in [(44, 30, 66), (80, 34, 84), (118, 26, 54)]:
        b.append(f'<rect x="{x}" y="{202-h}" width="{w}" height="{h}" fill="#1c2a4a" stroke="#33507a"/>')
        b.append(windows(x, 202 - h, w, h, 4, 3))
    b.append(label(80, "环城"))
    # 2 cathedral
    b.append('<path d="M214 202 L214 150 Q240 122 266 150 L266 202Z" fill="#24345c" stroke="#4d6a9a"/>')
    b.append('<path d="M240 132 L240 112 M230 122 L250 122" stroke="#ffd166" stroke-width="2"/>')
    b.append(windows(222, 156, 36, 42, 3, 2, "#7ee8fa"))
    b.append(label(240, "概形大教堂"))
    # 3 customs gate
    b.append('<rect x="364" y="148" width="72" height="54" fill="#1a2747" stroke="#4d6a9a"/>')
    b.append('<path d="M378 202 L378 166 Q400 146 422 166 L422 202" fill="none" stroke="#ffd166" stroke-width="2"/>')
    b.append(label(400, "上同调海关"))
    # 4 prism tower
    b.append('<path d="M534 202 L560 128 L586 202Z" fill="#123646" stroke="#7ee8fa" stroke-width="1.5"/>')
    b.append('<path d="M560 128 L560 202" stroke="#7ee8fa" stroke-width="1" opacity="0.7"/>')
    b.append('<circle cx="560" cy="128" r="18" fill="url(#glow)"/>')
    for r in (16, 26, 36):
        b.append(f'<path d="M560 128 m{-r} 0 a{r} {r} 0 0 1 {2*r} 0" fill="none" stroke="#ffd166" stroke-width="1" opacity="{0.5-r/90:.2f}"/>')
    b.append(label(560, "棱镜塔"))
    # path + orb
    b.append('<path d="M92 196 C180 168 280 206 380 186 S500 172 548 190" fill="none" stroke="#ffd166" stroke-width="1.5" stroke-dasharray="5 6" opacity="0.85"/>')
    b.append('<circle cx="92" cy="196" r="20" fill="url(#orb)"/><circle cx="92" cy="196" r="5" fill="#fff6c8"/>')
    return wrap("小层的远行", "环城 → 概形大教堂 → 上同调海关 → 棱镜塔 → 朗兰兹电台", "".join(b))


def prime():
    b = ['<path d="M0 204 Q120 190 240 202 T480 196 T640 200 L640 240 L0 240Z" fill="#0d1828"/>']
    # book
    b.append('<path d="M44 202 L44 158 Q72 146 100 158 L100 202Z" fill="#2a3550" stroke="#5b7fb5"/>')
    b.append('<path d="M100 202 L100 158 Q128 146 156 158 L156 202Z" fill="#24304a" stroke="#5b7fb5"/>')
    b.append('<path d="M100 158 L100 202" stroke="#ffd166" stroke-width="1.5"/>')
    b.append('<text x="66" y="182" font-size="16" fill="#ffd166" font-family="serif">p</text>')
    b.append(label(100, "费马书页"))
    # factory
    b.append('<rect x="204" y="154" width="72" height="48" fill="#1d2a4a" stroke="#4d6a9a"/>')
    b.append('<path d="M204 154 L220 140 L220 154 L236 140 L236 154 L252 140 L252 154" fill="none" stroke="#7ee8fa" stroke-width="1.5"/>')
    b.append('<circle cx="228" cy="178" r="10" fill="none" stroke="#ffd166" stroke-width="2"/><circle cx="228" cy="178" r="3" fill="#ffd166"/>')
    b.append('<circle cx="252" cy="178" r="7" fill="none" stroke="#ffd166" stroke-width="2"/>')
    b.append(label(240, "模形式工厂"))
    # deformation ring
    b.append('<ellipse cx="400" cy="182" rx="34" ry="18" fill="none" stroke="#f78c6b" stroke-width="3"/>')
    b.append('<ellipse cx="400" cy="182" rx="20" ry="10" fill="none" stroke="#ffd166" stroke-width="2"/>')
    b.append('<circle cx="400" cy="182" r="5" fill="#ffd166"/>')
    b.append(label(400, "伽罗瓦变形环"))
    # theater
    b.append('<path d="M524 202 L524 152 L596 152 L596 202Z" fill="#3a2b52" stroke="#6b4f8a"/>')
    b.append('<path d="M524 152 Q560 128 596 152" fill="none" stroke="#ffd166" stroke-width="2"/>')
    b.append('<circle cx="560" cy="176" r="12" fill="url(#orb)"/>')
    b.append(label(560, "局部朗兰兹剧场"))
    # path + p
    b.append('<path d="M104 194 C190 166 290 206 390 184 S500 168 552 190" fill="none" stroke="#ffd166" stroke-width="1.5" stroke-dasharray="5 6"/>')
    b.append('<circle cx="104" cy="194" r="20" fill="url(#orb)"/><circle cx="104" cy="194" r="5" fill="#fff6c8"/>')
    return wrap("素数的接力", "费马书页 → 模形式工厂 → 变形环 → L-函数档案馆 → 局部朗兰兹剧场", "".join(b))


def manifold():
    b = []
    for x in range(0, 641, 40):
        b.append(f'<path d="M{x} 64 L{x} 240" stroke="#2c4a6b" stroke-width="0.5" opacity="0.3"/>')
    for y in range(64, 241, 30):
        b.append(f'<path d="M0 {y} L640 {y}" stroke="#2c4a6b" stroke-width="0.5" opacity="0.3"/>')
    # homology gate
    b.append('<path d="M44 202 L44 146 Q80 116 116 146 L116 202Z" fill="none" stroke="#7ee8fa" stroke-width="3"/>')
    b.append('<path d="M62 202 L62 154 Q80 134 98 154 L98 202" fill="none" stroke="#ffd166" stroke-width="1.5"/>')
    b.append(label(80, "同调海关"))
    # surgery
    b.append('<rect x="204" y="156" width="72" height="46" fill="#1d2a4a" stroke="#4d6a9a"/>')
    b.append('<path d="M216 180 L264 180 M240 164 L240 196" stroke="#f78c6b" stroke-width="3"/>')
    b.append('<circle cx="240" cy="180" r="16" fill="none" stroke="#ffd166" stroke-width="1.5" stroke-dasharray="4 4"/>')
    b.append(label(240, "手术车间"))
    # Ricci oven
    b.append('<rect x="364" y="152" width="72" height="50" rx="8" fill="#2b1b3d" stroke="#8a6bb5"/>')
    for i in range(3):
        b.append(f'<path d="M{372+i*10} 196 Q{388+i*10} 168 {404+i*10} 196" fill="none" stroke="#f78c6b" stroke-width="2"/>')
    b.append(label(400, "Ricci 流烤箱"))
    # cracked 4D cube
    b.append('<path d="M524 202 L524 154 L584 154 L584 202Z" fill="#1a2747" stroke="#f78c6b" stroke-width="2"/>')
    b.append('<path d="M524 154 L544 134 L604 134 L584 154" fill="none" stroke="#f78c6b" stroke-width="2"/>')
    b.append('<path d="M584 202 L604 182 L604 134" fill="none" stroke="#f78c6b" stroke-width="2"/>')
    b.append('<path d="M544 134 L544 182 L524 202 M544 182 L584 182 M562 142 L554 168 L572 182" fill="none" stroke="#ffd166" stroke-width="1.5"/>')
    b.append(label(560, "四维裂缝"))
    # blob
    b.append('<path d="M300 210 C288 198 302 188 316 192 C330 184 346 192 342 204 C350 214 330 220 316 214 C304 222 292 218 300 210Z" fill="#7ee8fa" opacity="0.5"/>')
    b.append('<circle cx="300" cy="210" r="20" fill="url(#glow)"/>')
    return wrap("橡皮泥宇宙", "庞加莱图纸 → 同调海关 → 手术车间 → Ricci 流 → 指标定理 → 四维裂缝", "".join(b))


def fluid():
    b = ['<path d="M0 202 Q80 188 160 202 T320 200 T480 202 T640 198 L640 240 L0 240Z" fill="#0b2236"/>']
    for y, op in ((210, 0.55), (222, 0.4), (234, 0.25)):
        b.append(f'<path d="M0 {y} Q80 {y-8} 160 {y} T320 {y} T480 {y} T640 {y}" fill="none" stroke="#2f6f8f" stroke-width="2" opacity="{op}"/>')
    # harbor
    b.append('<path d="M44 202 L44 158 L76 158 L76 202" fill="none" stroke="#5b7fb5" stroke-width="2"/>')
    b.append('<path d="M38 158 L82 158" stroke="#ffd166" stroke-width="2"/>')
    b.append('<path d="M50 202 Q60 190 70 202" fill="none" stroke="#7ee8fa" stroke-width="1.5"/>')
    b.append(label(80, "Leray 港口"))
    # lighthouse
    b.append('<path d="M224 202 L240 130 L256 202Z" fill="#2a3550" stroke="#7ee8fa"/>')
    b.append('<path d="M240 130 L212 119 M240 130 L268 119" stroke="#ffd166" stroke-width="1.5" opacity="0.7"/>')
    b.append('<circle cx="240" cy="130" r="14" fill="url(#orb)"/>')
    b.append(label(240, "奇异积分灯塔"))
    # storm
    b.append('<path d="M400 184 C368 168 428 148 448 168 C468 188 418 204 400 188 C382 174 412 160 432 172" fill="none" stroke="#f78c6b" stroke-width="3"/>')
    b.append('<circle cx="400" cy="184" r="30" fill="url(#warm)"/>')
    b.append(label(400, "凸积分风暴"))
    # Kerr black hole
    b.append('<ellipse cx="560" cy="182" rx="36" ry="13" fill="none" stroke="#ffd166" stroke-width="3"/>')
    b.append('<circle cx="560" cy="182" r="17" fill="#05060c" stroke="#f78c6b" stroke-width="2"/>')
    b.append('<ellipse cx="560" cy="182" rx="50" ry="19" fill="none" stroke="#7ee8fa" stroke-width="1" opacity="0.55"/>')
    b.append(label(560, "Kerr 稳定海湾"))
    # droplet
    b.append('<path d="M300 214 C292 204 296 194 304 190 C312 194 316 204 308 214Z" fill="#7ee8fa" opacity="0.8"/>')
    b.append('<circle cx="300" cy="208" r="16" fill="url(#glow)"/>')
    return wrap("方程的风暴", "Leray 港口 → 奇异积分灯塔 → CKN 气象站 → 凸积分 → Kakeya → Kerr 海湾", "".join(b))


def main():
    arts = {"story-sheaf": sheaf(), "story-prime": prime(),
            "story-manifold": manifold(), "story-fluid": fluid()}
    for sid, svg in arts.items():
        d = os.path.join(OUT, sid)
        os.makedirs(d, exist_ok=True)
        open(os.path.join(d, "art.svg"), "w", encoding="utf-8").write(svg)
        print(sid, len(svg))


if __name__ == "__main__":
    main()
