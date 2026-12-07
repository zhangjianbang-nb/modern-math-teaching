# 写作指南（所有 subagent 必须逐条遵守）

项目：现代数学四支（代数几何 / 数论 / 拓扑 / PDE 与分析）离线教学站，L3，全站正文 ≥ 500 万可见字符。
运行目录：`/Users/whu/workspace/ai_workspace/modern-math-teaching-20261205`

## 0. 铁的纪律

1. **只写真实数学**。不得编造论文里不存在的定理、数字、实验。经典论文的定理陈述按公认版本写；
   近年论文只写摘要/引言能支撑的主张。无法确认的数值，写「论文未给出统一数值，这里给结构性说明」，
   不要伪造小数。
2. **每篇论文的 `verification` 统一写**：`Crossref DOI / arXiv 摘要页核验 2026-12-05；本讲义据摘要、引言与标准教科书表述重述，未逐行核对原文证明`。
   `read_level` 统一 `page_verified`。正文里不要自称「我读了全文」。
3. **禁止 Unicode 数学符号**。θ Σ − ∼ ⇒ ⟨⟩ 一律写成 `\theta \sum - \sim \Rightarrow \langle \rangle`，
   并包在 `$$...$$` 里。公式只认 KaTeX 可渲染的 `$$...$$`（display math），行内可用 `$...$`。
4. **表**必须带 `<thead>`（或 `<th>`），外面套 `<div class="table-wrap">`。
5. **图**只用占位符，由中央脚本注入；不要自己画 `<svg>`（故事 `art.svg` 除外）。
   占位符必须单独成行，且每篇正文恰好出现一次：
   - 论文 body1：`<!--FIG:pipeline-->`；body2：`<!--FIG:evidence-->`
   - 算法：`<!--FIG:flow-->`；理论：`<!--FIG:prereq-->`
   - 方向：`<!--FIG:map-->`；故事：`<!--FIG:story-map-->`
   - 全书：`<!--FIG:chapter-flow-->` 与 `<!--FIG:chapter-map-->`
   - 附录：`<!--FIG:structure-->`
6. **正文用 HTML 片段**，不要 `<html>/<head>/<body>`，不要 Markdown。允许 `<h3> <h4> <p> <ul> <ol> <li>
   <strong> <em> <blockquote> <div class="formula math"> <div class="table-wrap"> <table class="mini">`。
7. **字数按可见字符算**：标签不算，公式/表格里的字算。目标字数是最低线，不是上限；写不够就加机制、
   加对照、加失效条件、加走查，不许同义反复灌水。
8. **每个单元必须能回答三件事**：机制是什么、数字/定理在哪、什么条件下失效。
9. 输出文件写到 `content/out/<kind>/<id>/...`；不要改 `site/data/*.json`，不要跑 build/verify。
10. 每写完一个文件，用 `python3 -c "import json;json.load(open('...'))"` 自检 meta.json 可解析（仅 meta）。

## 1. 输出目录约定

```
content/out/papers/<paper-id>/meta.json       # 结构化字段（小，必须合法 JSON）
content/out/papers/<paper-id>/body1.html      # 第一至五节，约 15,000 字
content/out/papers/<paper-id>/body2.html      # 第六至十节，约 15,000 字
content/out/algorithms/<alg-id>/meta.json
content/out/algorithms/<alg-id>/body.html     # 约 25,000 字
content/out/theory/<theory-id>/meta.json
content/out/theory/<theory-id>/body.html      # 约 25,000 字
content/out/directions/<dir-id>/meta.json
content/out/directions/<dir-id>/body.html     # 约 40,000 字
content/out/stories/<story-id>/meta.json
content/out/stories/<story-id>/body.html      # 约 120,000 字（六幕拼接）
content/out/stories/<story-id>/art.svg        # 640×240 内联 SVG，贴故事场景
content/out/book/<chapter-id>/meta.json
content/out/book/<chapter-id>/body.html       # 约 150,000 字（四部分拼接）
content/out/assessments/<q-id>/meta.json
content/out/assessments/<q-id>/body.html      # 约 12,000 字
content/out/appendix/meta.json
content/out/appendix/body.html                # 约 225,000 字（15 节拼接）
content/out/pages/{summary,evolution,coverage}.json
```

## 2. 论文（47 篇，每篇 30,000 字，分两个文件）

读 `content/specs/papers.json` 里对应条目。`meta.json` 字段：

```json
{
  "id": "...", "title": "...", "title_zh": "...", "authors": ["..."],
  "year": 1955, "venue": "...", "type": "foundational|classic|recent|latest",
  "direction": "ag|nt|top|pa",
  "links": {"paper": "https://..."},
  "verified": true,
  "verification": "Crossref DOI / arXiv 摘要页核验 2026-12-05；本讲义据摘要、引言与标准教科书表述重述，未逐行核对原文证明",
  "read_level": "page_verified",
  "background": "≥120 字", "problem": "≥80 字", "core_idea": "≥100 字",
  "architecture": "≥100 字", "modules": ["≥3 个"],
  "pipeline": ["≥5 步，每步 8–20 字"],
  "formula": "$$...$$ 主公式",
  "variables": [{"sym": "...", "meaning": "..."}],
  "training": "≥80 字：本论文的“训练/证明/验证”目标与手段",
  "hyperparams": [{"name": "...", "value": "...", "role": "..."}],
  "walkthrough": "≥150 字带数字走查",
  "pseudocode": "证明或算法的伪代码，5–12 行",
  "experiments": {
    "datasets": ["验证对象/算例/数据集，≥1"],
    "baselines": ["经典结果/对比方法，≥1"],
    "results": "≥80 字：定理或数值证据",
    "ablations": "≥60 字：条件变化验证了什么",
    "limits": "≥60 字：证据的边界"
  },
  "innovation": ["≥3 条"], "strengths": ["≥2 条"], "limitations": ["≥3 条"],
  "future_work": ["≥2 条"], "impact": "≥100 字",
  "successors": ["存在的 paper id"],
  "summary": "≥120 字",
  "prereq": ["存在的 theory/paper id"],
  "order": 101,
  "diff_from_prev": "≥80 字",
  "self_check": ["≥3 问"],
  "figures": []
}
```

**数学论文的 `experiments` 适配**：`datasets` 写「验证对象/算例/数值实验对象」；`baselines` 写「经典定理/先前方法/对照构造」；
`results` 写「证明了什么定理、在什么假设下、给出什么估计」；`ablations` 写「去掉某个假设/改变维数/改变特征后结论如何变化」；
`limits` 写「定理不覆盖的情形」。不要硬造 benchmark 数字。

### body1.html（第一至五节，约 15,000 字）

结构：
```html
<h3>一、问题与历史背景</h3> ... ≥3,200 字
<h3>二、核心思想：把什么换成了什么</h3> ... ≥2,800 字
<h3>三、架构与数据流</h3> ... ≥3,400 字，含 ≥1 张表（模块/输入/输出/失败模式）
<!--FIG:pipeline-->
<h3>四、关键公式与变量</h3> ... ≥3,000 字，含 ≥2 个 $$...$$ 公式 + 变量表
<h3>五、带数字的走查</h3> ... ≥3,400 字，给具体数字一步步算
```
要求：body1 至少 **3 张带 thead 的表**、**3 个 $$ 公式**（含主公式复述）、1 个 pipeline 占位符。

### body2.html（第六至十节，约 15,000 字）

```html
<h3>六、定理/实验验证与证据链</h3> ... ≥3,200 字，含证据表
<!--FIG:evidence-->
<h3>七、与前序工作的差异</h3> ... ≥2,800 字，含对照表
<h3>八、创新、局限与失效条件</h3> ... ≥3,000 字，逐条列 ≥3 创新/≥3 局限/≥3 失效条件
<h3>九、技术影响与后续</h3> ... ≥2,600 字
<h3>十、三问自测与一句话总结</h3> ... ≥2,600 字
```
要求：body2 至少 **3 张表**、**3 个 $$ 公式**、1 个 evidence 占位符。

## 3. 算法（16 个，每个 25,000 字）

`meta.json` 字段：
```json
{"id":"...","name":"...","name_en":"...","year":1955,"direction":"ag","tier":"classic|recent",
 "problem":"≥80 字","idea":"≥80 字","how":"≥150 字","flow":["≥5 步"],
 "formula":"$$...$$","variables":[{"sym":"...","meaning":"..."}],
 "pros":["≥2"],"cons":["≥2"],"papers":["存在的 paper id"],"successors":["存在的 alg id"]}
```
`body.html` 结构（每节 ≥3,000 字，共 25,000）：
1. 问题与边界
2. 核心机制（含 2 个公式、1 张速查表）
3. 执行流程（≥5 步，含输入/输出/失败模式表）
<!--FIG:flow-->
4. 带数字走查（小例子逐步算）
5. 复杂度/正确性/稳定性分析（含表）
6. 与相邻算法的对照（含表）
7. 失效条件与调参（≥3 条）
8. 三问自测

## 4. 理论卡（15 张，每张 25,000 字）

`meta.json` 字段：
```json
{"id":"...","title":"...","direction":"...","prereq":["存在的 theory id"],
 "plain":"≥100 字","definition":"≥100 字","formula":"$$...$$",
 "variables":[{"sym":"...","meaning":"..."}],"derivation":"≥150 字",
 "example":"≥150 字带数字","pseudocode":"5–12 行","limits":["≥3"],
 "system_note":"可选","papers":["存在的 paper id"]}
```
`body.html` 结构（8 问，每问 ≥3,000 字）：
1. 人话版与直觉
2. 严格定义
3. 公式与变量
4. 推导/构造（含 2 个公式）
<!--FIG:prereq-->
5. 带数字例子
6. 与相邻概念的对照表
7. 失效条件与常见误用（≥3 条）
8. 三问自测

## 5. 方向（4 个，每个 40,000 字）

`meta.json` 字段：
```json
{"id":"ag","name":"代数几何","name_en":"Algebraic Geometry",
 "question":"≥80 字","why":"≥100 字","core_tech":["≥4"],"teams":["≥2"],
 "key_papers":["存在的 paper id"],"recent":"≥100 字","challenges":["≥3"],"related":["存在的方向 id"]}
```
`body.html` 结构（每节 ≥5,000 字）：
1. 这个方向在问什么（问题史）
2. 核心工具箱（含表：技术/解决什么/代价）
<!--FIG:map-->
3. 关键论文串讲（按 order，每篇 600–900 字，含表）
4. 2021–2026 前沿（含表：年份/突破/仍未解决）
5. 与其他方向的桥（含表）
6. 学习路线（先读什么、再读什么）
7. 开放问题与争议
8. 三问自测

## 6. 故事（4 个，每个 120,000 字，六幕）

`meta.json` 字段：
```json
{"id":"...","title":"...","scene":"≥150 字","roles":[{"role":"...","maps_to":"...","duty":"..."}],
 "plot":[{"act":"第一幕：...","text":"≥80 字"}],"mapping":[{"concept":"...","entity":"..."}],
 "boundaries":["≥2 条"],"covers":["≥2 个方向 id"]}
```
`body.html` 六幕，每幕 ≥20,000 字：
- 每幕是一个完整事件：任务、数字、瓶颈、转折、代价。
- 每幕至少 1 张表（人物/资源/时间账）和 1 个 `$$` 公式（把故事里的量写成数学）。
- 第三幕或第四幕放 `<!--FIG:story-map-->`。
- 结尾有「类比边界」小节，逐条写哪里不像。
- 故事要像小说，不要 PPT；对话、动作、具体数字。
- `art.svg`：640×240，画这个故事的核心场景（不是地图），带 3–5 个角色/物件和标题。

## 7. 全书（10 章，每章 150,000 字）

`meta.json` 字段：
```json
{"id":"ch01","label":"第一章","title":"...","en":"...","flow":["≥5 步"],"parts":["四部分标题"]}
```
`body.html` 四部分，每部分 ≥37,500 字，建议拆成 8 个 18,750 字的子节写：
1. 历史与问题（≥2 表）
2. 核心机制（≥3 公式、≥2 表）
<!--FIG:chapter-flow-->
3. 论文/算法串讲（≥3 表）
4. 争议、边界与未来（≥2 表）
<!--FIG:chapter-map-->
要求：全章 ≥8 张表、≥6 个 `$$` 公式；每部分都要有公式和表。

## 8. 考核题（51 道，每题 12,000 字）

`meta.json` 字段：
```json
{"id":"...","level":1,"module":"paper|theory|algo|story","ref":"存在的 id",
 "question":"≥30 字","answer":"≥30 字","explanation":"≥60 字",
 "key_points":["≥3"],"common_errors":["≥2"],"rubric":"满分 10：..."}
```
`body.html`：
1. 题目与背景（≥1,500 字）
2. 标准答案（≥2,000 字，含 1 个公式）
3. 逐步解析（≥3,000 字，含 2 个公式、1 张表）
4. 评分点与常见错误（≥2,000 字，含 1 张表）
5. 变式与延伸（≥2,000 字，含 1 个公式、2 张表）
要求：每题 **≥4 个 $$ 公式、≥4 张带 thead 的表**。

## 9. 附录（225,000 字，15 节）

`meta.json`：`{"id":"appendix","title":"...","note":"..."}`
`body.html` 15 节，每节 ≥15,000 字：
1. 现代数学年表（≥3 表）
2. 四支术语表（≥3 表）
3. 47 篇论文索引（≥3 表）
4. 16 个算法索引（≥2 表）
5. 15 张理论卡索引（≥2 表）
6. 符号表（≥2 表）
7. 阅读路线（≥2 表）
8. 常见误读（≥2 表）
9. 开放问题清单（≥2 表）
10. 人物与学派（≥2 表）
11. 教科书与参考书（≥2 表）
12. 数学写作规范（≥2 表）
13. 证明检查清单（≥2 表）
14. 数值实验清单（≥2 表）
15. 全站导航（≥2 表）
含 `<!--FIG:structure-->` 一次。

## 10. 单页 JSON

- `summary.json`：`sections(≥6, 每节 ≥800 字)/comparisons(≥3)/trends(≥5)/open_problems(≥5)/future(≥3)/learning_order(≥8)/external_review`。
- `evolution.json`：`timeline(≥20 条，覆盖 1895–2026，未来条目 outlook:true)/edges(≥25 条，type 合法)/external_review`。
- `coverage.json`：`searched`（google_scholar/semantic_scholar/arxiv/crossref/openalex/chatgpt/youtube，写真实状态与 fallback）、`covered_directions`（必须等于 ag/nt/top/pa）、`gaps(≥4)`、`limitations(≥80 字)`、`verified_at`。

## 11. 自检清单（写完每个单元）

- [ ] meta.json 能被 `json.load` 解析；必填字段齐全；id 与目录名一致。
- [ ] 正文 ≥ 目标字数；每节 ≥3,000 字（论文每节 ≥2,600）。
- [ ] 公式 ≥ 要求数量，全部 `$$...$$`，无 Unicode 数学符号。
- [ ] 表 ≥ 要求数量，全部带 `<thead>` 或 `<th>`。
- [ ] 占位符恰好一次，单独成行。
- [ ] 没有编造的数字/定理；不确定处写明「论文未给出」。
- [ ] 没有 `<script>`、外链图片、Markdown 残留。
- [ ] 读起来像讲义，不像 PPT：有因果、有数字、有失败条件。

## 12. 交付话术

写完在最终回复里报告：文件路径、每个文件字数（用 `wc -m`）、公式数、表数、占位符数。
不要声称「已通过 verify」——verify 由主控跑。
