# 🧪 Bioisostere Hub — 药化生物电子等排体工作台

面向药物化学（Medicinal Chemistry）人员打造的**生物电子等排体速查库、3D 出口向量叠合与先导化合物实时枚举工作台**。

- **176 组生物电子等排体 · 16 大药化母核家族**（112 组经典药化 + 44 组 🔥 2020–2025 前沿文献挖掘 + 20 组 💡 药化/有机/理论化学 AI 原创 De Novo 概念提案）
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
| `kb_denovo.py` | 7 组 AI 原创概念级提案（De Novo，待实验验证） |
| `geom3d.py` | RDKit ETKDGv3 + MMFF94 3D 构象生成与出口向量刚体对齐模块 |
| `build_hub.py` / `build_webapp.py` | 一键重新校验 SMILES、计算 Δ 性质与 3D 坐标、打包全套知识库与 `index.html` |

---

## 🔬 科学免责声明
- 知识库中所有 $\Delta c\log P$、$\Delta \text{TPSA}$、$\Delta F\text{sp}^3$ 与 3D 出口向量间距均基于 RDKit 在匹配模型骨架上计算所得，实际分子效应具有靶点与上下文依赖性。
- 第 16 类（`💡 AI原创概念提案`）为基于物理有机第一性原理的 de novo 设计构想，投入合成前建议完成 DFT 计算与化学/代谢稳定性验证。
