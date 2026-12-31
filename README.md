# 🧪 Bioisostere Hub — 药化生物电子等排体工作台

面向药物化学（Medicinal Chemistry）人员打造的**生物电子等排体速查库、3D 出口向量叠合与先导化合物实时枚举工作台**。

- **174 组生物电子等排体 · 16 大药化母核家族**，**无一条出处不可复核**（9 条查不到文献的已移入[隔离区](quarantine.md)）
- **每条都带证据等级与可点开的 DOI**（A 一手文献 / B 综述锚定 / C 存疑 / D 概念提案）；全部书目信息由 Crossref 解析，仓库里不手写一个卷期号
- **100% 离线可用的交互式单页应用**（`index.html`，内嵌 RDKit 渲染的 2D SVG 与 ETKDGv3 + MMFF94 3D 构象）
- **本地 RDKit 实时枚举引擎**（`server.py`：粘贴任意先导分子 SMILES $\to$ 实时生成候选分子 + PAINS/Brenk 结构警示 + 一键导出 `.SDF` / `.CSV`）
- **结构化知识库导出**：提供 `bioisostere_kb.xlsx`（3 工作表）、`bioisostere_kb.csv`（UTF-8 BOM）、`bioisostere_kb.md`（Notion/Wiki 友好）

---

## ✨ 核心功能

1. **双维度检索 + 场景预设**：按原官能团 × 优化目标多选过滤，内置 `CNS/BBB 穿透`、`降 hERG/调 pKa`、`拯救难溶砖粉`、`阻断代谢`、`3D 骨架跃迁破专利` 一键预设。
2. **交互式 3D 出口向量叠合（零 CDN 依赖）**：每组等排体均可点击 `🧊 3D` 打开可拖拽旋转的 3D 叠合视图，直观对比原基团与替换体的 `R1–R2` 出口间距（Å）。
3. **砌块查货与团队 SAR 沉淀**：每张卡片直连 PubChem / eMolecules / 毕得（Bidepharm）查货，支持本地收藏、团队项目笔记及 JSON 导出/导入共享。
4. **先导分子实时枚举 & SDF 导出**：运行本地 Python + RDKit 服务后，可贴入任意 SMILES 实时枚举，自动标注 PAINS/Brenk 结构警示，并导出可直接拖入 Schrödinger / MOE / DataWarrior / ChemDraw 的 `.sdf` 文件。

---

## 🚀 快速使用

### 方式一：零安装离线打开
直接双击打开根目录的 [`index.html`](index.html)（或开启本仓库的 **GitHub Pages** 直接在线访问）。

### 方式二：启动本地 RDKit 实时枚举引擎（推荐）
需本地 Python 环境已安装 `rdkit`：
```bash
python3 server.py
```
然后在浏览器访问：`http://127.0.0.1:8765`

### 方式三：从源码重建全套产物
```bash
python3 verify_refs.py    # 1. 把每个 DOI 拿到 Crossref 复核
python3 build_hub.py      # 2. 重算 Δ 性质 / 3D 构象，导出 csv / xlsx / md
python3 build_webapp.py   # 3. 打包 index.html
```
三个脚本的输出都落在仓库目录内，clone 下来即可重建（v2.0 的构建脚本把 `BASE_DIR`
写死在作者机器的一个 scratch 路径上，别人跑不通）。

---

## 📂 目录结构

| 文件 | 说明 |
| :--- | :--- |
| `index.html` | 交互式生物电子等排体工作台 v2.0（支持离线与在线双模式） |
| `server.py` | 本地 Python + RDKit 实时 SMILES 枚举、PAINS/Brenk 警示与 `.sdf` 导出服务 |
| `bioisostere_kb.xlsx` | 3 工作表 Excel 知识库（全库 + 优化目标决策矩阵 + 分类统计总览） |
| `bioisostere_kb.csv` / `.md` | CSV（UTF-8 BOM）与 Markdown 版知识库 |
| `kb_catalog.py` | 112 组经典药化生物电子等排体数据源 |
| `kb_literature_mined.py` | 44 组前沿文献挖掘数据源（*Nature*, *Nat. Commun.*, *Angew. Chem.*, *J. Med. Chem.* 等） |
| `kb_denovo.py` | 20 组 AI 原创概念级提案（De Novo，待实验验证） |
| `kb_curated_2026.py` | 7 组 2026 新增条目，全部 A 级：有一手文献、有 DOI、有公开合成路线 |
| `references.py` | **引文登记表 + 证据分级**：每条引文只存 DOI，书目信息一律不手写 |
| `quarantine.md` | 被移出主库的 9 条及其逐条理由（数据仍在 `kb_*.py`，可恢复） |
| `verify_refs.py` | **把每个 DOI 拿到 Crossref 复核**，解析出作者/期刊/年卷页写入 `references_resolved.json` |
| `test_kb.py` | 回归测试：封端正确性、SMILES 可解析、CSV 里每个 Δ 都能复算、证据等级完整 |
| `geom3d.py` | RDKit ETKDGv3 + MMFF94 3D 构象生成与出口向量刚体对齐模块 |
| `build_hub.py` / `build_webapp.py` | 一键重新校验 SMILES、计算 Δ 性质与 3D 坐标、打包全套知识库与 `index.html` |

---

## 🧾 证据分级（v2.1 新增）

**这个库里「算出来的」和「说出来的」不是一回事，卡片上分开标。**

| 等级 | 条目数 | 含义 |
| :---: | ---: | :--- |
| **A** | 27 | 一手文献直接报道该等排体的合成/物性/SAR，DOI 已用 Crossref 复核 |
| **B** | 127 | 权威综述收录该家族，但本库未锚定到报道它的一手文献 |
| **C** | **0** | 曾有 21 条；12 条查到一手文献已升级，9 条查不到的移入[隔离区](quarantine.md) |
| **D** | 20 | de novo 概念提案，无文献、未经实验验证 |

### 为什么要做这件事

v2.0 的引文层经不起核查，具体是三类问题：

1. **112 条出处是自动填充的占位符。** `build_hub.py` 曾对所有未标注条目
   `setdefault("reference", "Meanwell J. Med. Chem. / 经典药化文献")`，UI 却把它渲染在
   「📚 文献出处」下面——等于给 112 个从未建立出处的条目断言了出处。
2. **精确到卷期页、能被核验的引文只有 3 条，其中 2 条文章号是错的：**
   - `FLAT-13` 引 *Nat. Commun.* **2023, 14, 2418** → 实为 **14, 5608**（[10.1038/s41467-023-41298-3](https://doi.org/10.1038/s41467-023-41298-3)）
   - `FLAT-14` 引 *Angew. Chem. Int. Ed.* **2023, 62, e202305022** → 实为 **e202304246**（[10.1002/anie.202304246](https://doi.org/10.1002/anie.202304246)）
   - `FLAT-11` 的 *Nature* 2022, 611, 721–726 ✅ 正确
3. **`FLAT-19` 的引文属于另一个骨架。** 它引的 *Chem. Sci.* 2023 那篇
   （[Denisenko et al.](https://doi.org/10.1039/d3sc05121h)）报道的是 1,2-双环[2.1.1]**己烷** (BCHex)，
   不是本行的双环[3.1.1]**庚烷** (BCHep)。该行已降为 C 级并在卡片上写明。

### 怎么保证不再出错

`references.py` **只存 DOI**；作者、期刊、年、卷、页全部由 `verify_refs.py` 从 Crossref 解析。
没人手写书目信息，也就没人能写错卷期号。手写的书目会悄悄腐烂，DOI 要么解析得到要么解析不到。

```bash
python3 verify_refs.py           # 解析 + 复核，写入 references_resolved.json
python3 verify_refs.py --check   # 只复核：与缓存不一致就退出码非 0（可接 CI）
python3 verify_refs.py --offline # 无网络时只校验登记表自身一致性
```

---

## 🧹 v2.3：21 条 C 级全部清空

C 级的意思是「原引文无法复核」。这一轮对 21 条逐条做了专项文献检索，结果只有两种：
**查到一手文献就升级，查不到就移出主库**——不保留「大概有吧」的中间状态。

### 查到了：12 条升级

| 编号 | 等排体 | 锚定到 |
| :--- | :--- | :--- |
| `AMIDE-14` | 2-咪唑啉酮 | [Jackson, *J. Med. Chem.* 2023, 66, 16120](https://doi.org/10.1021/acs.jmedchem.3c01517) — 标题即「Imidazolone as an Amide Bioisostere」 |
| `PHOS-01` | 二氟亚甲基膦酸 | [Wei, *BMCL* 2002, 12, 2781](https://doi.org/10.1016/s0960-894x(02)00527-9)（Burke 组） |
| `PHOS-06` | 异噻唑烷酮 (IZD) | [Combs, *J. Med. Chem.* 2006, 49, 3774](https://doi.org/10.1021/jm0600904) |
| `FRNT-03` | 二甲基氧化膦 | [Huang, *J. Med. Chem.* 2016, 59, 4948](https://doi.org/10.1021/acs.jmedchem.6b00306) — 布加替尼发现论文 |
| `FRNT-06` | 硅烷二醇 | [Kim, *BMCL* 2002, 12, 3625](https://doi.org/10.1016/s0960-894x(02)00804-1)（Sieburth 组，对应 PDB 1Y3G） |
| `CAT-01` | 3-羟基-4-吡啶酮 | [Credille, *J. Med. Chem.* 2018, 61, 10206](https://doi.org/10.1021/acs.jmedchem.8b01363)（Cohen 组） |
| `CAT-04` | 8-羟基喹啉 | [Seo, *Inorg. Chem.* 2022, 61, 7631](https://doi.org/10.1021/acs.inorgchem.2c00891)（Cohen 组） |
| `CAT-05` | 邻氨基苯甲酰胺 | [Suzuki, *J. Med. Chem.* 1999, 42, 3001](https://doi.org/10.1021/jm980565u) — 恩替诺特/西达本胺谱系的源头 |
| `FRNT-01` | 磺酰亚胺酰胺 | [Chinthakindi, *Angew.* 2017, 56, 4100](https://doi.org/10.1002/anie.201610456)（综述 → B） |
| `FRNT-05` | 硼酸 | [Plescia, *EJMC* 2020, 195, 112270](https://doi.org/10.1016/j.ejmech.2020.112270)（综述 → B） |
| `FRNT-08` | BN-苯 | [PDB 3HH3](https://doi.org/10.2210/pdb3hh3/pdb) — 氮杂硼烷结合 T4 溶菌酶 L99A 腔，同组 3HH4 以苯为对照（结构证据 → B） |
| `FLAT-12` | 楔烷 | 只有会议摘要，无同行评议一手论文；锚定到 2025 苯环等排体全景综述 + Eaton 1970（→ B） |

顺带把 `ACID-08`（方酸）补到 [Soll, *BMCL* 1993, 3, 757](https://doi.org/10.1016/s0960-894x(01)81269-5)。

### 查不到：9 条移出主库

全部写进 [`quarantine.md`](quarantine.md)，逐条给了理由。数据仍在 `kb_*.py` 里，
日后找到出处即可恢复。几个典型：

- **`FLAT-19`**（1,2-BCHep）：原引文报道的是双环[2.1.1]**己烷**，专项检索也找不到 1,2-BCHep 的文献。
  要有文献支撑的邻位苯环等排体，用 `FLAT-07`（1,2-BCHex，A 级）。
- **`FLAT-16`**（1,2-BCP）：检索到的 BCP 文献**全部是 1,3-双取代**。
- **`PHOS-04`**（-OCH₂COOH）：最接近的 [Tong 1998](https://doi.org/10.1074/jbc.273.32.20238)
  讲的是 Ar-**CH₂**COOH，少一个氧，不是同一基团——**不拿近似文献冒充出处**。
- **`PHOS-05`**（氨磺酸酯）：氨磺酸酯文献都是硫酸酯酶/碳酸酐酶的不可逆弹头或锌结合基，
  不是「磷酸单酯等排体」这一用法。

UI 上的证据筛选钮现在由数据生成，空的等级不会再显示出一个点了没结果的按钮。

---

## ➕ v2.2 新增的 7 组等排体（全部 A 级）

补的是库里**结构性的空白**，不是凑数。每条都要求：一手文献报道了这个替换、DOI 能解析、化学做得出来。

| 编号 | 原基团 → 等排体 | 填的是什么空白 | 一手文献 |
| :--- | :--- | :--- | :--- |
| `ACID-21` | 羧酸 → **4-羟基-1,2,3-三氮唑** | 20 个羧酸等排体里没有一个是 click 一步可得的 | [Giraudo 2018](https://doi.org/10.1016/j.ejmech.2018.08.094) |
| `ALK-09` | 叔丁基 → **gem-二甲基甲醇** | 降脂性/体积改变比值最高的叔丁基替换（ΔMW +2.0，ΔcLogP −1.27） | [Chiodi 2026](https://doi.org/10.1021/acs.jmedchem.6c02769) |
| `ALK-10` | 叔丁基 → **3-CF₃-氧杂环丁烷-3-基** | CF₃ 压低环氧碱性，缓解氧杂环丁烷酸性开环 | [Mukherjee 2017](https://doi.org/10.1002/cmdc.201700333) |
| `RING-11` | **环戊烷** → 2,5-双环[2.1.1]己烷 | 全库此前对环戊烷一个替换都没有 | [Paul 2023](https://doi.org/10.1039/d3sc02695g) |
| `FLAT-21` | 间位苯环 → **3-氧杂双环[3.1.1]庚烷** | BCHep 间位几何 + 醚氧增溶 | [Dibchak 2025](https://doi.org/10.1002/anie.202505519) |
| `RING-12` | 哌啶 → **3-氟哌啶** | 把「氟的位置 = ΔpKa」做成可定量设计的规则 | [Morgenthaler 2007](https://doi.org/10.1002/cmdc.200700059) |
| `RING-13` | 吡咯烷 → **3,3-二氟氮杂环丁烷** | 一步把强碱性仲胺变近中性（降 hERG） | [Morgenthaler 2007](https://doi.org/10.1002/cmdc.200700059) |

### 顺带更正：一条「AI 原创提案」其实早已发表

`NOVEL-02`（3-氧杂双环[3.1.1]庚烷）此前标为「💡 AI 原创概念提案」，但 Dibchak 等
2025 年已在 *Angew. Chem. Int. Ed.* 报道了它作为间位苯环等排体。现已另建 `FLAT-21`
作为 A 级条目，`NOVEL-02` 保留并在卡片上写明这次更正。

`NOVEL-17`（3-二氟甲基氧杂环丁烷）本身仍无文献，但其三氟甲基类似物已发表（即 `ALK-10`），
所以它的合成可行性有旁证、设计思路并不新——卡片上也写明了。

### 另有 12 条升级为有一手文献

`ACID-12`（2,6-二氟苯酚 → [Qiu 1998](https://doi.org/10.1021/jm980435l)）、
`FLAT-07`（1,2-BCHex → [Denisenko 2023](https://doi.org/10.1039/d3sc05121h)，
即此前被 `FLAT-19` 错误挪用的那篇）、
`OH-05`/`HAL-12`（CF₂H → [Zafrani 2017](https://doi.org/10.1021/acs.jmedchem.6b01691)，
给出 Abraham A 参数，说明它是**亲脂性氢键供体**而不只是「小一号的 OH」）等。

---

## 🐛 v2.1 修正的计算错误：封端把 R 基封成了碳自由基

证据层核查过程中顺带发现的，比引文问题更严重，因为它影响的是**算出来的数**。

`cap_fragment()` 的 docstring 写的是「把哑原子替换成甲基」，实际没做到：

```python
atom.SetAtomicNum(6)      # 哑原子 -> 碳
atom.SetIsotope(0)        # 然后就没了
```

`[1*]` / `[2*]` 这种**方括号**哑原子在 RDKit 里带 `noImplicit=True`，所以只改原子序数得到的是
`[C]` —— 一个**不带任何氢的裸碳自由基**，不是 CH₃。而裸写的 `*` 恰好会补上氢，
所以所有单连接点条目（用 `*` 的）看起来都是对的——这正是它一直没被发现的原因。

受影响范围（176 行中）：

| 指标 | 受影响行数 | 最大偏差 |
| :--- | ---: | ---: |
| ΔcLogP | 57 | **0.71 log 单位** |
| ΔFsp³ | 52 | **0.334** |
| 3D 出口向量间距 | 52 | **0.95 Å** |
| ΔMW | 5 | 0.10 |
| ΔTPSA | 0 | — |

几个符号都翻了的例子：`KET-04` 亚砜 ΔcLogP 从 `+0.10` 变成 `-0.61`；
`KET-05` 磺酰亚胺从 `+0.39` 变成 `-0.31`；`LINK-02` 醚氧从 `-0.46` 变成 `-1.16`。

`geom3d.py` 的 3D 构象生成有**同一个**错误，所以出口向量叠合视图里那些连接子和
1,2-/1,4-取代环，此前是按自由基物种做的 ETKDGv3 + MMFF94 嵌入
（MMFF 根本无法对裸碳赋类型，会掉到 UFF）。两处都已修正。

`test_kb.py` 把这个错误钉死了：回滚修复后 6 项检查里有 3 项立刻失败。

```bash
python3 test_kb.py
```

---

## 🔬 科学免责声明
- 知识库中所有 $\Delta c\log P$、$\Delta \text{TPSA}$、$\Delta F\text{sp}^3$ 与 3D 出口向量间距均基于 RDKit 在匹配模型骨架上计算所得（176/176 条 SMILES 可解析、Δ 值可完全复算），实际分子效应具有靶点与上下文依赖性。
- **`pros` / `cons` / `success_case` / `failure_case` / `pka_note` 为模型批量生成的叙述，未逐条核对一手文献**，其中的具体数字（倍数、Å²、%）不应直接引用。卡片上用虚线框 + ⚠️ 标出。它们作为**假设**有用，作为**数据**不可用。
- 第 16 类（`💡 AI原创概念提案`）为基于物理有机第一性原理的 de novo 设计构想，投入合成前建议完成 DFT 计算与化学/代谢稳定性验证。
