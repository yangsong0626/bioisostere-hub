#!/usr/bin/env python3
"""Generate the Bioisostere Hub v2.0 interactive web app (index.html).
Includes:
- A: Live SMILES Enumeration UI + PAINS/Brenk alerts + SDF/CSV export (connects to server.py, graceful offline fallback)
- B: Scenario Presets (CNS, hERG, Brick-Dust, Metabolism, 3D Scaffold Hop), Building-Block Sourcing Links, Team Notes & Favorites (JSON export/import)
- C: Zero-dependency Interactive 3D Exit-Vector Alignment Canvas Viewer for all 163 bioisosteres
"""

import json
from pathlib import Path

from references import NARRATIVE_DISCLAIMER, TIERS

# Outputs land next to this script, inside the repo, so a fresh clone rebuilds.
BASE_DIR = Path(__file__).resolve().parent
_hub_path = BASE_DIR / "hub_data.json"
if not _hub_path.exists():
    raise SystemExit("hub_data.json is missing — run `python3 build_hub.py` first.")
hub_json = _hub_path.read_text(encoding="utf-8")
TIERS_JSON = json.dumps(TIERS, ensure_ascii=False)
NARRATIVE_DISCLAIMER_JS = json.dumps(NARRATIVE_DISCLAIMER, ensure_ascii=False)

HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>药化生物电子等排体工作台 v2.0 · Bioisostere Hub</title>
<style>
  :root {
    --bg: #f4f6f9;
    --surface: #ffffff;
    --surface-2: #f8fafc;
    --border: #e2e8f0;
    --text: #0f172a;
    --text-muted: #475569;
    --text-light: #64748b;
    --primary: #1d4ed8;
    --primary-soft: #eff6ff;
    --primary-border: #bfdbfe;
    --green-bg: #ecfdf5;
    --green-text: #047857;
    --amber-bg: #fffbeb;
    --amber-text: #b45309;
    --red-bg: #fef2f2;
    --red-text: #b91c1c;
    --purple-bg: #f5f3ff;
    --purple-text: #6d28d9;
    --radius: 12px;
    --shadow: 0 1px 3px rgba(15, 23, 42, 0.06), 0 1px 2px rgba(15, 23, 42, 0.04);
    --shadow-md: 0 6px 18px rgba(15, 23, 42, 0.08);
  }
  * { box-sizing: border-box; }
  body {
    margin: 0;
    font-family: -apple-system, BlinkMacSystemFont, "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", "Segoe UI", Roboto, sans-serif;
    background: var(--bg);
    color: var(--text);
    line-height: 1.5;
  }
  header {
    background: linear-gradient(135deg, #0f172a 0%, #1e3a5f 100%);
    color: #fff;
    padding: 18px 28px 0;
    box-shadow: 0 2px 10px rgba(15, 23, 42, 0.15);
  }
  .header-top {
    max-width: 1440px;
    margin: 0 auto;
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
    padding-bottom: 14px;
  }
  .brand h1 {
    margin: 0;
    font-size: 20px;
    font-weight: 700;
    display: flex;
    align-items: center;
    gap: 10px;
  }
  .brand p { margin: 4px 0 0; font-size: 12.8px; color: #cbd5e1; }
  .header-stats { display: flex; flex-wrap: wrap; gap: 8px; font-size: 12px; align-items: center; }
  .stat-pill {
    background: rgba(255, 255, 255, 0.12);
    border: 1px solid rgba(255, 255, 255, 0.18);
    padding: 4px 11px;
    border-radius: 999px;
    color: #f1f5f9;
  }
  .engine-pill {
    padding: 4px 11px;
    border-radius: 999px;
    font-weight: 600;
    font-size: 12px;
  }
  .engine-online { background: rgba(16, 185, 129, 0.22); border: 1px solid #34d399; color: #a7f3d0; }
  .engine-offline { background: rgba(148, 163, 184, 0.2); border: 1px solid rgba(203, 213, 225, 0.35); color: #e2e8f0; }

  .tabs { max-width: 1440px; margin: 0 auto; display: flex; gap: 6px; flex-wrap: wrap; }
  .tab-btn {
    background: transparent;
    border: none;
    color: #cbd5e1;
    font-size: 14px;
    font-weight: 600;
    padding: 11px 18px;
    cursor: pointer;
    border-bottom: 3px solid transparent;
    transition: all 0.15s;
  }
  .tab-btn:hover { color: #fff; }
  .tab-btn.active {
    color: #fff;
    border-bottom-color: #60a5fa;
    background: rgba(255, 255, 255, 0.06);
    border-radius: 8px 8px 0 0;
  }

  main { max-width: 1440px; margin: 20px auto 90px; padding: 0 24px; }
  .tab-panel { display: none; }
  .tab-panel.active { display: block; }

  /* Preset Bar */
  .preset-bar {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 8px;
    margin-bottom: 14px;
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 10px 16px;
    box-shadow: var(--shadow);
  }
  .preset-chip {
    border: 1px solid var(--border);
    background: #fff;
    color: var(--text);
    padding: 5px 12px;
    border-radius: 8px;
    font-size: 12.5px;
    font-weight: 600;
    cursor: pointer;
    transition: all 0.15s;
  }
  .preset-chip:hover { border-color: var(--primary); color: var(--primary); background: var(--primary-soft); }
  .preset-chip.active { background: var(--primary); border-color: var(--primary); color: #fff; }

  /* Filter Panel */
  .filter-panel {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 14px 18px;
    box-shadow: var(--shadow);
    margin-bottom: 18px;
  }
  .filter-row { display: flex; flex-wrap: wrap; align-items: center; gap: 7px; margin-bottom: 10px; }
  .filter-row:last-child { margin-bottom: 0; }
  .filter-label { font-size: 12px; font-weight: 700; color: var(--text-muted); min-width: 72px; }
  .pill {
    border: 1px solid var(--border);
    background: var(--surface-2);
    color: var(--text-muted);
    padding: 4px 11px;
    border-radius: 999px;
    font-size: 12px;
    cursor: pointer;
    transition: all 0.15s;
    user-select: none;
  }
  .pill:hover { border-color: #94a3b8; color: var(--text); }
  .pill.active { background: var(--primary); border-color: var(--primary); color: #fff; font-weight: 600; }
  .pill.goal-pill.active { background: #0f766e; border-color: #0f766e; }

  .search-controls {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    align-items: center;
    padding-top: 10px;
    border-top: 1px dashed var(--border);
  }
  .search-input {
    flex: 1;
    min-width: 220px;
    padding: 8px 13px;
    border: 1px solid var(--border);
    border-radius: 8px;
    font-size: 13px;
    outline: none;
  }
  .search-input:focus { border-color: var(--primary); box-shadow: 0 0 0 3px rgba(29, 78, 216, 0.1); }
  select.sort-select {
    padding: 7px 11px;
    border: 1px solid var(--border);
    border-radius: 8px;
    background: #fff;
    font-size: 12.5px;
    color: var(--text);
  }
  .btn-ghost {
    padding: 6px 11px;
    border: 1px solid var(--border);
    border-radius: 8px;
    background: #fff;
    color: var(--text-muted);
    font-size: 12px;
    cursor: pointer;
  }
  .btn-ghost:hover { background: var(--surface-2); color: var(--text); }
  .result-count { font-size: 12.5px; color: var(--text-light); margin-left: auto; font-weight: 600; }

  /* Cards Grid */
  .cards-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(420px, 1fr));
    gap: 16px;
  }
  @media (max-width: 520px) { .cards-grid { grid-template-columns: 1fr; } }
  .card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    box-shadow: var(--shadow);
    display: flex;
    flex-direction: column;
    overflow: hidden;
    transition: box-shadow 0.15s, border-color 0.15s;
  }
  .card:hover { box-shadow: var(--shadow-md); border-color: #cbd5e1; }
  .card.selected { border-color: var(--primary); box-shadow: 0 0 0 2px rgba(29, 78, 216, 0.18); }
  .card-head {
    padding: 10px 14px;
    border-bottom: 1px solid var(--border);
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 6px;
    background: var(--surface-2);
  }
  .card-head-left { display: flex; align-items: center; gap: 6px; flex-wrap: wrap; }
  .card-head-right { display: flex; align-items: center; gap: 5px; }
  .id-tag {
    font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
    font-size: 11px;
    font-weight: 700;
    color: var(--primary);
    background: var(--primary-soft);
    padding: 2px 7px;
    border-radius: 5px;
  }
  .cat-tag { font-size: 11px; font-weight: 600; color: var(--text-muted); background: #e2e8f0; padding: 2px 7px; border-radius: 5px; }
  .sa-tag { font-size: 11px; padding: 2px 6px; border-radius: 5px; font-weight: 600; }
  .sa-易 { background: var(--green-bg); color: var(--green-text); }
  .sa-中 { background: var(--amber-bg); color: var(--amber-text); }
  .sa-难 { background: var(--red-bg); color: var(--red-text); }

  .icon-btn {
    border: 1px solid var(--border);
    background: #fff;
    color: var(--text-muted);
    font-size: 11.5px;
    padding: 3px 8px;
    border-radius: 6px;
    cursor: pointer;
    transition: all 0.15s;
  }
  .icon-btn:hover { border-color: var(--primary); color: var(--primary); }
  .icon-btn.active { background: var(--primary); border-color: var(--primary); color: #fff; }
  .icon-btn.starred { background: #fef3c7; border-color: #f59e0b; color: #b45309; font-weight: 700; }
  .icon-btn.has-note { background: #ecfdf5; border-color: #10b981; color: #047857; font-weight: 600; }

  .card-title { padding: 11px 14px 5px; font-size: 14.5px; font-weight: 700; color: var(--text); }
  .card-title .arrow { color: var(--primary); margin: 0 5px; }

  .struct-box { display: grid; grid-template-columns: 1fr 24px 1fr; align-items: center; padding: 4px 12px 6px; gap: 4px; }
  .mol-pane {
    background: #fcfdff;
    border: 1px solid #eef2f7;
    border-radius: 8px;
    display: flex;
    flex-direction: column;
    align-items: center;
    padding: 3px 4px 5px;
  }
  .mol-pane svg { max-width: 100%; height: auto; display: block; }
  .mol-caption {
    font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
    font-size: 10px;
    color: var(--text-light);
    max-width: 165px;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
  }
  .struct-arrow { text-align: center; font-size: 16px; font-weight: 700; color: var(--primary); }

  .delta-strip { display: flex; flex-wrap: wrap; gap: 5px; padding: 4px 14px 8px; }
  .delta-badge {
    font-size: 11px;
    font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
    padding: 2px 7px;
    border-radius: 5px;
    background: var(--surface-2);
    border: 1px solid var(--border);
    color: var(--text-muted);
  }
  .delta-badge.good { background: var(--green-bg); border-color: #a7f3d0; color: var(--green-text); font-weight: 600; }
  .delta-badge.warn { background: var(--red-bg); border-color: #fecaca; color: var(--red-text); font-weight: 600; }
  .delta-badge.info { background: var(--purple-bg); border-color: #ddd6fe; color: var(--purple-text); font-weight: 600; }

  .card-body { padding: 0 14px 12px; font-size: 12.4px; display: flex; flex-direction: column; gap: 7px; flex: 1; }
  .goal-tags { display: flex; flex-wrap: wrap; gap: 4px; }
  .goal-chip { font-size: 10.8px; background: #f0fdfa; color: #0f766e; border: 1px solid #99f6e4; padding: 1px 7px; border-radius: 999px; }
  .meta-line { color: var(--text-muted); font-size: 12px; }
  .meta-line strong { color: var(--text); }
  .tradeoff-box { border-radius: 7px; padding: 6px 9px; font-size: 12px; }
  .pros-box { background: var(--green-bg); color: #065f46; }
  .cons-box { background: var(--amber-bg); color: #92400e; }
  .case-box {
    background: var(--surface-2);
    border-left: 3px solid var(--primary);
    padding: 6px 9px;
    font-size: 11.8px;
    color: var(--text-muted);
    border-radius: 0 6px 6px 0;
  }
  .case-success {
    background: #f0fdf4;
    border-left: 3px solid #16a34a;
    padding: 6px 9px;
    font-size: 11.8px;
    color: #14532d;
    border-radius: 0 6px 6px 0;
  }
  .case-failure {
    background: #fff1f2;
    border-left: 3px solid #e11d48;
    padding: 6px 9px;
    font-size: 11.8px;
    color: #881337;
    border-radius: 0 6px 6px 0;
  }

  /* --- Evidence layer: computed facts must not look like asserted ones --- */
  .drug-strip {
    margin: 10px 0 4px;
    padding: 10px 12px;
    background: #fffdf5;
    border: 1px solid #fde68a;
    border-radius: 8px;
  }
  .drug-strip-head { font-size: 12px; color: #92400e; margin-bottom: 8px; }
  .drug-strip-head .key { margin-left: 10px; font-weight: 600; white-space: nowrap; }
  .drug-strip-head .sw { display: inline-block; width: 9px; height: 9px; border-radius: 2px;
                         margin-right: 3px; vertical-align: baseline; }
  .sw-carrier { background: #fdcc54; }
  .sw-parent  { background: #9ec7fd; }
  .drug-role { font-size: 10px; color: #6b7280; }
  .drug-card.role-parent { border-color: #dbeafe; background: #fbfdff; }
  .drug-strip-note { display: block; color: #a16207; font-size: 11px; margin-top: 2px; font-weight: 400; }
  .drug-row { display: flex; flex-wrap: wrap; gap: 10px; }
  .drug-card {
    margin: 0;
    background: #fff;
    border: 1px solid #fef3c7;
    border-radius: 6px;
    padding: 4px 6px 2px;
    flex: 0 1 auto;
  }
  .drug-card svg { display: block; max-width: 100%; height: auto; }
  .drug-card figcaption {
    display: flex; align-items: baseline; gap: 6px; justify-content: center;
    font-size: 11px; padding: 2px 0 4px;
  }
  .drug-name { font-weight: 700; color: #1f2937; }
  .drug-id { color: #2563eb; text-decoration: none; font-family: ui-monospace, monospace; }
  .drug-id:hover { text-decoration: underline; }

  .narrative-group {
    border: 1px dashed #cbd5e1;
    border-radius: 7px;
    padding: 6px;
    display: flex;
    flex-direction: column;
    gap: 5px;
    background: #fcfcfd;
  }
  .narrative-head {
    font-size: 10.5px;
    font-weight: 700;
    color: #92400e;
    background: #fffbeb;
    border-radius: 4px;
    padding: 3px 6px;
    cursor: help;
  }
  .tier-badge {
    font-size: 10px;
    font-weight: 800;
    border-radius: 4px;
    padding: 2px 6px;
    letter-spacing: .02em;
    cursor: help;
    white-space: nowrap;
  }
  .tier-A { background: #dcfce7; color: #15803d; }
  .tier-B { background: #e0f2fe; color: #0369a1; }
  .tier-C { background: #fef3c7; color: #b45309; }
  .tier-D { background: #ede9fe; color: #7c3aed; }
  .evidence-box {
    border: 1px solid var(--border);
    border-left-width: 3px;
    border-radius: 0 7px 7px 0;
    padding: 6px 9px;
    font-size: 11px;
    color: #475569;
    display: flex;
    flex-direction: column;
    gap: 4px;
    background: #f8fafc;
  }
  .evidence-A { border-left-color: #15803d; }
  .evidence-B { border-left-color: #0369a1; }
  .evidence-C { border-left-color: #b45309; background: #fffbeb; }
  .evidence-D { border-left-color: #7c3aed; background: #faf5ff; }
  .evidence-head { display: flex; align-items: center; gap: 6px; }
  .evidence-label { font-size: 10.5px; font-weight: 700; color: #334155; }
  .cite-row { display: flex; flex-direction: column; gap: 1px; }
  .cite-row a { color: #1d4ed8; text-decoration: none; font-weight: 600; font-size: 11px; }
  .cite-row a:hover { text-decoration: underline; }
  .cite-title { font-size: 10.2px; color: #64748b; line-height: 1.35; }
  .cite-none { font-style: italic; color: #92400e; }
  .evidence-note {
    font-size: 10.5px;
    line-height: 1.5;
    color: #475569;
    border-top: 1px dotted #cbd5e1;
    padding-top: 4px;
  }
  .tier-legend {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    font-size: 11px;
    color: #475569;
    padding: 8px 2px 0;
  }
  .tier-legend > span { display: flex; align-items: center; gap: 4px; }
  .note-drawer {
    margin-top: 4px;
    background: #f0fdf4;
    border: 1px solid #bbf7d0;
    border-radius: 8px;
    padding: 8px;
  }
  .note-drawer textarea {
    width: 100%;
    min-height: 54px;
    border: 1px solid #cbd5e1;
    border-radius: 6px;
    padding: 6px 8px;
    font-size: 12px;
    font-family: inherit;
    resize: vertical;
  }

  .card-foot {
    padding: 8px 14px;
    border-top: 1px solid var(--border);
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 6px;
    background: #fafbfc;
  }
  .sourcing-links { display: flex; gap: 5px; flex-wrap: wrap; align-items: center; }
  .src-link {
    font-size: 11px;
    color: #475569;
    text-decoration: none;
    background: #fff;
    border: 1px solid #cbd5e1;
    padding: 2px 7px;
    border-radius: 5px;
    transition: all 0.15s;
  }
  .src-link:hover { border-color: var(--primary); color: var(--primary); background: var(--primary-soft); }
  .copy-btn {
    border: 1px solid var(--primary-border);
    background: var(--primary-soft);
    color: var(--primary);
    font-size: 11.8px;
    font-weight: 600;
    padding: 4px 10px;
    border-radius: 7px;
    cursor: pointer;
    transition: all 0.15s;
  }
  .copy-btn:hover { background: var(--primary); color: #fff; }
  .btn-3d {
    border: 1px solid #c4b5fd;
    background: #f5f3ff;
    color: #6d28d9;
    font-size: 11.5px;
    font-weight: 600;
    padding: 3px 8px;
    border-radius: 6px;
    cursor: pointer;
  }
  .btn-3d:hover { background: #6d28d9; color: #fff; }

  /* Matrix Table */
  .matrix-card { background: var(--surface); border: 1px solid var(--border); border-radius: var(--radius); overflow: hidden; box-shadow: var(--shadow); }

  /* ---- liability index ---- */
  .lia-intro { max-width: 1000px; margin: 0 auto 22px; }
  .lia-intro h2 { font-size: 26px; margin: 0 0 10px; letter-spacing: -0.4px; }
  .lia-intro p { color: #475569; font-size: 14.4px; line-height: 1.75; margin: 0 0 10px; }
  .lia-warn { background: #fffbeb; border: 1px solid #fcd34d; border-radius: 10px;
              padding: 12px 15px; font-size: 13.4px !important; color: #78350f !important; }
  .g-measured { background:#dcfce7; color:#14532d; border:1px solid #86efac;
                border-radius:5px; padding:1px 6px; font-weight:700; font-size:12.2px; }
  .g-computed { background:#dbeafe; color:#1e3a8a; border:1px solid #93c5fd;
                border-radius:5px; padding:1px 6px; font-weight:700; font-size:12.2px; }
  .g-claimed  { background:#f1f5f9; color:#475569; border:1px solid #cbd5e1;
                border-radius:5px; padding:1px 6px; font-weight:700; font-size:12.2px; }
  .lia-grid { max-width: 1440px; margin: 0 auto; display: grid;
              grid-template-columns: repeat(auto-fill, minmax(330px, 1fr)); gap: 16px; }
  .lia-card { background: var(--surface); border: 1px solid var(--border);
              border-radius: var(--radius); padding: 17px 19px; box-shadow: var(--shadow);
              cursor: pointer; transition: transform .12s, box-shadow .12s, border-color .12s; }
  .lia-card:hover { transform: translateY(-2px); border-color: #94a3b8;
                    box-shadow: 0 6px 20px rgba(15,23,42,.10); }
  .lia-card.sel { border-color: var(--accent); box-shadow: 0 0 0 3px rgba(37,99,235,.14); }
  .lia-card h3 { margin: 0 0 6px; font-size: 16.5px; }
  .lia-card .arrives { color: #64748b; font-size: 12.8px; line-height: 1.6; margin-bottom: 11px; }
  .lia-bars { display: flex; gap: 5px; flex-wrap: wrap; align-items: center; }
  .lia-nocalc { margin-top: 10px; font-size: 12px; color: #b45309; font-weight: 700; }
  .lia-detail { max-width: 1440px; margin: 22px auto 0; background: var(--surface);
                border: 1px solid var(--border); border-radius: var(--radius);
                padding: 20px 22px; box-shadow: var(--shadow); }
  .lia-detail .caveat { background:#fff7ed; border-left:4px solid #fb923c;
                        padding:12px 15px; border-radius:0 8px 8px 0; color:#7c2d12;
                        font-size:13.2px; line-height:1.72; margin-bottom: 18px; }
  .lia-bucket-h { font-size:14.4px; font-weight:800; margin:18px 0 9px;
                  display:flex; align-items:center; gap:9px; }
  .lia-rows { display:grid; grid-template-columns:repeat(auto-fill,minmax(300px,1fr)); gap:9px; }
  .lia-row { border:1px solid var(--border); border-radius:9px; padding:10px 12px;
             font-size:13px; cursor:pointer; background:#fff; }
  .lia-row:hover { border-color:#94a3b8; background:#f8fafc; }
  .lia-row .rid { font-family: var(--mono); font-size:11.4px; color:#64748b; }
  .lia-row .rnm { font-weight:700; margin:2px 0 3px; }
  .lia-row .rwhy { color:#475569; font-size:12px; font-family: var(--mono); }
  .lia-row.conflict { border-color:#f87171; background:#fef2f2; }
  .lia-row .rconf { color:#b91c1c; font-size:12px; margin-top:4px; font-weight:600; }
  .lia-more { margin-top:10px; }
  .lia-more summary { cursor:pointer; color:#475569; font-size:13px; font-weight:700; }
  table.data-table { width: 100%; border-collapse: collapse; font-size: 13px; }
  table.data-table th { background: #f1f5f9; text-align: left; padding: 12px 14px; font-weight: 700; border-bottom: 1px solid var(--border); }
  table.data-table td { padding: 12px 14px; border-bottom: 1px solid var(--border); vertical-align: top; }
  table.data-table tr:last-child td { border-bottom: none; }
  .swap-list { display: flex; flex-wrap: wrap; gap: 6px; }
  .swap-pill { background: var(--primary-soft); color: var(--primary); border: 1px solid var(--primary-border); padding: 3px 9px; border-radius: 6px; font-size: 12px; font-weight: 500; }

  /* Lead Enumeration Tab */
  .live-panel {
    background: linear-gradient(180deg, #ffffff 0%, #f8fafc 100%);
    border: 1px solid var(--primary-border);
    border-radius: var(--radius);
    padding: 16px 20px;
    margin-bottom: 18px;
    box-shadow: var(--shadow);
  }
  .live-row { display: flex; flex-wrap: wrap; gap: 10px; align-items: center; margin-top: 10px; }
  .live-input {
    flex: 1;
    min-width: 280px;
    padding: 10px 14px;
    border: 1px solid #cbd5e1;
    border-radius: 8px;
    font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
    font-size: 13px;
  }
  .btn-run {
    background: var(--primary);
    color: #fff;
    border: none;
    border-radius: 8px;
    padding: 10px 18px;
    font-size: 13.5px;
    font-weight: 700;
    cursor: pointer;
  }
  .btn-run:hover { background: #1e40af; }
  .btn-run:disabled { opacity: 0.55; cursor: not-allowed; }
  .alert-ok { background: var(--green-bg); color: var(--green-text); border: 1px solid #a7f3d0; padding: 2px 7px; border-radius: 5px; font-size: 11px; font-weight: 600; }
  .alert-warn { background: var(--red-bg); color: var(--red-text); border: 1px solid #fecaca; padding: 2px 7px; border-radius: 5px; font-size: 11px; font-weight: 600; }

  .lead-switcher { display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 14px; }
  .lead-btn {
    padding: 8px 14px;
    border-radius: 9px;
    border: 1px solid var(--border);
    background: var(--surface);
    cursor: pointer;
    font-size: 13px;
    font-weight: 600;
    color: var(--text-muted);
    box-shadow: var(--shadow);
  }
  .lead-btn.active { background: var(--primary); color: #fff; border-color: var(--primary); }
  .parent-banner {
    background: var(--surface);
    border: 1px solid var(--primary-border);
    border-radius: var(--radius);
    padding: 14px 18px;
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 18px;
    margin-bottom: 16px;
    box-shadow: var(--shadow);
  }
  .parent-svg { background: #fcfdff; border: 1px solid var(--border); border-radius: 10px; padding: 6px; }
  .parent-info { flex: 1; min-width: 260px; }
  .parent-info h2 { margin: 0 0 6px; font-size: 16.5px; }
  .parent-info p { margin: 0 0 8px; font-size: 12.8px; color: var(--text-muted); }
  .smiles-code { font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 12px; background: #f1f5f9; padding: 4px 8px; border-radius: 6px; word-break: break-all; }
  .analog-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(315px, 1fr)); gap: 15px; }
  .analog-card { background: var(--surface); border: 1px solid var(--border); border-radius: var(--radius); box-shadow: var(--shadow); display: flex; flex-direction: column; overflow: hidden; }
  .analog-svg { display: flex; justify-content: center; padding: 8px 8px 4px; background: #fcfdff; }
  .analog-metrics { display: grid; grid-template-columns: repeat(2, 1fr); gap: 5px; padding: 6px 14px; font-size: 11.8px; }
  .metric-cell { background: var(--surface-2); border: 1px solid var(--border); border-radius: 6px; padding: 4px 7px; font-family: ui-monospace, SFMono-Regular, Menlo, monospace; }

  /* Compare Bar & Modals */
  .compare-bar {
    position: fixed; bottom: 18px; left: 50%; transform: translateX(-50%);
    background: #0f172a; color: #fff; padding: 10px 18px; border-radius: 999px;
    box-shadow: 0 10px 30px rgba(15, 23, 42, 0.35);
    display: none; align-items: center; gap: 12px; z-index: 50; font-size: 13px;
  }
  .compare-bar.show { display: flex; }
  .compare-bar button { border: none; border-radius: 999px; padding: 6px 14px; font-size: 12.5px; font-weight: 600; cursor: pointer; }
  .btn-primary-sm { background: #3b82f6; color: #fff; }
  .btn-clear-sm { background: rgba(255,255,255,0.16); color: #fff; }

  .modal-backdrop {
    position: fixed; inset: 0; background: rgba(15, 23, 42, 0.6);
    display: none; align-items: center; justify-content: center; z-index: 100; padding: 18px;
  }
  .modal-backdrop.show { display: flex; }
  .modal { background: #fff; border-radius: 14px; max-width: 1140px; width: 100%; max-height: 90vh; overflow: auto; box-shadow: 0 20px 50px rgba(0,0,0,0.28); }
  .modal-head { padding: 13px 20px; border-bottom: 1px solid var(--border); display: flex; justify-content: space-between; align-items: center; position: sticky; top: 0; background: #fff; z-index: 5; }
  .modal-body { padding: 16px 20px; }

  /* 3D Viewer Canvas */
  .viewer3d-wrap {
    display: grid;
    grid-template-columns: 1fr 290px;
    gap: 16px;
    align-items: start;
  }
  @media (max-width: 820px) { .viewer3d-wrap { grid-template-columns: 1fr; } }
  .canvas-box {
    background: radial-gradient(circle at 50% 45%, #1e293b 0%, #0f172a 100%);
    border-radius: 12px;
    position: relative;
    overflow: hidden;
    border: 1px solid #334155;
  }
  #canvas3d { display: block; width: 100%; height: 430px; cursor: grab; }
  #canvas3d:active { cursor: grabbing; }
  .canvas-hint {
    position: absolute; bottom: 10px; left: 12px; font-size: 11.5px; color: #94a3b8;
    background: rgba(15, 23, 42, 0.72); padding: 4px 10px; border-radius: 999px; pointer-events: none;
  }
  .v3d-side {
    background: var(--surface-2);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 14px;
    font-size: 12.6px;
    display: flex;
    flex-direction: column;
    gap: 10px;
  }

  .toast {
    position: fixed; top: 20px; right: 20px; background: #0f172a; color: #fff;
    padding: 9px 16px; border-radius: 8px; font-size: 13px; opacity: 0;
    pointer-events: none; transition: opacity 0.2s; z-index: 200;
  }
  .toast.show { opacity: 1; }
</style>
</head>
<body>

<header>
  <div class="header-top">
    <div class="brand">
      <h1>🧪 药化生物电子等排体工作台 v2.0 · Bioisostere Hub</h1>
      <p><span id="subtitleCount">…</span> 组等排体全库（含 20 组理论化学/药化原创）· 按问题索引 · 3D 出口向量叠合 · 场景预设与砌块查货 · 本地 RDKit 实时 SMILES 枚举 &amp; SDF 导出</p>
    </div>
    <div class="header-stats" id="headerStats"></div>
  </div>
  <div class="tabs">
    <button class="tab-btn active" data-tab="liability">⚠️ 按问题查</button>
    <button class="tab-btn" data-tab="explorer">📚 等排体速查库</button>
    <button class="tab-btn" data-tab="matrix">🎯 优化目标决策矩阵</button>
    <button class="tab-btn" data-tab="lead">⚡ 先导分子实时枚举 &amp; SDF</button>
  </div>
</header>

<main>
  <!-- TAB 1: Explorer -->
  <section id="tab-liability" class="tab-panel active">
    <div class="lia-intro">
      <h2>你的分子怎么了？</h2>
      <p>
        这个库原本按官能团分类归档 —— 那是<strong>收东西</strong>的顺序，不是<strong>找东西</strong>的顺序。
        没有人会先想到「我需要一个羧酸等排体」；想到的是「这玩意儿四分钟就清光了」、
        「logD 4.2 下不来」、「三个稠合芳环，什么都不溶」。官能团是你<em>愿意改</em>的东西，
        不是你<em>要查</em>的东西。
      </p>
      <p class="lia-warn">
        每一项下面，每一行都标了<strong>凭什么挂在这儿</strong>，而且这个等级是<strong>推导出来的、不是手写的</strong>：
        <span class="g-measured">实测</span>＝它引的论文里有这一项的实测数字；
        <span class="g-computed">本库可复算</span>＝本库自己的 RDKit 差值支持它、方向也对、谁都能重算；
        <span class="g-claimed">仅为声称</span>＝只有作者写的「优化目标」这么说。
        排序永远是实测在前。<strong>八项里有五项本库根本算不了</strong>，那五项会直说。
      </p>
    </div>
    <div class="lia-grid" id="liabilityGrid"></div>
    <div id="liabilityDetail"></div>
  </section>

  <section id="tab-explorer" class="tab-panel">
    <!-- Upgrade B: One-Click MedChem Scenario Presets + Team Notes Sync -->
    <div class="preset-bar">
      <span style="font-size:12px;font-weight:700;color:#475569;">快捷场景预设：</span>
      <button class="preset-chip" data-preset="cns">🧠 CNS / BBB 穿透</button>
      <button class="preset-chip" data-preset="herg">❤️ 降 hERG / 调 pKa</button>
      <button class="preset-chip" data-preset="solubility">💧 拯救难溶“砖粉”</button>
      <button class="preset-chip" data-preset="metab">🛡️ 阻断代谢软点</button>
      <button class="preset-chip" data-preset="scaffold">🚀 3D 骨架跃迁破专利</button>
      <button class="preset-chip" data-preset="starred">⭐ 收藏 / 有团队笔记</button>
      <div style="margin-left:auto;display:flex;gap:6px;flex-wrap:wrap;">
        <button class="btn-ghost" id="exportNotesBtn">📤 导出团队笔记</button>
        <button class="btn-ghost" id="importNotesBtn">📥 导入团队笔记</button>
        <input type="file" id="importNotesFile" accept=".json" style="display:none" />
      </div>
    </div>

    <div class="filter-panel">
      <div class="filter-row" id="catFilters"><span class="filter-label">原官能团：</span></div>
      <div class="filter-row" id="goalFilters"><span class="filter-label">优化目标：</span></div>
      <div class="search-controls">
        <input id="searchInput" class="search-input" type="text" placeholder="搜索名称、SMILES、文献作者/期刊、经典药物或团队笔记（如 Mykhailiuk、Nature、BCHep、磷酸）..." />
        <span class="pill" id="frontierToggle" style="border-color:#f59e0b;color:#b45309;background:#fffbeb;">🔥 前沿文献</span>
        <span class="pill" id="denovoToggle" style="border-color:#8b5cf6;color:#6d28d9;background:#f5f3ff;">💡 AI原创提案</span>
        <span id="tierPills" style="display:contents;"></span>
        <select id="sortSelect" class="sort-select">
          <option value="default">排序：默认分组</option>
          <option value="clogp_asc">ΔcLogP 从低到高（降脂优先）</option>
          <option value="tpsa_asc">ΔTPSA 从低到高（透膜优先）</option>
          <option value="fsp3_desc">ΔFsp³ 从高到低（逃离平面优先）</option>
          <option value="sa_asc">合成难度：易 → 难</option>
        </select>
        <button class="btn-ghost" id="resetFiltersBtn">重置</button>
        <button class="copy-btn" id="exportFilteredKbBtn">⬇ 导出筛选 CSV</button>
        <span class="result-count" id="resultCount"></span>
      </div>
    </div>
    <div class="cards-grid" id="cardsGrid"></div>
  </section>

  <!-- TAB 2: Matrix -->
  <section id="tab-matrix" class="tab-panel">
    <div class="matrix-card">
      <table class="data-table">
        <thead>
          <tr>
            <th style="width:22%">药化优化目标</th>
            <th style="width:42%">首选生物电子等排体策略</th>
            <th style="width:26%">常见避坑与 Trade-off</th>
            <th style="width:10%">快捷筛选</th>
          </tr>
        </thead>
        <tbody id="matrixBody"></tbody>
      </table>
    </div>
  </section>

  <!-- TAB 3: Live Enumeration & Pre-computed Demos -->
  <section id="tab-lead" class="tab-panel">
    <!-- Upgrade A: Live RDKit SMILES Enumeration Box -->
    <div class="live-panel">
      <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;">
        <div>
          <strong style="font-size:15px;">⚡ 实时先导化合物生物电子等排体枚举（RDKit 70 条双向规则 + PAINS/Brenk 结构警示）</strong>
          <div id="liveEngineHint" style="font-size:12.2px;color:#475569;margin-top:2px;"></div>
        </div>
        <button class="btn-ghost" id="copyServerCmdBtn">📋 复制本地引擎启动命令</button>
      </div>
      <div class="live-row">
        <input id="liveSmilesInput" class="live-input" type="text" value="CC(C)Cc1ccc(C(C)C(=O)O)cc1" placeholder="粘贴任意先导化合物 SMILES（例如布洛芬、塞来昔布、厄洛替尼）..." />
        <button class="btn-run" id="runLiveEnumBtn">⚡ 实时枚举</button>
      </div>
      <div class="live-row" style="margin-top:8px;">
        <span style="font-size:12px;font-weight:600;color:#64748b;">快速填入示例：</span>
        <span class="pill" data-example-smi="CC(C)Cc1ccc(C(C)C(=O)O)cc1">布洛芬 (Ibuprofen)</span>
        <span class="pill" data-example-smi="Cc1ccc(-c2cc(C(F)(F)F)nn2-c2ccc(S(N)(=O)=O)cc2)cc1">塞来昔布 (Celecoxib)</span>
        <span class="pill" data-example-smi="COCCOc1cc2ncnc(Nc3cccc(C#C)c3)c2cc1OCCOC">厄洛替尼 (Erlotinib)</span>
        <span class="pill" data-example-smi="COc1ccc(C(=O)Nc2ccc(Cl)cc2)cc1">芳基酰胺先导物</span>
        <span class="pill" data-example-smi="COc1ccc2c(c1)c(CC(=O)O)c(C)n2C(=O)c1ccc(Cl)cc1">吲哚美辛 (Indomethacin)</span>
      </div>
    </div>

    <div class="lead-switcher" id="leadSwitcher"></div>
    <div id="parentBanner"></div>
    <div class="filter-panel" style="padding:11px 16px">
      <div class="filter-row" style="margin-bottom:0; justify-content:space-between;">
        <div style="display:flex; flex-wrap:wrap; gap:7px; align-items:center;" id="leadCatFilters">
          <span class="filter-label">替换类别：</span>
        </div>
        <div style="display:flex; gap:8px; align-items:center; flex-wrap:wrap;">
          <select id="leadSortSelect" class="sort-select">
            <option value="default">排序：默认</option>
            <option value="clogp_asc">cLogP 从低到高</option>
            <option value="fsp3_desc">Fsp³ 从高到低</option>
            <option value="qed_desc">QED 从高到低</option>
          </select>
          <button class="copy-btn" id="exportLeadSdfBtn">⬇ 导出 .SDF（对接/ChemDraw）</button>
          <button class="copy-btn" id="exportLeadCsvBtn">⬇ 导出 .CSV</button>
        </div>
      </div>
    </div>
    <div class="analog-grid" id="analogGrid"></div>
  </section>
</main>

<!-- Floating Compare Bar -->
<div class="compare-bar" id="compareBar">
  <span id="compareCountText">已选 0 个等排体</span>
  <button class="btn-primary-sm" id="openCompareBtn">并排对比</button>
  <button class="btn-clear-sm" id="clearCompareBtn">清空</button>
</div>

<!-- Side-by-Side Compare Modal -->
<div class="modal-backdrop" id="compareModal">
  <div class="modal">
    <div class="modal-head">
      <strong>⚖️ 生物电子等排体并排对比</strong>
      <button class="btn-ghost" id="closeCompareBtn">关闭</button>
    </div>
    <div class="modal-body" id="compareModalBody"></div>
  </div>
</div>

<!-- Upgrade C: Interactive 3D Exit-Vector Alignment Modal -->
<div class="modal-backdrop" id="modal3d">
  <div class="modal" style="max-width:980px;">
    <div class="modal-head">
      <strong id="modal3dTitle">🧊 3D 出口向量叠合视图（ETKDGv3 + MMFF94）</strong>
      <button class="btn-ghost" id="close3dBtn">关闭</button>
    </div>
    <div class="modal-body">
      <div class="viewer3d-wrap">
        <div class="canvas-box">
          <canvas id="canvas3d" width="640" height="430"></canvas>
          <div class="canvas-hint">🖱 拖拽旋转 · 滚轮缩放 · 虚线为 R1–R2 出口向量间距</div>
        </div>
        <div class="v3d-side" id="v3dSide"></div>
      </div>
    </div>
  </div>
</div>

<div class="toast" id="toast">已复制到剪贴板</div>

<script>
const HUB_DATA = __HUB_DATA_JSON__;
const TIERS = __TIERS_JSON__;
const NARRATIVE_DISCLAIMER = __NARRATIVE_DISCLAIMER__;

/* --- Evidence layer -------------------------------------------------------
   Every A/B citation below was resolved from a DOI against Crossref by
   verify_refs.py. Nothing bibliographic is hand-typed in this repo. Tier C
   means the original citation could not be reproduced -- go check it yourself
   before you put the molecule in a deck. */
function renderCaseStructures(item) {
  const list = item.case_structures || [];
  if (!list.length) return '';
  const cards = list.map(d => `
    <figure class="drug-card role-${d.role}">
      <div class="drug-pic">${d.svg}</div>
      <figcaption>
        <span class="drug-name">${d.name}</span>
        <a class="drug-id" href="https://www.ebi.ac.uk/chembl/compound_report_card/${d.chembl_id}/"
           target="_blank" rel="noopener" title="在 ChEMBL 查看该化合物">${d.chembl_id}</a>
        <span class="drug-role">${d.role === 'carrier' ? '含等排体' : '母体 · 含原基团'}</span>
      </figcaption>
    </figure>`).join('');
  const hasParent = list.some(d => d.role === 'parent');
  return `
    <div class="drug-strip">
      <div class="drug-strip-head">案例药物结构
        <span class="key"><i class="sw sw-carrier"></i>本行等排体</span>
        ${hasParent ? '<span class="key"><i class="sw sw-parent"></i>被替换掉的原基团</span>' : ''}
        <span class="drug-strip-note">结构取自 ChEMBL，高亮由 RDKit 子结构匹配确定。
          案例里提到、但两个基团都不含的药不会画在这里——那种关联结构不支持。</span>
      </div>
      <div class="drug-row">${cards}</div>
    </div>`;
}

function tierBadge(tier) {
  const t = TIERS[tier];
  if (!t) return '';
  return `<span class="tier-badge tier-${tier}" title="${t.label}：${t.desc}">证据 ${tier}</span>`;
}

function renderEvidence(item) {
  const t = TIERS[item.evidence_tier] || {};
  const cites = (item.citations || []);
  const links = cites.length
    ? cites.map(c => `<div class="cite-row"><a href="${c.url}" target="_blank" rel="noopener">${c.citation}</a>`
        + `<span class="cite-title">${c.title}</span></div>`).join('')
    : '<div class="cite-row cite-none">本库未锚定到可复核的一手文献</div>';
  const note = item.evidence_note
    ? `<div class="evidence-note">${item.evidence_note}</div>` : '';
  return `
    <div class="evidence-box evidence-${item.evidence_tier}">
      <div class="evidence-head">
        ${tierBadge(item.evidence_tier)}
        <span class="evidence-label">${t.label || ''}</span>
      </div>
      ${links}
      ${note}
    </div>`;
}

const STORAGE_KEY = 'bioisostere_hub_team_state_v2';
function loadTeamState() {
  try {
    const raw = localStorage.getItem(STORAGE_KEY);
    if (raw) return JSON.parse(raw);
  } catch (e) {}
  return { starred: {}, notes: {} };
}
function saveTeamState() {
  try { localStorage.setItem(STORAGE_KEY, JSON.stringify(teamState)); } catch (e) {}
}
let teamState = loadTeamState();

const state = {
  category: 'ALL',
  goals: new Set(),
  preset: null,
  search: '',
  sort: 'default',
  frontierOnly: false,
  denovoOnly: false,
  tiers: new Set(),
  compareIds: [],
  openNoteIds: new Set(),
  activeLeadKey: HUB_DATA.demos[0].key,
  leadCat: 'ALL',
  leadSort: 'default',
  liveDemo: null,
  engineOnline: false,
  apiBase: '',
};

const ALL_GOALS = ['降cLogP', '提水溶性', '提透膜性/BBB', '阻断代谢', '逃离平面/提Fsp3', '调pKa/降hERG', '去除HBD', '专利突破'];
const SA_ORDER = { '易': 1, '中': 2, '难': 3 };

function showToast(msg) {
  const t = document.getElementById('toast');
  t.textContent = msg;
  t.classList.add('show');
  setTimeout(() => t.classList.remove('show'), 2100);
}

function copyText(text, label = 'SMILES') {
  navigator.clipboard.writeText(text).then(() => showToast(`已复制 ${label}`)).catch(() => {
    const ta = document.createElement('textarea');
    ta.value = text;
    document.body.appendChild(ta);
    ta.select();
    document.execCommand('copy');
    ta.remove();
    showToast(`已复制 ${label}`);
  });
}

function fmtDelta(val, digits = 2) {
  const num = Number(val);
  return (num >= 0 ? '+' : '') + num.toFixed(digits);
}

function cleanSmiForSearch(smi) {
  // Replace dummy atoms with H (remove * / [1*] / [2*]) for commercial building-block lookup
  return smi.replace(/\[\d+\*\]/g, '').replace(/\*/g, '').replace(/\(\)/g, '');
}

async function checkLocalEngine() {
  const candidates = window.location.protocol.startsWith('http')
    ? ['']
    : ['http://127.0.0.1:8765'];
  for (const base of candidates) {
    try {
      const resp = await fetch(`${base}/api/health`, { signal: AbortSignal.timeout(1500) });
      if (resp.ok) {
        const j = await resp.json();
        if (j.ok) {
          state.engineOnline = true;
          state.apiBase = base;
          renderHeaderStats(j.rdkit);
          updateLiveHint(j.rdkit);
          return;
        }
      }
    } catch (e) {}
  }
  state.engineOnline = false;
  renderHeaderStats(null);
  updateLiveHint(null);
}

function renderHeaderStats(rdkitVer) {
  const frontierCnt = HUB_DATA.kb.filter(x => x.is_frontier).length;
  const denovoCnt = HUB_DATA.kb.filter(x => x.is_denovo).length;
  const tierCnt = { A: 0, B: 0, C: 0, D: 0 };
  HUB_DATA.kb.forEach(x => { if (tierCnt[x.evidence_tier] !== undefined) tierCnt[x.evidence_tier]++; });
  const engHtml = state.engineOnline
    ? `<span class="engine-pill engine-online">🟢 RDKit ${rdkitVer} 实时引擎在线</span>`
    : `<span class="engine-pill engine-offline">⚪ 离线模式（可启动 server.py 实时枚举）</span>`;
  document.getElementById('headerStats').innerHTML = `
    <span class="stat-pill">收录：${HUB_DATA.kb.length} 组（16 大类）</span>
    <span class="stat-pill">🔥 前沿：${frontierCnt}</span>
    <span class="stat-pill">💡 AI原创：${denovoCnt}</span>
    <span class="stat-pill" title="A 一手文献 / B 综述锚定 / C 存疑 / D 概念提案">证据 A${tierCnt.A} · B${tierCnt.B} · C${tierCnt.C} · D${tierCnt.D}</span>
    ${engHtml}
  `;
  document.getElementById('frontierToggle').textContent = `🔥 前沿文献 (${frontierCnt})`;
  document.getElementById('denovoToggle').textContent = `💡 AI原创提案 (${denovoCnt})`;
}

function updateLiveHint(rdkitVer) {
  const el = document.getElementById('liveEngineHint');
  const btn = document.getElementById('runLiveEnumBtn');
  if (state.engineOnline) {
    el.innerHTML = `<span style="color:#047857;font-weight:600;">🟢 本地 RDKit ${rdkitVer} 引擎已连接</span> — 输入任意先导分子 SMILES 即可实时枚举并导出 SDF。`;
    btn.disabled = false;
  } else {
    el.innerHTML = `<span style="color:#b45309;">⚪ 当前为离线单文件模式（可正常浏览预置案例）。</span> 如需实时输入任意 SMILES 枚举与导出 SDF，请在终端运行 <code>python3 server.py</code> 后刷新页面。`;
    btn.disabled = false;
  }
}

function initTabs() {
  document.querySelectorAll('.tab-btn').forEach(btn => {
    btn.addEventListener('click', () => {
      document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
      document.querySelectorAll('.tab-panel').forEach(p => p.classList.remove('active'));
      btn.classList.add('active');
      document.getElementById('tab-' + btn.dataset.tab).classList.add('active');
    });
  });
}

/* The rest of this file interpolates KB text straight into innerHTML. That has
   held because every string is authored in this repository, but the liability
   index also prints row names next to grades, so it escapes. */
function esc(v) {
  return String(v == null ? '' : v)
    .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;');
}

/* ===== Liability index: enter with the problem, not the functional group ===== */
const GRADE_META = {
  measured: { cls: 'g-measured', label: '实测',
              blurb: '它引的那篇论文里，有这一项的实测数字。' },
  computed: { cls: 'g-computed', label: '本库可复算',
              blurb: '本库自己的 RDKit 差值支持它、方向也对，谁都能从 SMILES 重算一遍。' },
  claimed:  { cls: 'g-claimed',  label: '仅为声称',
              blurb: '只有写这一行的人填的「优化目标」这么说。没有实测，本库也算不了。' },
};

function goToRow(rowId) {
  document.querySelector('.tab-btn[data-tab="explorer"]').click();
  const box = document.getElementById('searchInput');
  box.value = rowId;
  state.search = rowId.toLowerCase();
  renderCards();
  window.scrollTo({ top: 0, behavior: 'smooth' });
}

function liaRowCard(r) {
  const item = HUB_DATA.kb.find(x => x.id === r.id);
  if (!item) return '';
  const conf = r.conflict
    ? `<div class="rconf">⚠ ${esc(r.conflict)}</div>` : '';
  const why = r.why && r.grade === 'computed'
    ? `<div class="rwhy">${esc(r.why)}</div>` : '';
  return `<div class="lia-row${r.conflict ? ' conflict' : ''}" data-go="${r.id}">
    <div class="rid">${r.id} · ${item.evidence_tier} 级</div>
    <div class="rnm">${esc(item.original_name)} → ${esc(item.replacement_name)}</div>
    ${why}${conf}
  </div>`;
}

function renderLiabilityGrid() {
  const host = document.getElementById('liabilityGrid');
  host.innerHTML = HUB_DATA.liabilities.map(l => {
    const c = l.counts;
    const bars = [
      c.measured ? `<span class="g-measured">实测 ${c.measured}</span>` : '',
      c.computed ? `<span class="g-computed">可复算 ${c.computed}</span>` : '',
      c.claimed  ? `<span class="g-claimed">声称 ${c.claimed}</span>`   : '',
    ].filter(Boolean).join('');
    const nocalc = l.not_a_property
      ? '<div class="lia-nocalc">⚠ 这不是分子的性质 —— 本库无任何专利数据</div>'
      : (!l.computable && !c.measured
          ? '<div class="lia-nocalc">⚠ 本库既算不了、也没有实测</div>'
          : (!l.computable ? '<div class="lia-nocalc">⚠ 本库算不了这一项，只有实测档可信</div>' : ''));
    return `<div class="lia-card" data-lia="${l.id}">
      <h3>${esc(l.name)}</h3>
      <div class="arrives">${esc(l.arrives_as)}</div>
      <div class="lia-bars">${bars}</div>
      ${nocalc}
    </div>`;
  }).join('');
  host.querySelectorAll('[data-lia]').forEach(el =>
    el.addEventListener('click', () => renderLiabilityDetail(el.dataset.lia)));
}

function renderLiabilityDetail(liaId) {
  const l = HUB_DATA.liabilities.find(x => x.id === liaId);
  document.querySelectorAll('.lia-card').forEach(c =>
    c.classList.toggle('sel', c.dataset.lia === liaId));

  const groups = { measured: [], computed: [], claimed: [] };
  l.rows.forEach(r => groups[r.grade].push(r));

  let body = '';
  ['measured', 'computed'].forEach(g => {
    if (!groups[g].length) return;
    const m = GRADE_META[g];
    body += `<div class="lia-bucket-h"><span class="${m.cls}">${m.label} ${groups[g].length}</span>
               <span style="font-weight:500;color:#64748b;font-size:12.8px">${m.blurb}</span></div>
             <div class="lia-rows">${groups[g].map(liaRowCard).join('')}</div>`;
  });
  if (groups.claimed.length) {
    const m = GRADE_META.claimed;
    body += `<details class="lia-more"><summary>${m.label}：还有 ${groups.claimed.length} 行 —— ${m.blurb}（点开）</summary>
      <div class="lia-rows" style="margin-top:10px">${groups.claimed.map(liaRowCard).join('')}</div></details>`;
  }
  if (!l.rows.length) body = '<p style="color:#64748b">本库这一项下没有任何行。</p>';

  document.getElementById('liabilityDetail').innerHTML = `<div class="lia-detail">
    <h3 style="margin:0 0 4px;font-size:19px">${esc(l.name)}</h3>
    <p style="color:#64748b;font-size:13.4px;margin:0 0 14px">${esc(l.arrives_as)}</p>
    <div class="caveat">${l.caveat.replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>')}</div>
    ${body}
  </div>`;
  document.querySelectorAll('#liabilityDetail [data-go]').forEach(el =>
    el.addEventListener('click', () => goToRow(el.dataset.go)));
  document.getElementById('liabilityDetail').scrollIntoView({ behavior: 'smooth', block: 'start' });
}

function renderTierPills() {
  const counts = {};
  HUB_DATA.kb.forEach(x => { counts[x.evidence_tier] = (counts[x.evidence_tier] || 0) + 1; });
  const host = document.getElementById('tierPills');
  host.innerHTML = Object.keys(TIERS)
    .filter(t => counts[t])          // never offer a filter that returns nothing
    .map(t => {
      const c = TIERS[t].color;
      return `<span class="pill tier-pill" data-tier="${t}" title="${TIERS[t].desc}"`
           + ` style="border-color:${c};color:${c};">证据 ${t} ${TIERS[t].label} (${counts[t]})</span>`;
    }).join('');
  host.querySelectorAll('.tier-pill').forEach(el => {
    el.addEventListener('click', () => {
      const t = el.dataset.tier;
      if (state.tiers.has(t)) state.tiers.delete(t); else state.tiers.add(t);
      el.style.filter = state.tiers.has(t) ? 'brightness(0.86) saturate(1.5)' : '';
      el.style.fontWeight = state.tiers.has(t) ? '800' : '';
      renderCards();
    });
  });
}

function renderFilters() {
  const cats = ['ALL', ...new Set(HUB_DATA.kb.map(x => x.category))];
  const catWrap = document.getElementById('catFilters');
  catWrap.innerHTML = '<span class="filter-label">原官能团：</span>' + cats.map(c => {
    const cnt = c === 'ALL' ? HUB_DATA.kb.length : HUB_DATA.kb.filter(x => x.category === c).length;
    return `<span class="pill ${state.category === c ? 'active' : ''}" data-cat="${c}">${c === 'ALL' ? '全部' : c} (${cnt})</span>`;
  }).join('');
  catWrap.querySelectorAll('.pill').forEach(el => {
    el.addEventListener('click', () => {
      state.category = el.dataset.cat;
      renderFilters();
      renderCards();
    });
  });

  const goalWrap = document.getElementById('goalFilters');
  goalWrap.innerHTML = '<span class="filter-label">优化目标：</span>' + ALL_GOALS.map(g => `
    <span class="pill goal-pill ${state.goals.has(g) ? 'active' : ''}" data-goal="${g}">${g}</span>
  `).join('');
  goalWrap.querySelectorAll('.pill').forEach(el => {
    el.addEventListener('click', () => {
      const g = el.dataset.goal;
      if (state.goals.has(g)) state.goals.delete(g);
      else state.goals.add(g);
      renderFilters();
      renderCards();
    });
  });
}

function matchesPreset(item) {
  if (!state.preset) return true;
  if (state.preset === 'cns') return (item.goals.includes('提透膜性/BBB') || item.goals.includes('去除HBD')) && item.delta_tpsa <= 15;
  if (state.preset === 'herg') return item.goals.includes('调pKa/降hERG');
  if (state.preset === 'solubility') return item.delta_clogp <= -0.4 || item.delta_fsp3 >= 0.25 || item.goals.includes('提水溶性');
  if (state.preset === 'metab') return item.goals.includes('阻断代谢');
  if (state.preset === 'scaffold') return item.goals.includes('逃离平面/提Fsp3') && item.goals.includes('专利突破');
  if (state.preset === 'starred') return !!teamState.starred[item.id] || !!(teamState.notes[item.id] && teamState.notes[item.id].trim());
  return true;
}

function getFilteredKB() {
  const q = state.search.trim().toLowerCase();
  let list = HUB_DATA.kb.filter(item => {
    if (!matchesPreset(item)) return false;
    if (state.frontierOnly && !item.is_frontier) return false;
    if (state.denovoOnly && !item.is_denovo) return false;
    if (state.tiers.size && !state.tiers.has(item.evidence_tier)) return false;
    if (state.category !== 'ALL' && item.category !== state.category) return false;
    for (const g of state.goals) {
      if (!item.goals.includes(g)) return false;
    }
    if (q) {
      const note = teamState.notes[item.id] || '';
      const hay = [
        item.id, item.category, item.original_name, item.replacement_name,
        item.original_smiles, item.replacement_smiles, item.pros, item.cons,
        item.success_case || '', item.failure_case || '', item.drug_case || '',
        item.pka_note, item.exit_vector, item.reference || '', item.doi || '',
        item.evidence_tier || '', note, ...item.goals
      ].join(' ').toLowerCase();
      if (!hay.includes(q)) return false;
    }
    return true;
  });

  if (state.sort === 'clogp_asc') list = [...list].sort((a, b) => a.delta_clogp - b.delta_clogp);
  else if (state.sort === 'tpsa_asc') list = [...list].sort((a, b) => a.delta_tpsa - b.delta_tpsa);
  else if (state.sort === 'fsp3_desc') list = [...list].sort((a, b) => b.delta_fsp3 - a.delta_fsp3);
  else if (state.sort === 'sa_asc') list = [...list].sort((a, b) => SA_ORDER[a.sa_difficulty] - SA_ORDER[b.sa_difficulty]);

  return list;
}

function renderCards() {
  const list = getFilteredKB();
  document.getElementById('resultCount').textContent = `显示 ${list.length} / ${HUB_DATA.kb.length} 组`;
  const grid = document.getElementById('cardsGrid');
  if (!list.length) {
    grid.innerHTML = `<div style="grid-column:1/-1;text-align:center;padding:48px;color:#64748b;background:#fff;border-radius:12px;border:1px solid #e2e8f0;">未找到匹配的生物电子等排体，请尝试放宽筛选条件。</div>`;
    return;
  }

  grid.innerHTML = list.map(item => {
    const isSel = state.compareIds.includes(item.id);
    const isStar = !!teamState.starred[item.id];
    const noteText = teamState.notes[item.id] || '';
    const hasNote = noteText.trim().length > 0;
    const noteOpen = state.openNoteIds.has(item.id);

    const clogpCls = item.delta_clogp <= -0.3 ? 'good' : (item.delta_clogp >= 0.5 ? 'warn' : '');
    const fsp3Cls = item.delta_fsp3 >= 0.2 ? 'info' : '';
    const hbdCls = item.delta_hbd < 0 ? 'good' : '';

    const cleanSmi = encodeURIComponent(cleanSmiForSearch(item.replacement_smiles));
    const kwQuery = encodeURIComponent(item.replacement_name.replace(/\(.*?\)/g, '').trim());
    const distInfo = (item.orig_3d && item.repl_3d && item.orig_3d.exit_dist && item.repl_3d.exit_dist)
      ? `<span class="delta-badge info">3D间距 ${item.repl_3d.exit_dist}Å (原${item.orig_3d.exit_dist}Å)</span>`
      : '';

    return `
      <article class="card ${isSel ? 'selected' : ''}">
        <div class="card-head">
          <div class="card-head-left">
            <span class="id-tag">${item.id}</span>
            <span class="cat-tag">${item.category}</span>
            ${item.is_frontier ? '<span class="sa-tag" style="background:#fef3c7;color:#b45309;">🔥 前沿</span>' : ''}
            ${item.is_denovo ? '<span class="sa-tag" style="background:#ede9fe;color:#6d28d9;">💡 AI原创</span>' : ''}
            ${tierBadge(item.evidence_tier)}
            <span class="sa-tag sa-${item.sa_difficulty}">合成：${item.sa_difficulty}</span>
          </div>
          <div class="card-head-right">
            <button class="btn-3d" data-view3d="${item.id}" title="交互式 3D 出口向量叠合">🧊 3D</button>
            <button class="icon-btn ${isStar ? 'starred' : ''}" data-star="${item.id}" title="收藏">${isStar ? '★' : '☆'}</button>
            <button class="icon-btn ${hasNote ? 'has-note' : ''}" data-note-toggle="${item.id}" title="团队项目笔记">📝</button>
            <button class="icon-btn ${isSel ? 'active' : ''}" data-compare="${item.id}">${isSel ? '✓' : '+对比'}</button>
          </div>
        </div>

        <div class="card-title">
          ${item.original_name}<span class="arrow">→</span>${item.replacement_name}
        </div>

        <div class="struct-box">
          <div class="mol-pane">
            ${item.orig_svg}
            <span class="mol-caption" title="${item.original_smiles}">${item.original_smiles}</span>
          </div>
          <div class="struct-arrow">→</div>
          <div class="mol-pane">
            ${item.repl_svg}
            <span class="mol-caption" title="${item.replacement_smiles}">${item.replacement_smiles}</span>
          </div>
        </div>

        <div class="delta-strip">
          <span class="delta-badge ${clogpCls}">ΔcLogP ${fmtDelta(item.delta_clogp, 2)}</span>
          <span class="delta-badge">ΔTPSA ${fmtDelta(item.delta_tpsa, 1)}</span>
          <span class="delta-badge ${hbdCls}">ΔHBD ${item.delta_hbd >= 0 ? '+' + item.delta_hbd : item.delta_hbd}</span>
          <span class="delta-badge">ΔHBA ${item.delta_hba >= 0 ? '+' + item.delta_hba : item.delta_hba}</span>
          <span class="delta-badge ${fsp3Cls}">ΔFsp³ ${fmtDelta(item.delta_fsp3, 2)}</span>
          <span class="delta-badge">ΔMW ${fmtDelta(item.delta_mw, 0)}</span>
          ${distInfo}
        </div>

        <div class="card-body">
          <div class="goal-tags">${item.goals.map(g => `<span class="goal-chip">${g}</span>`).join('')}</div>
          <div class="meta-line"><strong>pKa：</strong>${item.pka_note}</div>
          <div class="meta-line"><strong>3D 出口向量：</strong>${item.exit_vector}</div>
          <div class="narrative-group">
            <div class="narrative-head" title="${NARRATIVE_DISCLAIMER}">⚠️ 以下为模型生成的叙述，未逐条核对文献 —— 当假设读，别当数据引</div>
            <div class="tradeoff-box pros-box"><strong>优势：</strong>${item.pros}</div>
            <div class="tradeoff-box cons-box"><strong>风险 / Trade-off：</strong>${item.cons}</div>
            <div class="case-success"><strong>✅ 成功案例：</strong>${item.success_case || item.drug_case}</div>
            ${renderCaseStructures(item)}
            <div class="case-failure"><strong>❌ 失败 / 失灵案例：</strong>${item.failure_case || item.cons}</div>
          </div>
          ${renderEvidence(item)}
          ${noteOpen || hasNote ? `
            <div class="note-drawer">
              <div style="font-size:11.5px;font-weight:700;color:#065f46;margin-bottom:4px;">📝 团队内部 SAR 笔记（自动保存至本地）</div>
              <textarea data-note-input="${item.id}" placeholder="记录本团队项目实测数据（如：靶点 X 活性/透膜/hERG 表现、推荐供应商砌块）...">${noteText.replace(/</g, '&lt;')}</textarea>
            </div>
          ` : ''}
        </div>

        <div class="card-foot">
          <div class="sourcing-links">
            <span style="font-size:11px;color:#64748b;">查砌块:</span>
            <a class="src-link" href="https://pubchem.ncbi.nlm.nih.gov/#query=${cleanSmi}" target="_blank" rel="noopener">PubChem</a>
            <a class="src-link" href="https://www.emolecules.com/search/#?query=${cleanSmi}&queryType=substructure" target="_blank" rel="noopener">eMolecules</a>
            <a class="src-link" href="https://www.bidepharm.com/search.html?keyword=${kwQuery}" target="_blank" rel="noopener">毕得</a>
          </div>
          <button class="copy-btn" data-copy="${item.replacement_smiles}">复制 SMILES</button>
        </div>
      </article>
    `;
  }).join('');

  grid.querySelectorAll('[data-copy]').forEach(b => b.addEventListener('click', () => copyText(b.dataset.copy)));
  grid.querySelectorAll('[data-compare]').forEach(b => b.addEventListener('click', () => toggleCompare(b.dataset.compare)));
  grid.querySelectorAll('[data-view3d]').forEach(b => b.addEventListener('click', () => open3DModal(b.dataset.view3d)));
  grid.querySelectorAll('[data-star]').forEach(b => b.addEventListener('click', () => {
    const id = b.dataset.star;
    teamState.starred[id] = !teamState.starred[id];
    if (!teamState.starred[id]) delete teamState.starred[id];
    saveTeamState();
    renderCards();
  }));
  grid.querySelectorAll('[data-note-toggle]').forEach(b => b.addEventListener('click', () => {
    const id = b.dataset.noteToggle;
    if (state.openNoteIds.has(id)) state.openNoteIds.delete(id);
    else state.openNoteIds.add(id);
    renderCards();
  }));
  grid.querySelectorAll('[data-note-input]').forEach(ta => ta.addEventListener('input', () => {
    teamState.notes[ta.dataset.noteInput] = ta.value;
    saveTeamState();
  }));
}

// ==================== Upgrade C: Offline 3D Exit-Vector Canvas Viewer ====================
const ELEM_COLOR = {
  C: '#94a3b8', N: '#3b82f6', O: '#ef4444', F: '#22c55e', Cl: '#16a34a',
  Br: '#b45309', S: '#eab308', P: '#f97316', B: '#f472b6', Si: '#a8a29e',
  H: '#e2e8f0', R: '#f59e0b', R1: '#f59e0b', R2: '#06b6d4',
};
const ELEM_RAD = { C: 7, N: 7.5, O: 7.5, F: 6.5, Cl: 8.5, Br: 9.5, S: 9, P: 9, B: 8, Si: 9, R: 9, R1: 9.5, R2: 9.5 };

let v3d = {
  item: null,
  rotX: 0.35,
  rotY: 0.55,
  zoom: 46,
  mode: 'overlay', // 'overlay' | 'orig' | 'repl'
  autoSpin: false,
  dragging: false,
  lastX: 0,
  lastY: 0,
  rafId: null,
};

function project3D(x, y, z, w, h) {
  // Rotate around Y then X
  const cy = Math.cos(v3d.rotY), sy = Math.sin(v3d.rotY);
  const cx = Math.cos(v3d.rotX), sx = Math.sin(v3d.rotX);
  const x1 = x * cy - z * sy;
  const z1 = x * sy + z * cy;
  const y2 = y * cx - z1 * sx;
  const z2 = y * sx + z1 * cx;
  const fov = 14;
  const scale = (fov / (fov + z2 + 6)) * v3d.zoom;
  return { sx: w / 2 + x1 * scale, sy: h / 2 - y2 * scale, z: z2, scale };
}

function draw3DScene() {
  const canvas = document.getElementById('canvas3d');
  const ctx = canvas.getContext('2d');
  const w = canvas.width, h = canvas.height;
  ctx.clearRect(0, 0, w, h);

  if (!v3d.item) return;
  const mols = [];
  if (v3d.mode === 'overlay' || v3d.mode === 'orig') {
    if (v3d.item.orig_3d) mols.push({ data: v3d.item.orig_3d, isOrig: true, ghost: v3d.mode === 'overlay' });
  }
  if (v3d.mode === 'overlay' || v3d.mode === 'repl') {
    if (v3d.item.repl_3d) mols.push({ data: v3d.item.repl_3d, isOrig: false, ghost: false });
  }

  // Build render primitives for painter's algorithm depth sort
  const prims = [];
  mols.forEach(m => {
    const pts = m.data.atoms.map(a => project3D(a[1], a[2], a[3], w, h));
    // Exit-vector dashed line for divalent pairs
    if (m.data.dummies.length >= 2) {
      const p1 = pts[m.data.dummies[0]], p2 = pts[m.data.dummies[1]];
      prims.push({
        z: (p1.z + p2.z) / 2 - 0.1,
        draw: () => {
          ctx.save();
          ctx.setLineDash([6, 4]);
          ctx.strokeStyle = m.isOrig ? 'rgba(148,163,184,0.65)' : 'rgba(56,189,248,0.9)';
          ctx.lineWidth = 2;
          ctx.beginPath();
          ctx.moveTo(p1.sx, p1.sy);
          ctx.lineTo(p2.sx, p2.sy);
          ctx.stroke();
          ctx.restore();
        }
      });
    }
    // Bonds
    m.data.bonds.forEach(([i, j, order]) => {
      const p1 = pts[i], p2 = pts[j];
      prims.push({
        z: (p1.z + p2.z) / 2,
        draw: () => {
          ctx.save();
          ctx.strokeStyle = m.ghost ? 'rgba(148, 163, 184, 0.42)' : '#e2e8f0';
          ctx.lineWidth = m.ghost ? 2.2 : (order >= 2 ? 3.8 : 2.8);
          ctx.lineCap = 'round';
          ctx.beginPath();
          ctx.moveTo(p1.sx, p1.sy);
          ctx.lineTo(p2.sx, p2.sy);
          ctx.stroke();
          if (order >= 2 && !m.ghost) {
            ctx.strokeStyle = '#60a5fa';
            ctx.lineWidth = 1.3;
            ctx.beginPath();
            ctx.moveTo(p1.sx + 2.5, p1.sy + 2.5);
            ctx.lineTo(p2.sx + 2.5, p2.sy + 2.5);
            ctx.stroke();
          }
          ctx.restore();
        }
      });
    });
    // Atoms
    m.data.atoms.forEach((a, idx) => {
      const sym = a[0];
      const p = pts[idx];
      const isDummy = m.data.dummies.includes(idx);
      const r = (ELEM_RAD[sym] || 7) * Math.max(0.65, Math.min(1.5, p.scale / 44));
      prims.push({
        z: p.z + 0.05,
        draw: () => {
          ctx.save();
          ctx.beginPath();
          ctx.arc(p.sx, p.sy, r, 0, Math.PI * 2);
          if (m.ghost) {
            ctx.fillStyle = isDummy ? 'rgba(245, 158, 11, 0.45)' : 'rgba(148, 163, 184, 0.35)';
            ctx.strokeStyle = 'rgba(203, 213, 225, 0.5)';
            ctx.lineWidth = 1;
            ctx.fill();
            ctx.stroke();
          } else {
            const col = ELEM_COLOR[sym] || '#cbd5e1';
            const grad = ctx.createRadialGradient(p.sx - r * 0.3, p.sy - r * 0.3, r * 0.15, p.sx, p.sy, r);
            grad.addColorStop(0, '#ffffff');
            grad.addColorStop(0.35, col);
            grad.addColorStop(1, '#0f172a');
            ctx.fillStyle = grad;
            ctx.fill();
            if (isDummy) {
              ctx.strokeStyle = '#fef08a';
              ctx.lineWidth = 2;
              ctx.stroke();
            }
          }
          if (!m.ghost && (sym !== 'C' || isDummy)) {
            ctx.fillStyle = '#fff';
            ctx.font = `bold ${Math.max(10, Math.round(r * 1.05))}px monospace`;
            ctx.textAlign = 'center';
            ctx.textBaseline = 'middle';
            ctx.fillText(sym, p.sx, p.sy);
          }
          ctx.restore();
        }
      });
    });
  });

  prims.sort((a, b) => b.z - a.z);
  prims.forEach(p => p.draw());
}

function spinLoop() {
  if (!v3d.autoSpin) return;
  v3d.rotY += 0.015;
  draw3DScene();
  v3d.rafId = requestAnimationFrame(spinLoop);
}

function open3DModal(id) {
  const item = HUB_DATA.kb.find(x => x.id === id);
  if (!item) return;
  v3d.item = item;
  v3d.rotX = 0.35;
  v3d.rotY = 0.55;
  v3d.zoom = 48;
  v3d.mode = 'overlay';
  v3d.autoSpin = false;
  if (v3d.rafId) cancelAnimationFrame(v3d.rafId);

  document.getElementById('modal3dTitle').textContent = `🧊 3D 出口向量叠合：${item.original_name} → ${item.replacement_name}`;
  const d0 = item.orig_3d && item.orig_3d.exit_dist;
  const d1 = item.repl_3d && item.repl_3d.exit_dist;
  const distBlock = (d0 && d1)
    ? `<div style="background:#eff6ff;border:1px solid #bfdbfe;border-radius:8px;padding:8px 10px;">
         <div style="font-weight:700;color:#1d4ed8;margin-bottom:3px;">📐 3D 出口向量间距（R1–R2）</div>
         <div>原基团：<b>${d0} Å</b></div>
         <div>替换体：<b>${d1} Å</b>（Δd = <b>${fmtDelta(d1 - d0, 2)} Å</b>）</div>
       </div>`
    : `<div style="background:#f8fafc;border:1px solid #e2e8f0;border-radius:8px;padding:8px 10px;color:#475569;">
         单价末端基团：已沿 <b>R–连接原子</b> 键轴对齐（+X 方向）。
       </div>`;

  document.getElementById('v3dSide').innerHTML = `
    <div>
      <div style="font-weight:700;margin-bottom:6px;">显示模式</div>
      <div style="display:flex;flex-wrap:wrap;gap:6px;">
        <button class="pill active" data-v3d-mode="overlay">叠合对比</button>
        <button class="pill" data-v3d-mode="repl">仅替换体</button>
        <button class="pill" data-v3d-mode="orig">仅原结构</button>
      </div>
    </div>
    <button class="btn-ghost" id="toggleSpinBtn">▶ 自动旋转</button>
    ${distBlock}
    <div style="font-size:12px;color:#475569;">
      <div><strong>图例说明：</strong></div>
      <div>• 半透明灰框 = 原官能团（3D 叠合参考）</div>
      <div>• 彩色球棍 = 生物电子等排体（C灰 / N蓝 / O红 / F绿 / S黄 / P橙）</div>
      <div>• 发光黄/青球（R1 / R2）= 取代基连接位点</div>
    </div>
    <div style="font-size:12px;color:#334155;border-top:1px solid #e2e8f0;padding-top:8px;">
      <strong>几何说明：</strong>${item.exit_vector}
    </div>
  `;

  document.querySelectorAll('[data-v3d-mode]').forEach(btn => {
    btn.addEventListener('click', () => {
      v3d.mode = btn.dataset.v3dMode;
      document.querySelectorAll('[data-v3d-mode]').forEach(b => b.classList.remove('active'));
      btn.classList.add('active');
      draw3DScene();
    });
  });
  document.getElementById('toggleSpinBtn').addEventListener('click', e => {
    v3d.autoSpin = !v3d.autoSpin;
    e.target.textContent = v3d.autoSpin ? '⏸ 停止旋转' : '▶ 自动旋转';
    if (v3d.autoSpin) spinLoop();
  });

  document.getElementById('modal3d').classList.add('show');
  draw3DScene();
}

(function init3DCanvasEvents() {
  const c = document.getElementById('canvas3d');
  c.addEventListener('mousedown', e => { v3d.dragging = true; v3d.lastX = e.clientX; v3d.lastY = e.clientY; });
  window.addEventListener('mouseup', () => { v3d.dragging = false; });
  window.addEventListener('mousemove', e => {
    if (!v3d.dragging) return;
    v3d.rotY += (e.clientX - v3d.lastX) * 0.01;
    v3d.rotX += (e.clientY - v3d.lastY) * 0.01;
    v3d.lastX = e.clientX;
    v3d.lastY = e.clientY;
    draw3DScene();
  });
  c.addEventListener('wheel', e => {
    e.preventDefault();
    v3d.zoom = Math.max(20, Math.min(95, v3d.zoom - e.deltaY * 0.05));
    draw3DScene();
  }, { passive: false });
})();

// ==================== Compare Modal ====================
function toggleCompare(id) {
  const idx = state.compareIds.indexOf(id);
  if (idx >= 0) state.compareIds.splice(idx, 1);
  else {
    if (state.compareIds.length >= 3) { showToast('最多同时并排对比 3 组等排体'); return; }
    state.compareIds.push(id);
  }
  document.getElementById('compareCountText').textContent = `已选 ${state.compareIds.length} / 3 个等排体`;
  document.getElementById('compareBar').classList.toggle('show', state.compareIds.length > 0);
  renderCards();
}

function openCompareModal() {
  const items = state.compareIds.map(id => HUB_DATA.kb.find(x => x.id === id)).filter(Boolean);
  const rows = [
    ['替换名称', x => `<strong>${x.original_name} → ${x.replacement_name}</strong>`],
    ['2D 结构', x => `<div style="display:flex;justify-content:center;">${x.repl_svg}</div>`],
    ['3D 叠合', x => `<button class="btn-3d" onclick="document.getElementById('compareModal').classList.remove('show');open3DModal('${x.id}')">🧊 打开 3D 视图</button>`],
    ['SMILES', x => `<code>${x.replacement_smiles}</code>`],
    ['ΔcLogP / ΔTPSA', x => `ΔcLogP <b>${fmtDelta(x.delta_clogp)}</b> | ΔTPSA <b>${fmtDelta(x.delta_tpsa, 1)}</b>`],
    ['ΔHBD / ΔHBA / ΔFsp³', x => `HBD ${x.delta_hbd >= 0 ? '+'+x.delta_hbd : x.delta_hbd} | HBA ${x.delta_hba >= 0 ? '+'+x.delta_hba : x.delta_hba} | Fsp³ ${fmtDelta(x.delta_fsp3, 2)}`],
    ['pKa 说明', x => x.pka_note],
    ['3D 出口向量', x => x.exit_vector],
    ['合成难度', x => `<span class="sa-tag sa-${x.sa_difficulty}">${x.sa_difficulty}</span>`],
    ['核心优势', x => x.pros],
    ['风险 / Trade-off', x => x.cons],
    ['✅ 成功案例', x => `<span style="color:#14532d">${x.success_case || x.drug_case}</span>`],
    ['❌ 失败 / 失灵案例', x => `<span style="color:#881337">${x.failure_case || x.cons}</span>`],
    ['证据等级', x => `${x.evidence_tier} · ${(TIERS[x.evidence_tier] || {}).label || ''}`],
    ['文献出处（DOI 已核）', x => x.reference || '—（本库未锚定可复核文献）'],
  ];
  document.getElementById('compareModalBody').innerHTML = `
    <table class="data-table">
      <thead><tr><th style="width:130px">对比维度</th>${items.map(x => `<th>${x.id} · ${x.category}</th>`).join('')}</tr></thead>
      <tbody>${rows.map(([label, fn]) => `<tr><td><strong>${label}</strong></td>${items.map(x => `<td>${fn(x)}</td>`).join('')}</tr>`).join('')}</tbody>
    </table>
  `;
  document.getElementById('compareModal').classList.add('show');
}

// ==================== Tab 2: Matrix ====================
function renderMatrix() {
  const tbody = document.getElementById('matrixBody');
  tbody.innerHTML = HUB_DATA.matrix.map(m => `
    <tr>
      <td><strong>${m.goal}</strong></td>
      <td><div class="swap-list">${m.top_swaps.map(s => `<span class="swap-pill">${s}</span>`).join('')}</div></td>
      <td style="color:#92400e;">${m.avoid}</td>
      <td><button class="copy-btn" data-jump-goal="${m.filter_tag}">查看卡片 →</button></td>
    </tr>
  `).join('');
  tbody.querySelectorAll('[data-jump-goal]').forEach(btn => {
    btn.addEventListener('click', () => {
      state.category = 'ALL';
      state.preset = null;
      state.goals = new Set([btn.dataset.jumpGoal]);
      state.search = '';
      document.getElementById('searchInput').value = '';
      syncPresetChips();
      renderFilters();
      renderCards();
      document.querySelector('[data-tab="explorer"]').click();
    });
  });
}

// ==================== Tab 3: Live Lead Enumeration & Demos ====================
function getActiveLeadDemo() {
  if (state.activeLeadKey === '__live__' && state.liveDemo) return state.liveDemo;
  return HUB_DATA.demos.find(d => d.key === state.activeLeadKey) || HUB_DATA.demos[0];
}

async function runLiveEnumeration() {
  const smi = document.getElementById('liveSmilesInput').value.trim();
  if (!smi) { showToast('请先输入 SMILES'); return; }
  if (!state.engineOnline) {
    showToast('当前为离线模式：请先在终端运行 python3 server.py 后刷新页面');
    return;
  }
  const btn = document.getElementById('runLiveEnumBtn');
  btn.disabled = true;
  btn.textContent = '⏳ RDKit 枚举中...';
  try {
    const resp = await fetch(`${state.apiBase}/api/enumerate`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ smiles: smi }),
    });
    const data = await resp.json();
    if (!resp.ok) throw new Error(data.error || '枚举失败');
    state.liveDemo = {
      key: '__live__',
      title: `⚡ 实时枚举结果（${data.analogs.length} 个候选）`,
      description: `已运行 RDKit 70 条双向生物电子等排体规则 + PAINS/Brenk 结构警示扫描。`,
      parent_smiles: data.parent_smiles,
      parent_props: data.parent_props,
      parent_alerts: data.parent_alerts || [],
      parent_svg: data.parent_svg,
      analogs: data.analogs,
    };
    state.activeLeadKey = '__live__';
    state.leadCat = 'ALL';
    renderLeadTab();
    showToast(`枚举完成：生成 ${data.analogs.length} 个候选分子`);
  } catch (err) {
    showToast(`枚举出错：${err.message}`);
  } finally {
    btn.disabled = false;
    btn.textContent = '⚡ 实时枚举';
  }
}

function renderLeadTab() {
  const allDemos = state.liveDemo ? [state.liveDemo, ...HUB_DATA.demos] : HUB_DATA.demos;
  const switcher = document.getElementById('leadSwitcher');
  switcher.innerHTML = allDemos.map(d => `
    <button class="lead-btn ${d.key === state.activeLeadKey ? 'active' : ''}" data-lead="${d.key}">
      ${d.title}（${d.analogs.length}）
    </button>
  `).join('');
  switcher.querySelectorAll('[data-lead]').forEach(btn => {
    btn.addEventListener('click', () => {
      state.activeLeadKey = btn.dataset.lead;
      state.leadCat = 'ALL';
      renderLeadTab();
    });
  });

  const demo = getActiveLeadDemo();
  const p = demo.parent_props;
  const pAlerts = demo.parent_alerts || [];
  const pAlertHtml = pAlerts.length
    ? `<span class="alert-warn">⚠️ 母体警示: ${pAlerts.join(', ')}</span>`
    : `<span class="alert-ok">✅ 无 PAINS/Brenk 警示</span>`;

  document.getElementById('parentBanner').innerHTML = `
    <div class="parent-banner">
      <div class="parent-svg">${demo.parent_svg}</div>
      <div class="parent-info">
        <h2>母体化合物：${demo.title}</h2>
        <p>${demo.description}</p>
        <div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap;margin-bottom:8px;">
          <span class="smiles-code">${demo.parent_smiles}</span>
          <button class="copy-btn" onclick="copyText('${demo.parent_smiles}', '母体 SMILES')">复制母体</button>
          ${pAlertHtml}
        </div>
        <div class="delta-strip" style="padding:0;">
          <span class="delta-badge">MW ${p.MW}</span>
          <span class="delta-badge">cLogP ${p.cLogP}</span>
          <span class="delta-badge">TPSA ${p.TPSA}</span>
          <span class="delta-badge">HBD ${p.HBD} / HBA ${p.HBA}</span>
          <span class="delta-badge">Fsp³ ${p.Fsp3}</span>
          <span class="delta-badge">QED ${p.QED}</span>
        </div>
      </div>
    </div>
  `;

  const cats = ['ALL', ...new Set(demo.analogs.map(a => a.category))];
  const catWrap = document.getElementById('leadCatFilters');
  catWrap.innerHTML = '<span class="filter-label">替换类别：</span>' + cats.map(c => `
    <span class="pill ${state.leadCat === c ? 'active' : ''}" data-lcat="${c}">${c === 'ALL' ? '全部 (' + demo.analogs.length + ')' : c}</span>
  `).join('');
  catWrap.querySelectorAll('[data-lcat]').forEach(el => {
    el.addEventListener('click', () => { state.leadCat = el.dataset.lcat; renderLeadTab(); });
  });

  let list = demo.analogs.filter(a => state.leadCat === 'ALL' || a.category === state.leadCat);
  if (state.leadSort === 'clogp_asc') list = [...list].sort((a, b) => a.cLogP - b.cLogP);
  else if (state.leadSort === 'fsp3_desc') list = [...list].sort((a, b) => b.Fsp3 - a.Fsp3);
  else if (state.leadSort === 'qed_desc') list = [...list].sort((a, b) => b.QED - a.QED);

  const grid = document.getElementById('analogGrid');
  if (!list.length) {
    grid.innerHTML = `<div style="grid-column:1/-1;text-align:center;padding:40px;color:#64748b;background:#fff;border-radius:12px;border:1px solid #e2e8f0;">当前母体未命中生物电子等排体规则，请尝试更换 SMILES。</div>`;
    return;
  }

  grid.innerHTML = list.map(a => {
    const clogpCls = a.delta_clogp <= -0.3 ? 'good' : (a.delta_clogp >= 0.5 ? 'warn' : '');
    const fsp3Cls = a.delta_fsp3 >= 0.1 ? 'info' : '';
    const alerts = a.alerts || [];
    const alertBadge = alerts.length
      ? `<span class="alert-warn" title="${alerts.join('; ')}">⚠️ ${alerts[0]}${alerts.length > 1 ? ' +' + (alerts.length - 1) : ''}</span>`
      : `<span class="alert-ok">✅ 无警示</span>`;
    return `
      <div class="analog-card">
        <div class="card-head">
          <div class="card-head-left">
            <span class="id-tag">${a.id}</span>
            <span class="cat-tag">${a.category}</span>
            ${alertBadge}
          </div>
          <span style="font-size:11.5px;color:#475569;font-weight:600;">QED ${a.QED}</span>
        </div>
        <div class="analog-svg">${a.svg}</div>
        <div style="padding:2px 14px 4px;font-size:12.4px;font-weight:700;color:#0f172a;">
          ${a.source_fragment} → ${a.target_fragment}
        </div>
        <div class="analog-metrics">
          <div class="metric-cell ${clogpCls}">cLogP ${a.cLogP} (${fmtDelta(a.delta_clogp)})</div>
          <div class="metric-cell">TPSA ${a.TPSA} (${fmtDelta(a.delta_tpsa, 1)})</div>
          <div class="metric-cell ${fsp3Cls}">Fsp³ ${a.Fsp3} (${fmtDelta(a.delta_fsp3, 2)})</div>
          <div class="metric-cell">MW ${a.MW} (${fmtDelta(a.delta_mw, 0)})</div>
        </div>
        <div style="padding:4px 14px 10px;font-size:11.8px;color:#475569;flex:1;">${a.rationale}</div>
        <div class="card-foot">
          <span class="mol-caption" style="max-width:170px" title="${a.smiles}">${a.smiles}</span>
          <button class="copy-btn" data-copy-analog="${a.smiles}">复制 SMILES</button>
        </div>
      </div>
    `;
  }).join('');

  grid.querySelectorAll('[data-copy-analog]').forEach(btn => {
    btn.addEventListener('click', () => copyText(btn.dataset.copyAnalog));
  });
}

async function exportActiveLeadSdf() {
  const demo = getActiveLeadDemo();
  if (!state.engineOnline) {
    showToast('导出 .SDF 需要本地 RDKit 引擎：请运行 python3 server.py 后重试');
    return;
  }
  try {
    const resp = await fetch(`${state.apiBase}/api/export_sdf`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ parent_smiles: demo.parent_smiles, analogs: demo.analogs }),
    });
    if (!resp.ok) throw new Error('SDF 生成失败');
    const blob = await resp.blob();
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `bioisosteres_${demo.key}.sdf`;
    a.click();
    URL.revokeObjectURL(url);
    showToast(`已导出 .SDF（含母体 + ${demo.analogs.length} 个候选）`);
  } catch (err) {
    showToast(err.message);
  }
}

function exportActiveLeadCsv() {
  const demo = getActiveLeadDemo();
  const headers = ['id', 'category', 'source_fragment', 'target_fragment', 'smiles', 'MW', 'cLogP', 'delta_clogp', 'TPSA', 'delta_tpsa', 'Fsp3', 'delta_fsp3', 'QED', 'rationale'];
  const lines = [headers.join(',')];
  demo.analogs.forEach(a => lines.push(headers.map(h => `"${String(a[h] ?? '').replace(/"/g, '""')}"`).join(',')));
  const blob = new Blob(['\uFEFF' + lines.join('\n')], { type: 'text/csv;charset=utf-8;' });
  const url = URL.createObjectURL(blob);
  const link = document.createElement('a');
  link.href = url;
  link.download = `bioisosteres_${demo.key}.csv`;
  link.click();
  URL.revokeObjectURL(url);
  showToast('已导出 CSV');
}

// ==================== Event Wiring ====================
function syncPresetChips() {
  document.querySelectorAll('.preset-chip').forEach(c => {
    c.classList.toggle('active', c.dataset.preset === state.preset);
  });
}
document.querySelectorAll('.preset-chip').forEach(chip => {
  chip.addEventListener('click', () => {
    state.preset = (state.preset === chip.dataset.preset) ? null : chip.dataset.preset;
    syncPresetChips();
    renderCards();
  });
});

function syncSpecialToggles() {
  const ft = document.getElementById('frontierToggle');
  ft.style.background = state.frontierOnly ? '#d97706' : '#fffbeb';
  ft.style.color = state.frontierOnly ? '#fff' : '#b45309';
  ft.style.borderColor = state.frontierOnly ? '#d97706' : '#f59e0b';
  const dt = document.getElementById('denovoToggle');
  dt.style.background = state.denovoOnly ? '#7c3aed' : '#f5f3ff';
  dt.style.color = state.denovoOnly ? '#fff' : '#6d28d9';
  dt.style.borderColor = state.denovoOnly ? '#7c3aed' : '#8b5cf6';
}
document.getElementById('frontierToggle').addEventListener('click', () => {
  state.frontierOnly = !state.frontierOnly;
  if (state.frontierOnly) state.denovoOnly = false;
  syncSpecialToggles();
  renderCards();
});
document.getElementById('denovoToggle').addEventListener('click', () => {
  state.denovoOnly = !state.denovoOnly;
  if (state.denovoOnly) state.frontierOnly = false;
  syncSpecialToggles();
  renderCards();
});
document.getElementById('searchInput').addEventListener('input', e => { state.search = e.target.value; renderCards(); });
document.getElementById('sortSelect').addEventListener('change', e => { state.sort = e.target.value; renderCards(); });
document.getElementById('resetFiltersBtn').addEventListener('click', () => {
  state.category = 'ALL'; state.goals.clear(); state.preset = null; state.search = '';
  state.sort = 'default'; state.frontierOnly = false; state.denovoOnly = false;
  state.tiers.clear();
  document.querySelectorAll('.tier-pill').forEach(el => { el.style.filter = ''; el.style.fontWeight = ''; });
  syncPresetChips(); syncSpecialToggles();
  document.getElementById('searchInput').value = '';
  document.getElementById('sortSelect').value = 'default';
  renderFilters(); renderCards();
});

document.getElementById('exportFilteredKbBtn').addEventListener('click', () => {
  const list = getFilteredKB();
  const headers = ['id', 'category', 'original_name', 'original_smiles', 'replacement_name', 'replacement_smiles', 'delta_mw', 'delta_clogp', 'delta_tpsa', 'delta_hbd', 'delta_hba', 'delta_fsp3', 'sa_difficulty', 'pka_note', 'exit_vector', 'pros', 'cons', 'success_case', 'failure_case', 'evidence_tier', 'doi', 'reference', 'evidence_note'];
  const lines = [headers.join(',')];
  list.forEach(item => lines.push(headers.map(h => `"${String(item[h] ?? '').replace(/"/g, '""')}"`).join(',')));
  const blob = new Blob(['\uFEFF' + lines.join('\n')], { type: 'text/csv;charset=utf-8;' });
  const url = URL.createObjectURL(blob);
  const link = document.createElement('a');
  link.href = url;
  link.download = `bioisosteres_filtered_${list.length}.csv`;
  link.click();
  URL.revokeObjectURL(url);
  showToast(`已导出 ${list.length} 组等排体 CSV`);
});

document.getElementById('exportNotesBtn').addEventListener('click', () => {
  const blob = new Blob([JSON.stringify(teamState, null, 2)], { type: 'application/json' });
  const url = URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = 'bioisostere_team_notes.json';
  a.click();
  URL.revokeObjectURL(url);
  showToast('已导出团队收藏与笔记 JSON');
});
document.getElementById('importNotesBtn').addEventListener('click', () => document.getElementById('importNotesFile').click());
document.getElementById('importNotesFile').addEventListener('change', e => {
  const file = e.target.files[0];
  if (!file) return;
  const reader = new FileReader();
  reader.onload = () => {
    try {
      const parsed = JSON.parse(reader.result);
      teamState = {
        starred: { ...teamState.starred, ...(parsed.starred || {}) },
        notes: { ...teamState.notes, ...(parsed.notes || {}) },
      };
      saveTeamState();
      renderCards();
      showToast('已成功合并导入团队笔记！');
    } catch (err) { showToast('JSON 格式错误'); }
  };
  reader.readAsText(file);
});

document.getElementById('runLiveEnumBtn').addEventListener('click', runLiveEnumeration);
document.getElementById('liveSmilesInput').addEventListener('keydown', e => { if (e.key === 'Enter') runLiveEnumeration(); });
document.querySelectorAll('[data-example-smi]').forEach(el => {
  el.addEventListener('click', () => {
    document.getElementById('liveSmilesInput').value = el.dataset.exampleSmi;
    if (state.engineOnline) runLiveEnumeration();
    else showToast('已填入 SMILES（启动 server.py 后可点击实时枚举）');
  });
});
document.getElementById('copyServerCmdBtn').addEventListener('click', () => {
  copyText('python3 server.py', '启动命令');
});
document.getElementById('leadSortSelect').addEventListener('change', e => { state.leadSort = e.target.value; renderLeadTab(); });
document.getElementById('exportLeadCsvBtn').addEventListener('click', exportActiveLeadCsv);
document.getElementById('exportLeadSdfBtn').addEventListener('click', exportActiveLeadSdf);

document.getElementById('openCompareBtn').addEventListener('click', openCompareModal);
document.getElementById('clearCompareBtn').addEventListener('click', () => {
  state.compareIds = [];
  document.getElementById('compareBar').classList.remove('show');
  renderCards();
});
document.getElementById('closeCompareBtn').addEventListener('click', () => document.getElementById('compareModal').classList.remove('show'));
document.getElementById('compareModal').addEventListener('click', e => { if (e.target.id === 'compareModal') e.target.classList.remove('show'); });
document.getElementById('close3dBtn').addEventListener('click', () => {
  v3d.autoSpin = false;
  document.getElementById('modal3d').classList.remove('show');
});
document.getElementById('modal3d').addEventListener('click', e => {
  if (e.target.id === 'modal3d') { v3d.autoSpin = false; document.getElementById('modal3d').classList.remove('show'); }
});

// Boot
initTabs();
// The subtitle used to hard-code "176 组" and was 38 rows out of date by the
// time anyone noticed. It now reads the shipped data.
document.getElementById('subtitleCount').textContent = HUB_DATA.kb.length;
renderLiabilityGrid();
renderHeaderStats(null);
renderTierPills();
renderFilters();
renderCards();
renderMatrix();
renderLeadTab();
checkLocalEngine();
</script>
</body>
</html>
"""

html = (HTML_TEMPLATE
        .replace("__HUB_DATA_JSON__", hub_json)
        .replace("__TIERS_JSON__", TIERS_JSON)
        .replace("__NARRATIVE_DISCLAIMER__", NARRATIVE_DISCLAIMER_JS))
out_path = BASE_DIR / "index.html"
out_path.write_text(html, encoding="utf-8")
print(f"Generated {out_path} ({out_path.stat().st_size / 1024:.1f} KB)")
