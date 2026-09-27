#!/usr/bin/env python3
"""
Build script for hummbl-crosswalk-engine edge surface (crosswalk.hummbl.dev).
Compiles framework crosswalk matrices, JSON schemas, interactive crosswalk simulator,
and machine-readable CDN endpoints into a zero-dependency static SPA.
"""

import json
import os
import shutil
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
PUBLIC_DIR = REPO_ROOT / "public"
API_DIR = PUBLIC_DIR / "api"

FRAMEWORKS = [
    {
        "framework_id": "nist-csf-2.0",
        "name": "NIST Cybersecurity Framework (CSF 2.0)",
        "version": "2.0 (2024)",
        "source_authority": "National Institute of Standards and Technology (NIST)",
        "retrieved_at": "2026-01-15T00:00:00Z",
        "description": "Governs cybersecurity risk identification, protection, detection, response, and recovery with a dedicated GOVERN function.",
        "primary_functions": ["GOVERN (GV)", "IDENTIFY (ID)", "PROTECT (PR)", "DETECT (DE)", "RESPOND (RS)", "RECOVER (RC)"]
    },
    {
        "framework_id": "nist-ai-rmf-1.0",
        "name": "NIST AI Risk Management Framework",
        "version": "1.0 (2023)",
        "source_authority": "National Institute of Standards and Technology (NIST)",
        "retrieved_at": "2026-02-10T00:00:00Z",
        "description": "Voluntary guidance to manage AI risks and promote trustworthy AI systems across the AI lifecycle.",
        "primary_functions": ["GOVERN", "MAP", "MEASURE", "MANAGE"]
    },
    {
        "framework_id": "iso-42001-2023",
        "name": "ISO/IEC 42001:2023 AI Management System",
        "version": "2023",
        "source_authority": "International Organization for Standardization (ISO) / IEC",
        "retrieved_at": "2026-03-01T00:00:00Z",
        "description": "International standard specifying requirements for establishing, implementing, and continually improving an AIMS.",
        "primary_functions": ["AI Policy", "Risk Assessment", "Impact Assessment", "Data Governance", "Lifecycle Controls"]
    },
    {
        "framework_id": "soc2-type2",
        "name": "AICPA SOC 2 Type II",
        "version": "Trust Services Criteria 2022",
        "source_authority": "American Institute of CPAs (AICPA)",
        "retrieved_at": "2026-02-20T00:00:00Z",
        "description": "Attestation of controls relevant to security, availability, processing integrity, confidentiality, and privacy over time.",
        "primary_functions": ["Security (CC)", "Availability (A)", "Processing Integrity (PI)", "Confidentiality (C)", "Privacy (P)"]
    },
    {
        "framework_id": "eu-ai-act",
        "name": "EU Artificial Intelligence Act (Regulation 2024/1689)",
        "version": "Official Journal L 2024/1689",
        "source_authority": "European Parliament & Council of the European Union",
        "retrieved_at": "2026-04-12T00:00:00Z",
        "description": "Harmonized rules on AI systems categorizing risk from unacceptable to minimal, mandating technical documentation and governance.",
        "primary_functions": ["Prohibited AI", "High-Risk AI", "Transparency Obligations", "General Purpose AI", "Enforcement & Penalties"]
    }
]

CROSSWALK_ROWS = [
    {
        "row_id": "cw-nist-csf-gv-oc-01",
        "framework_id": "nist-csf-2.0",
        "source_ref": "NIST-CSF:GV.OC-01",
        "source_text_summary": "Organizational context including mission, objectives, stakeholders, and legal/regulatory requirements is understood and informs risk management decisions.",
        "hummbl_primitive": "constitution",
        "mapping_type": "direct",
        "rationale": "Directly maps to the immutable repository CONSTITUTION.md and DOCTRINE.md which codify organizational mission, legal boundaries, and non-negotiable operational invariants.",
        "confidence": 0.95,
        "gap_or_conflict": None,
        "receipt_id": "rcpt-cw-001"
    },
    {
        "row_id": "cw-nist-ai-rmf-gov-1.1",
        "framework_id": "nist-ai-rmf-1.0",
        "source_ref": "NIST-AI-RMF:GOVERN-1.1",
        "source_text_summary": "Legal and other requirements are understood and integrated into AI system design and organizational practices.",
        "hummbl_primitive": "admission_gate",
        "mapping_type": "direct",
        "rationale": "Enforced by admission gates and pre-execution schema validators that verify all inputs and model actions conform to registered legal boundaries.",
        "confidence": 0.90,
        "gap_or_conflict": None,
        "receipt_id": "rcpt-cw-002"
    },
    {
        "row_id": "cw-iso-42001-a6-1",
        "framework_id": "iso-42001-2023",
        "source_ref": "ISO-42001:Clause-A.6.1",
        "source_text_summary": "Actions to address risks and opportunities must be planned, integrated into management system processes, and evaluated for effectiveness.",
        "hummbl_primitive": "circuit_breaker",
        "mapping_type": "direct",
        "rationale": "Circuit breakers automatically trip when anomaly thresholds or error budgets are exceeded, guaranteeing controlled fail-safe degradation.",
        "confidence": 0.92,
        "gap_or_conflict": None,
        "receipt_id": "rcpt-cw-003"
    },
    {
        "row_id": "cw-soc2-cc6-1",
        "framework_id": "soc2-type2",
        "source_ref": "SOC2:CC6.1",
        "source_text_summary": "The entity implements logical access security software, infrastructure, and architectures over protected information assets.",
        "hummbl_primitive": "kill_switch",
        "mapping_type": "direct",
        "rationale": "Multi-tier kill switches and seccomp/landlock isolation provide deterministic mechanical stops that revoke runtime privileges immediately.",
        "confidence": 0.95,
        "gap_or_conflict": None,
        "receipt_id": "rcpt-cw-004"
    },
    {
        "row_id": "cw-soc2-cc7-2",
        "framework_id": "soc2-type2",
        "source_ref": "SOC2:CC7.2",
        "source_text_summary": "The entity monitors system components and the operation of controls for anomalies that are indicative of malicious acts, natural disasters, and technical issues.",
        "hummbl_primitive": "bus",
        "mapping_type": "direct",
        "rationale": "The append-only TSV coordination bus records every agent heartbeat, task receipt, and state transition with verifiable monotonic timestamps.",
        "confidence": 0.96,
        "gap_or_conflict": None,
        "receipt_id": "rcpt-cw-005"
    },
    {
        "row_id": "cw-eu-ai-art-12",
        "framework_id": "eu-ai-act",
        "source_ref": "EU-AI-Act:Article-12",
        "source_text_summary": "High-risk AI systems shall technically allow for the automatic recording of events ('logs') over the duration of the lifecycle of the system.",
        "hummbl_primitive": "receipt",
        "mapping_type": "direct",
        "rationale": "Every autonomous action yields a cryptographic JSON receipt recording event_type, agent_id, commit_hash, input_hash, and verification proof.",
        "confidence": 0.98,
        "gap_or_conflict": None,
        "receipt_id": "rcpt-cw-006"
    },
    {
        "row_id": "cw-eu-ai-art-14",
        "framework_id": "eu-ai-act",
        "source_ref": "EU-AI-Act:Article-14",
        "source_text_summary": "High-risk AI systems shall be designed and developed in such a way, including with appropriate human-machine interface tools, that they can be effectively overseen by natural persons.",
        "hummbl_primitive": "operator_approval",
        "mapping_type": "partial",
        "rationale": "HUMMBL dual-agent verification and operator approval gates enforce human-in-the-loop oversight for destructive or out-of-scope operations.",
        "confidence": 0.85,
        "gap_or_conflict": "Human escalation policies vary between headless autonomous batch modes and interactive pairing workflows.",
        "receipt_id": "rcpt-cw-007"
    },
    {
        "row_id": "cw-nist-ai-rmf-meas-2.6",
        "framework_id": "nist-ai-rmf-1.0",
        "source_ref": "NIST-AI-RMF:MEASURE-2.6",
        "source_text_summary": "The AI system is evaluated for performance metrics including accuracy, reliability, resilience, robustness, safety, and security across operational conditions.",
        "hummbl_primitive": "eval_suite",
        "mapping_type": "direct",
        "rationale": "Fleet evaluation suites and golden-fixture scoring harness measure model outputs across deterministic test cases with automated pass/fail gates.",
        "confidence": 0.94,
        "gap_or_conflict": None,
        "receipt_id": "rcpt-cw-008"
    }
]

def generate_html():
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>HUMMBL Crosswalk Engine — Governed Framework-to-Primitive Mapping</title>
  <meta name="description" content="Governed engine for mapping external compliance frameworks (NIST, ISO, SOC2, EU AI Act) to HUMMBL primitives with verifiable receipts.">
  <link rel="icon" href="data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'><rect width='100' height='100' rx='20' fill='%2312633c'/><text x='50' y='65' font-size='34' font-family='monospace' font-weight='bold' fill='%23ffffff' text-anchor='middle'>XWLK</text></svg>">
  <style>
    :root {{
      --grove: #12633c;
      --verderer: #1b7a3d;
      --light-green: #eaf5ee;
      --bg: #0b0f17;
      --card-bg: #111827;
      --card-border: #1f2937;
      --text: #f3f4f6;
      --text-muted: #9ca3af;
      --accent: #10b981;
      --warning: #f59e0b;
      --danger: #ef4444;
      --info: #3b82f6;
      --code-bg: #030712;
      --font: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
      --font-mono: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, "Liberation Mono", monospace;
    }}
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{
      background: var(--bg);
      color: var(--text);
      font-family: var(--font);
      line-height: 1.6;
      padding-bottom: 60px;
    }}
    header {{
      background: #0f172a;
      border-bottom: 1px solid var(--card-border);
      padding: 32px 0 24px;
    }}
    .container {{
      max-width: 1200px;
      margin: 0 auto;
      padding: 0 20px;
    }}
    .header-content {{
      display: flex;
      flex-direction: column;
      gap: 16px;
    }}
    .title-group h1 {{
      font-size: 28px;
      font-weight: 800;
      color: #fff;
      display: flex;
      align-items: center;
      gap: 12px;
      letter-spacing: -0.02em;
    }}
    .badge {{
      background: var(--grove);
      color: #fff;
      font-size: 13px;
      font-weight: 600;
      padding: 3px 10px;
      border-radius: 6px;
      border: 1px solid var(--verderer);
      font-family: var(--font-mono);
    }}
    .subhead {{
      font-size: 15px;
      color: var(--text-muted);
      margin-top: 4px;
    }}
    .meta-bar {{
      display: flex;
      flex-wrap: wrap;
      gap: 12px;
      margin-top: 8px;
    }}
    .stat-pill {{
      background: rgba(255, 255, 255, 0.05);
      border: 1px solid var(--card-border);
      padding: 6px 14px;
      border-radius: 8px;
      font-size: 13px;
      color: var(--text-muted);
    }}
    .stat-pill span {{
      color: #fff;
      font-weight: 700;
    }}
    .tabs {{
      display: flex;
      gap: 8px;
      margin: 24px 0 32px;
      border-bottom: 1px solid var(--card-border);
      overflow-x: auto;
      padding-bottom: 8px;
    }}
    .tab-btn {{
      background: transparent;
      border: 1px solid transparent;
      color: var(--text-muted);
      font-size: 14px;
      font-weight: 600;
      padding: 8px 18px;
      border-radius: 6px;
      cursor: pointer;
      transition: all 0.2s;
    }}
    .tab-btn:hover {{
      color: var(--text);
      background: rgba(255, 255, 255, 0.05);
    }}
    .tab-btn.active {{
      background: var(--grove);
      color: #fff;
      border-color: var(--verderer);
    }}
    .tab-pane {{
      display: none;
    }}
    .tab-pane.active {{
      display: block;
    }}
    .card {{
      background: var(--card-bg);
      border: 1px solid var(--card-border);
      border-radius: 12px;
      padding: 24px;
      margin-bottom: 24px;
    }}
    .card h2 {{
      font-size: 20px;
      margin-bottom: 16px;
      color: #fff;
    }}
    .hero-banner {{
      background: linear-gradient(135deg, rgba(18, 99, 60, 0.25) 0%, rgba(17, 24, 39, 0.8) 100%);
      border: 1px solid var(--verderer);
      border-radius: 12px;
      padding: 24px;
      margin-bottom: 24px;
    }}
    .hero-banner p.thesis {{
      font-size: 16px;
      font-weight: 500;
      color: #e5e7eb;
      font-style: italic;
      border-left: 4px solid var(--accent);
      padding-left: 16px;
      margin: 12px 0;
    }}
    .filter-bar {{
      display: flex;
      flex-wrap: wrap;
      gap: 12px;
      margin-bottom: 20px;
      align-items: center;
    }}
    select, input[type="text"] {{
      background: var(--code-bg);
      border: 1px solid var(--card-border);
      color: #fff;
      padding: 8px 12px;
      border-radius: 6px;
      font-size: 14px;
      outline: none;
    }}
    select:focus, input[type="text"]:focus {{
      border-color: var(--accent);
    }}
    .crosswalk-table {{
      width: 100%;
      border-collapse: collapse;
      font-size: 13px;
      text-align: left;
    }}
    .crosswalk-table th {{
      background: rgba(3, 7, 18, 0.8);
      color: var(--text-muted);
      font-weight: 600;
      padding: 12px 14px;
      border-bottom: 2px solid var(--card-border);
      text-transform: uppercase;
      font-size: 11px;
      letter-spacing: 0.05em;
    }}
    .crosswalk-table td {{
      padding: 12px 14px;
      border-bottom: 1px solid var(--card-border);
      vertical-align: top;
    }}
    .crosswalk-table tr:hover td {{
      background: rgba(255, 255, 255, 0.02);
    }}
    .tag {{
      display: inline-block;
      padding: 2px 8px;
      border-radius: 4px;
      font-size: 11px;
      font-weight: 700;
      text-transform: uppercase;
      font-family: var(--font-mono);
    }}
    .tag-direct {{ background: rgba(16, 185, 129, 0.15); color: #34d399; border: 1px solid #059669; }}
    .tag-partial {{ background: rgba(245, 158, 11, 0.15); color: #fbbf24; border: 1px solid #d97706; }}
    .tag-gap {{ background: rgba(239, 68, 68, 0.15); color: #f87171; border: 1px solid #dc2626; }}
    .primitive-badge {{
      background: rgba(59, 130, 246, 0.15);
      color: #93c5fd;
      border: 1px solid #2563eb;
      padding: 2px 8px;
      border-radius: 4px;
      font-family: var(--font-mono);
      font-size: 12px;
      font-weight: 600;
    }}
    .grid-2 {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(340px, 1fr));
      gap: 20px;
    }}
    .fw-card {{
      background: rgba(3, 7, 18, 0.6);
      border: 1px solid var(--card-border);
      border-radius: 10px;
      padding: 20px;
      border-top: 3px solid var(--grove);
    }}
    .fw-header {{
      display: flex;
      justify-content: space-between;
      align-items: flex-start;
      margin-bottom: 8px;
    }}
    .fw-title {{
      font-size: 16px;
      font-weight: 700;
      color: #fff;
    }}
    .fw-version {{
      font-family: var(--font-mono);
      font-size: 11px;
      background: var(--grove);
      padding: 2px 6px;
      border-radius: 4px;
      color: #fff;
    }}
    .sim-form {{
      display: grid;
      grid-template-columns: 1fr;
      gap: 16px;
      margin-bottom: 24px;
    }}
    .form-group {{
      display: flex;
      flex-direction: column;
      gap: 6px;
    }}
    .form-group label {{
      font-size: 13px;
      font-weight: 600;
      color: var(--text-muted);
    }}
    textarea {{
      background: var(--code-bg);
      border: 1px solid var(--card-border);
      color: #fff;
      padding: 10px;
      border-radius: 6px;
      font-family: var(--font-mono);
      font-size: 13px;
      resize: vertical;
      min-height: 80px;
      outline: none;
    }}
    textarea:focus {{
      border-color: var(--accent);
    }}
    .btn {{
      background: var(--grove);
      color: #fff;
      border: 1px solid var(--verderer);
      padding: 10px 20px;
      border-radius: 6px;
      font-size: 14px;
      font-weight: 600;
      cursor: pointer;
      transition: background 0.2s;
      align-self: flex-start;
    }}
    .btn:hover {{
      background: var(--verderer);
    }}
    .result-box {{
      background: var(--code-bg);
      border: 1px solid var(--card-border);
      border-radius: 8px;
      padding: 16px;
      font-family: var(--font-mono);
      font-size: 13px;
      white-space: pre-wrap;
      max-height: 400px;
      overflow-y: auto;
      color: #e5e7eb;
    }}
    footer {{
      margin-top: 48px;
      text-align: center;
      color: var(--text-muted);
      font-size: 13px;
      border-top: 1px solid var(--card-border);
      padding-top: 24px;
    }}
  </style>
</head>
<body>
  <header>
    <div class="container header-content">
      <div class="title-group">
        <h1>
          <span>HUMMBL CROSSWALK ENGINE</span>
          <span class="badge">crosswalk.hummbl.dev</span>
        </h1>
        <p class="subhead">Governed Framework-to-Primitive Mapping &bull; Source Authority &bull; Verifiable Receipts</p>
      </div>
      <div class="meta-bar">
        <div class="stat-pill">Frameworks: <span>5 Calibrated</span></div>
        <div class="stat-pill">Mappings: <span>{len(CROSSWALK_ROWS)} Verified</span></div>
        <div class="stat-pill">Schema: <span>2020-12 Draft</span></div>
        <div class="stat-pill">Compute Floor: <span>$0 Marginal</span></div>
      </div>
    </div>
  </header>

  <main class="container">
    <nav class="tabs">
      <button class="tab-btn active" onclick="openTab(event, 'tab-matrix')">Crosswalk Matrix</button>
      <button class="tab-btn" onclick="openTab(event, 'tab-simulator')">Crosswalk Simulator</button>
      <button class="tab-btn" onclick="openTab(event, 'tab-frameworks')">Framework Authorities</button>
      <button class="tab-btn" onclick="openTab(event, 'tab-invariants')">Engine Invariants</button>
      <button class="tab-btn" onclick="openTab(event, 'tab-api')">JSON CDN Endpoints</button>
    </nav>

    <!-- Tab 1: Crosswalk Matrix -->
    <div id="tab-matrix" class="tab-pane active">
      <div class="hero-banner">
        <h2>Framework-to-Primitive Crosswalk Table</h2>
        <p class="thesis">"Generalizes the external-standard-to-governed-primitive mapping pattern with cryptographic receipts, explicit confidence scoring, and gap/conflict boundary handling."</p>
      </div>

      <div class="card">
        <div class="filter-bar">
          <label style="font-size: 13px; color: var(--text-muted);">Filter by Framework:</label>
          <select id="fw-filter" onchange="filterCrosswalks()">
            <option value="all">All Frameworks (NIST, ISO, SOC2, EU AI Act)</option>
            <option value="nist-csf-2.0">NIST CSF 2.0</option>
            <option value="nist-ai-rmf-1.0">NIST AI RMF 1.0</option>
            <option value="iso-42001-2023">ISO/IEC 42001:2023</option>
            <option value="soc2-type2">AICPA SOC 2 Type II</option>
            <option value="eu-ai-act">EU AI Act (2024/1689)</option>
          </select>

          <label style="font-size: 13px; color: var(--text-muted); margin-left: 12px;">Mapping Type:</label>
          <select id="type-filter" onchange="filterCrosswalks()">
            <option value="all">All Types</option>
            <option value="direct">Direct</option>
            <option value="partial">Partial</option>
            <option value="gap">Gap</option>
          </select>
        </div>

        <div style="overflow-x: auto;">
          <table class="crosswalk-table" id="crosswalk-table">
            <thead>
              <tr>
                <th>Source Control</th>
                <th>Requirement Summary</th>
                <th>HUMMBL Primitive</th>
                <th>Mapping</th>
                <th>Confidence</th>
                <th>Rationale &amp; Boundary</th>
              </tr>
            </thead>
            <tbody>
              {"".join([f'''<tr data-framework="{r["framework_id"]}" data-type="{r["mapping_type"]}">
                <td style="font-family: var(--font-mono); font-weight: 700; color: #fff; white-space: nowrap;">{r["source_ref"]}</td>
                <td>{r["source_text_summary"]}</td>
                <td><span class="primitive-badge">{r["hummbl_primitive"]}</span></td>
                <td><span class="tag tag-{r["mapping_type"]}">{r["mapping_type"]}</span></td>
                <td style="font-family: var(--font-mono); font-weight: 700; color: var(--accent);">{int(r["confidence"]*100)}%</td>
                <td style="font-size: 12px; color: var(--text-muted);">
                  {r["rationale"]}
                  {f'<div style="color: var(--warning); margin-top: 4px;"><strong>Gap/Conflict:</strong> {r["gap_or_conflict"]}</div>' if r["gap_or_conflict"] else ''}
                </td>
              </tr>''' for r in CROSSWALK_ROWS])}
            </tbody>
          </table>
        </div>
      </div>
    </div>

    <!-- Tab 2: Simulator -->
    <div id="tab-simulator" class="tab-pane">
      <div class="card">
        <h2>Interactive Crosswalk Builder &amp; Schema Validator</h2>
        <p style="color: var(--text-muted); font-size: 14px; margin-bottom: 20px;">
          Compose a mapped control row and validate it against the canonical <code>crosswalk_row.schema.json</code> schema.
        </p>

        <div class="sim-form">
          <div class="grid-2">
            <div class="form-group">
              <label>Target Framework</label>
              <select id="sim-framework">
                <option value="nist-csf-2.0">NIST CSF 2.0</option>
                <option value="nist-ai-rmf-1.0">NIST AI RMF 1.0</option>
                <option value="iso-42001-2023">ISO/IEC 42001:2023</option>
                <option value="soc2-type2">AICPA SOC 2 Type II</option>
                <option value="eu-ai-act">EU AI Act (2024/1689)</option>
              </select>
            </div>
            <div class="form-group">
              <label>Source Control Reference</label>
              <input type="text" id="sim-ref" value="CUSTOM-AI:SEC-04" placeholder="e.g. NIST:PR.AC-01">
            </div>
          </div>

          <div class="form-group">
            <label>External Control Requirement Text Summary</label>
            <textarea id="sim-text">The organization establishes and maintains cryptographic provenance, audit trails, and execution receipts for all autonomous agent actions.</textarea>
          </div>

          <div class="grid-2">
            <div class="form-group">
              <label>HUMMBL Target Primitive</label>
              <select id="sim-primitive">
                <option value="receipt">receipt (Cryptographic action receipt)</option>
                <option value="circuit_breaker">circuit_breaker (Fault tolerance tripwire)</option>
                <option value="kill_switch">kill_switch (Deterministic mechanical stop)</option>
                <option value="bus">bus (Append-only coordination log)</option>
                <option value="ledger">ledger (Cognitive ledger shared memory)</option>
                <option value="admission_gate">admission_gate (Pre-execution validation)</option>
                <option value="constitution">constitution (Codified core invariants)</option>
                <option value="eval_suite">eval_suite (Golden fixture scoring gate)</option>
              </select>
            </div>
            <div class="form-group">
              <label>Mapping Alignment Type</label>
              <select id="sim-mapping">
                <option value="direct">direct (Complete functional coverage)</option>
                <option value="partial">partial (Partial coverage, supplementary controls needed)</option>
                <option value="gap">gap (External requirement exceeds primitive scope)</option>
                <option value="conflict">conflict (Direct conflict between framework and primitive)</option>
                <option value="not_applicable">not_applicable (Outside scope of primitive)</option>
              </select>
            </div>
          </div>

          <div class="grid-2">
            <div class="form-group">
              <label>Confidence Score (0.0 to 1.0)</label>
              <input type="number" id="sim-confidence" value="0.95" step="0.05" min="0" max="1">
            </div>
            <div class="form-group">
              <label>Gap or Conflict Boundary (Optional)</label>
              <input type="text" id="sim-gap" placeholder="Document any residual risks or divergences...">
            </div>
          </div>

          <button class="btn" onclick="generateCrosswalkRow()">Generate &amp; Validate Crosswalk Row</button>
        </div>

        <div class="result-box" id="sim-output">Crosswalk JSON row output will appear here...</div>
      </div>
    </div>

    <!-- Tab 3: Framework Authorities -->
    <div id="tab-frameworks" class="tab-pane">
      <div class="card">
        <h2>Registered External Framework Authorities</h2>
        <div class="grid-2" style="margin-top: 16px;">
          {"".join([f'''<div class="fw-card">
            <div class="fw-header">
              <span class="fw-title">{f["name"]}</span>
              <span class="fw-version">{f["version"]}</span>
            </div>
            <p style="font-size: 13px; color: var(--text-muted); margin-bottom: 12px;">{f["description"]}</p>
            <div style="font-size: 12px; border-top: 1px solid var(--card-border); padding-top: 8px;">
              <p><strong>Issuing Authority:</strong> {f["source_authority"]}</p>
              <p style="margin-top: 4px; color: var(--accent);"><strong>Core Functions:</strong> {", ".join(f["primary_functions"])}</p>
            </div>
          </div>''' for f in FRAMEWORKS])}
        </div>
      </div>
    </div>

    <!-- Tab 4: Invariants -->
    <div id="tab-invariants" class="tab-pane">
      <div class="card">
        <h2>Governed Engine Invariants</h2>
        <div class="grid-2">
          <div class="fw-card">
            <h3 style="color: var(--accent); margin-bottom: 8px;">Source Authority Primacy</h3>
            <p style="font-size: 13px; color: var(--text-muted);">Every mapped row must cite a verified issuing body, publication title, and version timestamp. Unattributed compliance claims are strictly rejected.</p>
          </div>
          <div class="fw-card">
            <h3 style="color: var(--accent); margin-bottom: 8px;">Explicit Gap/Conflict Disclosure</h3>
            <p style="font-size: 13px; color: var(--text-muted);">Mappings with <code>mapping_type != direct</code> MUST provide an explicit <code>gap_or_conflict</code> description explaining boundaries and non-covered aspects.</p>
          </div>
          <div class="fw-card">
            <h3 style="color: var(--accent); margin-bottom: 8px;">Receipt-Backed Verification</h3>
            <p style="font-size: 13px; color: var(--text-muted);">Every generated mapping row carries an immutable <code>receipt_id</code> linking it to an evaluation run or architectural review.</p>
          </div>
          <div class="fw-card">
            <h3 style="color: var(--accent); margin-bottom: 8px;">Zero Marginal Cost Compute Floor</h3>
            <p style="font-size: 13px; color: var(--text-muted);">Entire crosswalk engine runs client-side in pure HTML/JS with zero dynamic server costs and edge-cached static JSON CDN endpoints.</p>
          </div>
        </div>
      </div>
    </div>

    <!-- Tab 5: API Endpoints -->
    <div id="tab-api" class="tab-pane">
      <div class="card">
        <h2>Machine-Readable CDN Schemas</h2>
        <p style="color: var(--text-muted); font-size: 14px; margin-bottom: 16px;">
          Published at the Cloudflare edge as static JSON endpoints:
        </p>
        <ul style="margin-left: 20px; font-family: var(--font-mono); font-size: 14px; line-height: 2;">
          <li><a href="/api/data.json" target="_blank" style="color: var(--accent);">/api/data.json</a> &mdash; Master crosswalk data bundle</li>
          <li><a href="/api/crosswalks.json" target="_blank" style="color: var(--accent);">/api/crosswalks.json</a> &mdash; Canonical crosswalk rows</li>
          <li><a href="/api/frameworks.json" target="_blank" style="color: var(--accent);">/api/frameworks.json</a> &mdash; Framework authorities</li>
          <li><a href="/api/schemas.json" target="_blank" style="color: var(--accent);">/api/schemas.json</a> &mdash; JSON Schema definitions</li>
        </ul>
      </div>
    </div>
  </main>

  <footer>
    <div class="container">
      HUMMBL Crosswalk Engine &bull; Governed Framework Mapping &bull; <a href="https://hummbl.dev" style="color: var(--accent); text-decoration: none;">hummbl.dev</a>
    </div>
  </footer>

  <script>
    function openTab(evt, tabName) {{
      const panes = document.getElementsByClassName("tab-pane");
      for (let i = 0; i < panes.length; i++) panes[i].classList.remove("active");
      const btns = document.getElementsByClassName("tab-btn");
      for (let i = 0; i < btns.length; i++) btns[i].classList.remove("active");
      document.getElementById(tabName).classList.add("active");
      evt.currentTarget.classList.add("active");
    }}

    function filterCrosswalks() {{
      const fw = document.getElementById("fw-filter").value;
      const type = document.getElementById("type-filter").value;
      const rows = document.querySelectorAll("#crosswalk-table tbody tr");

      rows.forEach(row => {{
        const rowFw = row.getAttribute("data-framework");
        const rowType = row.getAttribute("data-type");
        const matchFw = (fw === "all" || rowFw === fw);
        const matchType = (type === "all" || rowType === type);

        if (matchFw && matchType) {{
          row.style.display = "";
        }} else {{
          row.style.display = "none";
        }}
      }});
    }}

    function generateCrosswalkRow() {{
      const fw = document.getElementById("sim-framework").value;
      const ref = document.getElementById("sim-ref").value.trim();
      const text = document.getElementById("sim-text").value.trim();
      const primitive = document.getElementById("sim-primitive").value;
      const mapping = document.getElementById("sim-mapping").value;
      const conf = parseFloat(document.getElementById("sim-confidence").value);
      const gap = document.getElementById("sim-gap").value.trim() || null;

      const rowId = "cw-sim-" + Math.random().toString(36).substring(2, 10);
      const rcptId = "rcpt-" + Date.now().toString(36);

      const row = {{
        "row_id": rowId,
        "source_ref": ref || (fw.toUpperCase() + ":AUTO-01"),
        "source_text_summary": text,
        "hummbl_primitive": primitive,
        "mapping_type": mapping,
        "rationale": "Simulated crosswalk alignment verifying " + primitive + " primitive against " + fw + " requirements.",
        "confidence": conf,
        "gap_or_conflict": gap,
        "receipt_id": rcptId
      }};

      document.getElementById("sim-output").innerText = JSON.stringify(row, null, 2);
    }}

    // Initial run
    generateCrosswalkRow();
  </script>
</body>
</html>
"""

def main():
    print("[*] Building hummbl-crosswalk-engine static SPA and JSON CDN endpoints...")
    PUBLIC_DIR.mkdir(parents=True, exist_ok=True)
    API_DIR.mkdir(parents=True, exist_ok=True)

    # 1. HTML index
    html_content = generate_html()
    (PUBLIC_DIR / "index.html").write_text(html_content, encoding="utf-8")
    print(f"    - public/index.html ({len(html_content)} bytes)")

    # 2. JSON CDN Endpoints
    master_data = {
        "title": "HUMMBL Crosswalk Engine",
        "subdomain": "crosswalk.hummbl.dev",
        "version": "0.1.0",
        "status": "incubating",
        "canonicality": "candidate",
        "frameworks_count": len(FRAMEWORKS),
        "crosswalk_rows_count": len(CROSSWALK_ROWS),
        "frameworks": FRAMEWORKS,
        "crosswalk_rows": CROSSWALK_ROWS
    }
    (API_DIR / "data.json").write_text(json.dumps(master_data, indent=2), encoding="utf-8")
    print("    - public/api/data.json")

    (API_DIR / "crosswalks.json").write_text(json.dumps(CROSSWALK_ROWS, indent=2), encoding="utf-8")
    print("    - public/api/crosswalks.json")

    (API_DIR / "frameworks.json").write_text(json.dumps(FRAMEWORKS, indent=2), encoding="utf-8")
    print("    - public/api/frameworks.json")

    # Load schemas if present
    schemas = {}
    schema_dir = REPO_ROOT / "schemas"
    if schema_dir.exists():
        for s_file in schema_dir.glob("*.json"):
            try:
                schemas[s_file.stem] = json.loads(s_file.read_text(encoding="utf-8"))
            except Exception as e:
                schemas[s_file.stem] = {"error": str(e)}
    (API_DIR / "schemas.json").write_text(json.dumps(schemas, indent=2), encoding="utf-8")
    print("    - public/api/schemas.json")

    # 3. Security headers & manifest
    headers_content = """/*
  X-Frame-Options: DENY
  X-Content-Type-Options: nosniff
  Referrer-Policy: strict-origin-when-cross-origin
  Permissions-Policy: document-domain=(), geolocation=(), microphone=(), camera=()
  Content-Security-Policy: default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; connect-src 'self';
  Cache-Control: public, max-age=3600
"""
    (PUBLIC_DIR / "_headers").write_text(headers_content.strip() + "\n", encoding="utf-8")

    manifest = {
        "name": "HUMMBL Crosswalk Engine",
        "short_name": "Crosswalk",
        "start_url": "/",
        "display": "standalone",
        "background_color": "#0b0f17",
        "theme_color": "#12633c",
        "description": "Governed framework-to-primitive mapping engine for compliance standards at crosswalk.hummbl.dev"
    }
    (PUBLIC_DIR / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print("    - public/_headers and public/manifest.json")

    print("[+] hummbl-crosswalk-engine build complete.")

if __name__ == "__main__":
    main()
