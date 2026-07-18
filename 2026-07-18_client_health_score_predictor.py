#!/usr/bin/env python3
"""
Client Health Score & Churn Predictor v1.0.0
H.E.A.L.T.H. Scoring Model — Happiness, Engagement, Adoption, Loyalty, Timeliness, Health Trend

Zero-dependency Python CLI tool for AI automation agencies.
Measures client health across 6 dimensions, predicts churn probability,
and recommends retention actions. Generates text reports, CSV, JSON,
and an interactive HTML dashboard.

Usage:
    python3 2026-07-18_client_health_score_predictor.py
    python3 2026-07-18_client_health_score_predictor.py --clients my_clients.json
    python3 2026-07-18_client_health_score_predictor.py --output-dir ./reports
"""

import json
import csv
import os
import sys
import math
from datetime import datetime, timedelta

__version__ = "1.0.0"

# ──────────────────────────────────────────────────────────
# Sample data: 12 fictional agency clients
# ──────────────────────────────────────────────────────────
SAMPLE_CLIENTS = [
    {
        "name": "BrightHome Realty",
        "industry": "Real Estate",
        "onboarded": "2026-01-15",
        "health": {
            "happiness_score": 8.5,
            "engagement_score": 7.2,
            "adoption_score": 6.8,
            "loyalty_score": 9.0,
            "timeliness_score": 8.0
        },
        "metrics": {
            "nps_score": 72,
            "support_tickets_last_30d": 3,
            "email_open_rate_pct": 68,
            "feature_usage_pct": 82,
            "months_as_client": 6,
            "contract_renewals": 2,
            "payment_delays_last_6m": 0,
            "avg_response_time_hours": 4,
            "meeting_attendance_pct": 90,
            "upsell_accepted": True
        }
    },
    {
        "name": "MedConnect Physicians",
        "industry": "Healthcare",
        "onboarded": "2025-11-01",
        "health": {
            "happiness_score": 6.0,
            "engagement_score": 4.5,
            "adoption_score": 5.0,
            "loyalty_score": 7.0,
            "timeliness_score": 5.5
        },
        "metrics": {
            "nps_score": 35,
            "support_tickets_last_30d": 12,
            "email_open_rate_pct": 22,
            "feature_usage_pct": 34,
            "months_as_client": 8,
            "contract_renewals": 1,
            "payment_delays_last_6m": 2,
            "avg_response_time_hours": 18,
            "meeting_attendance_pct": 40,
            "upsell_accepted": False
        }
    },
    {
        "name": "GrowthLab Marketing",
        "industry": "Marketing Agency",
        "onboarded": "2026-03-10",
        "health": {
            "happiness_score": 9.0,
            "engagement_score": 8.8,
            "adoption_score": 9.2,
            "loyalty_score": 8.5,
            "timeliness_score": 9.5
        },
        "metrics": {
            "nps_score": 88,
            "support_tickets_last_30d": 1,
            "email_open_rate_pct": 91,
            "feature_usage_pct": 96,
            "months_as_client": 4,
            "contract_renewals": 1,
            "payment_delays_last_6m": 0,
            "avg_response_time_hours": 2,
            "meeting_attendance_pct": 100,
            "upsell_accepted": True
        }
    },
    {
        "name": "Cornerstone Law Firm",
        "industry": "Legal",
        "onboarded": "2025-06-20",
        "health": {
            "happiness_score": 4.0,
            "engagement_score": 3.0,
            "adoption_score": 2.5,
            "loyalty_score": 5.0,
            "timeliness_score": 3.5
        },
        "metrics": {
            "nps_score": 12,
            "support_tickets_last_30d": 18,
            "email_open_rate_pct": 11,
            "feature_usage_pct": 18,
            "months_as_client": 13,
            "contract_renewals": 1,
            "payment_delays_last_6m": 3,
            "avg_response_time_hours": 36,
            "meeting_attendance_pct": 15,
            "upsell_accepted": False
        }
    },
    {
        "name": "Pinnacle Financial Group",
        "industry": "Finance",
        "onboarded": "2026-02-01",
        "health": {
            "happiness_score": 7.5,
            "engagement_score": 6.8,
            "adoption_score": 7.0,
            "loyalty_score": 8.0,
            "timeliness_score": 7.5
        },
        "metrics": {
            "nps_score": 60,
            "support_tickets_last_30d": 5,
            "email_open_rate_pct": 55,
            "feature_usage_pct": 65,
            "months_as_client": 5,
            "contract_renewals": 1,
            "payment_delays_last_6m": 0,
            "avg_response_time_hours": 6,
            "meeting_attendance_pct": 80,
            "upsell_accepted": True
        }
    },
    {
        "name": "GreenLeaf Wellness",
        "industry": "Health & Wellness",
        "onboarded": "2025-09-15",
        "health": {
            "happiness_score": 5.5,
            "engagement_score": 4.0,
            "adoption_score": 4.5,
            "loyalty_score": 6.0,
            "timeliness_score": 5.0
        },
        "metrics": {
            "nps_score": 28,
            "support_tickets_last_30d": 9,
            "email_open_rate_pct": 18,
            "feature_usage_pct": 28,
            "months_as_client": 10,
            "contract_renewals": 1,
            "payment_delays_last_6m": 1,
            "avg_response_time_hours": 24,
            "meeting_attendance_pct": 30,
            "upsell_accepted": False
        }
    },
    {
        "name": "TechFlow Solutions",
        "industry": "SaaS",
        "onboarded": "2026-04-01",
        "health": {
            "happiness_score": 8.0,
            "engagement_score": 7.5,
            "adoption_score": 8.5,
            "loyalty_score": 7.5,
            "timeliness_score": 8.5
        },
        "metrics": {
            "nps_score": 75,
            "support_tickets_last_30d": 2,
            "email_open_rate_pct": 72,
            "feature_usage_pct": 88,
            "months_as_client": 3,
            "contract_renewals": 0,
            "payment_delays_last_6m": 0,
            "avg_response_time_hours": 3,
            "meeting_attendance_pct": 95,
            "upsell_accepted": True
        }
    },
    {
        "name": "OceanView Hospitality",
        "industry": "Hospitality",
        "onboarded": "2025-12-01",
        "health": {
            "happiness_score": 3.0,
            "engagement_score": 2.5,
            "adoption_score": 3.0,
            "loyalty_score": 4.0,
            "timeliness_score": 2.0
        },
        "metrics": {
            "nps_score": 5,
            "support_tickets_last_30d": 22,
            "email_open_rate_pct": 8,
            "feature_usage_pct": 12,
            "months_as_client": 7,
            "contract_renewals": 0,
            "payment_delays_last_6m": 4,
            "avg_response_time_hours": 48,
            "meeting_attendance_pct": 10,
            "upsell_accepted": False
        }
    },
    {
        "name": "Vertex E-Commerce",
        "industry": "E-Commerce",
        "onboarded": "2026-01-05",
        "health": {
            "happiness_score": 7.0,
            "engagement_score": 6.5,
            "adoption_score": 6.0,
            "loyalty_score": 7.0,
            "timeliness_score": 6.5
        },
        "metrics": {
            "nps_score": 50,
            "support_tickets_last_30d": 7,
            "email_open_rate_pct": 45,
            "feature_usage_pct": 55,
            "months_as_client": 6,
            "contract_renewals": 1,
            "payment_delays_last_6m": 0,
            "avg_response_time_hours": 8,
            "meeting_attendance_pct": 65,
            "upsell_accepted": False
        }
    },
    {
        "name": "NorthStar Education",
        "industry": "Education",
        "onboarded": "2025-08-10",
        "health": {
            "happiness_score": 6.5,
            "engagement_score": 5.5,
            "adoption_score": 5.0,
            "loyalty_score": 6.5,
            "timeliness_score": 6.0
        },
        "metrics": {
            "nps_score": 42,
            "support_tickets_last_30d": 6,
            "email_open_rate_pct": 34,
            "feature_usage_pct": 42,
            "months_as_client": 11,
            "contract_renewals": 2,
            "payment_delays_last_6m": 0,
            "avg_response_time_hours": 10,
            "meeting_attendance_pct": 55,
            "upsell_accepted": False
        }
    },
    {
        "name": "Summit Construction Co.",
        "industry": "Construction",
        "onboarded": "2026-05-01",
        "health": {
            "happiness_score": 8.0,
            "engagement_score": 7.0,
            "adoption_score": 6.5,
            "loyalty_score": 8.0,
            "timeliness_score": 7.0
        },
        "metrics": {
            "nps_score": 65,
            "support_tickets_last_30d": 4,
            "email_open_rate_pct": 60,
            "feature_usage_pct": 70,
            "months_as_client": 2,
            "contract_renewals": 0,
            "payment_delays_last_6m": 0,
            "avg_response_time_hours": 5,
            "meeting_attendance_pct": 85,
            "upsell_accepted": True
        }
    },
    {
        "name": "Apex Retail Group",
        "industry": "Retail",
        "onboarded": "2025-10-20",
        "health": {
            "happiness_score": 4.5,
            "engagement_score": 3.5,
            "adoption_score": 4.0,
            "loyalty_score": 5.5,
            "timeliness_score": 4.0
        },
        "metrics": {
            "nps_score": 20,
            "support_tickets_last_30d": 14,
            "email_open_rate_pct": 15,
            "feature_usage_pct": 22,
            "months_as_client": 9,
            "contract_renewals": 1,
            "payment_delays_last_6m": 2,
            "avg_response_time_hours": 28,
            "meeting_attendance_pct": 25,
            "upsell_accepted": False
        }
    }
]

# ──────────────────────────────────────────────────────────
# Scoring Engine
# ──────────────────────────────────────────────────────────

WEIGHTS = {
    "happiness": 0.20,
    "engagement": 0.20,
    "adoption": 0.20,
    "loyalty": 0.15,
    "timeliness": 0.10,
    "trend": 0.15
}

def normalize(value, min_val, max_val):
    """Normalize a value to 0-10 scale."""
    if max_val <= min_val:
        return 5.0
    return max(0, min(10, (value - min_val) / (max_val - min_val) * 10))

def calculate_health_scores(client):
    h = client["health"]
    m = client["metrics"]

    # Direct scores
    happiness = h["happiness_score"]
    engagement = h["engagement_score"]
    adoption = h["adoption_score"]
    loyalty = h["loyalty_score"]
    timeliness = h["timeliness_score"] - normalize(m.get("payment_delays_last_6m", 0), 0, 5) * 0.5

    # Trend score - derived from metrics
    nps_factor = normalize(m["nps_score"], 0, 100)
    ticket_penalty = max(0, 10 - normalize(m["support_tickets_last_30d"], 0, 25))
    email_factor = normalize(m["email_open_rate_pct"], 0, 100)
    usage_factor = normalize(m["feature_usage_pct"], 0, 100)
    attendance_factor = normalize(m["meeting_attendance_pct"], 0, 100)
    response_factor = max(0, 10 - normalize(m["avg_response_time_hours"], 0, 50))
    months = m["months_as_client"]
    renewals = m["contract_renewals"]
    upsell = 1.5 if m["upsell_accepted"] else 0

    trend_raw = (nps_factor * 0.20 +
                 ticket_penalty * 0.15 +
                 email_factor * 0.15 +
                 usage_factor * 0.15 +
                 attendance_factor * 0.10 +
                 response_factor * 0.10 +
                 min(10, renewals * 3) * 0.10 +
                 upsell * 0.05)
    trend = min(10, trend_raw)

    scores = {
        "happiness": round(happiness, 1),
        "engagement": round(engagement, 1),
        "adoption": round(adoption, 1),
        "loyalty": round(loyalty, 1),
        "timeliness": round(timeliness, 1),
        "trend": round(trend, 1)
    }

    # Composite health score (weighted average)
    composite = sum(scores[k] * WEIGHTS[k] for k in WEIGHTS)
    composite = round(composite, 1)

    return scores, composite

def calculate_churn_probability(composite, scores, metrics):
    """Calculate churn probability from 0-100% based on health + risk factors."""
    # Base probability from composite health score
    base_churn = max(0, (10 - composite) / 10 * 60)

    # Risk multipliers
    risk_factors = 0
    if metrics["support_tickets_last_30d"] > 10:
        risk_factors += 8
    if metrics["email_open_rate_pct"] < 20:
        risk_factors += 7
    if metrics["feature_usage_pct"] < 25:
        risk_factors += 7
    if metrics["payment_delays_last_6m"] > 1:
        risk_factors += 5
    if metrics["avg_response_time_hours"] > 24:
        risk_factors += 5
    if metrics["meeting_attendance_pct"] < 25:
        risk_factors += 5
    if metrics["nps_score"] < 20:
        risk_factors += 5
    if not metrics["upsell_accepted"] and metrics["months_as_client"] > 6:
        risk_factors += 3
    if metrics["months_as_client"] > 12 and metrics["contract_renewals"] == 1:
        risk_factors += 3

    total_churn = min(97, base_churn + risk_factors)
    return round(total_churn, 1)

def get_health_category(composite):
    if composite >= 8.0:
        return "✅ Healthy"
    elif composite >= 6.0:
        return "⚠️  At Risk"
    elif composite >= 4.0:
        return "🔴 Declining"
    else:
        return "⛔ Critical"

def get_churn_risk_level(probability):
    if probability >= 70:
        return "CRITICAL"
    elif probability >= 40:
        return "HIGH"
    elif probability >= 20:
        return "MODERATE"
    else:
        return "LOW"

def get_retention_actions(scores, composite, metrics):
    actions = []
    if scores["happiness"] < 6:
        actions.append("Schedule executive check-in call; address dissatisfaction sources")
    if scores["engagement"] < 5:
        actions.append("Launch re-engagement campaign with value-added touchpoints")
    if scores["adoption"] < 5:
        actions.append("Offer 1-on-1 training session for underutilized features")
    if scores["loyalty"] < 6:
        actions.append("Share case studies and ROI reports; invite to client advisory board")
    if scores["timeliness"] < 5:
        actions.append("Review payment terms and automate billing reminders")
    if composite < 6 and metrics["support_tickets_last_30d"] > 8:
        actions.append("Assign dedicated support rep and create escalation path")
    if metrics["email_open_rate_pct"] < 20:
        actions.append("A/B test email subject lines and segment client comms")
    if metrics["meeting_attendance_pct"] < 30:
        actions.append("Offer async QBR (recorded video + survey) instead of live meetings")
    if metrics["nps_score"] < 20:
        actions.append("Conduct exit interview to identify root causes")
    if composite >= 8 and metrics["upsell_accepted"] == False:
        actions.append("Client is healthy — pitch expanded services or premium tier")
    if not actions:
        actions.append("Continue standard care; schedule next QBR review")
    return actions

# ──────────────────────────────────────────────────────────
# Analysis Engine
# ──────────────────────────────────────────────────────────

def analyze_clients(clients):
    results = []
    total_composite = 0
    at_risk_count = 0
    critical_count = 0

    for c in clients:
        scores, composite = calculate_health_scores(c)
        churn_prob = calculate_churn_probability(composite, scores, c["metrics"])
        category = get_health_category(composite)
        risk_level = get_churn_risk_level(churn_prob)
        actions = get_retention_actions(scores, composite, c["metrics"])

        if churn_prob >= 40:
            at_risk_count += 1
        if churn_prob >= 70:
            critical_count += 1

        total_composite += composite

        results.append({
            "name": c["name"],
            "industry": c["industry"],
            "onboarded": c["onboarded"],
            "months_as_client": c["metrics"]["months_as_client"],
            "health_scores": scores,
            "composite_health": composite,
            "health_category": category,
            "churn_probability": churn_prob,
            "churn_risk_level": risk_level,
            "retention_actions": actions,
            "metrics": c["metrics"]
        })

    avg_health = round(total_composite / len(clients), 1) if clients else 0
    return results, avg_health, at_risk_count, critical_count

# ──────────────────────────────────────────────────────────
# Report Generators
# ──────────────────────────────────────────────────────────

def generate_text_report(results, avg_health, at_risk, critical):
    lines = []
    lines.append("=" * 70)
    lines.append("  CLIENT HEALTH SCORE & CHURN PREDICTOR — H.E.A.L.T.H. Report")
    lines.append("=" * 70)
    lines.append(f"  Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    lines.append(f"  Clients analyzed: {len(results)}")
    lines.append(f"  Portfolio health: {avg_health}/10")
    lines.append(f"  At-risk clients: {at_risk}  |  Critical: {critical}")
    lines.append("=" * 70)
    lines.append("")

    for r in results:
        lines.append(f"\n{'─' * 60}")
        lines.append(f"  {r['name']}  |  {r['industry']}  |  Client for {r['months_as_client']}mo")
        lines.append(f"{'─' * 60}")
        lines.append(f"  Health Scores:")
        for k, v in r["health_scores"].items():
            bar = "▓" * int(v) + "░" * (10 - int(v))
            lines.append(f"    {k.capitalize():12s}: {v:4.1f}  {bar}")
        lines.append(f"  ─────────────────────────────────────")
        lines.append(f"  Composite Health:      {r['composite_health']:5.1f} / 10  {r['health_category']}")
        lines.append(f"  Churn Probability:     {r['churn_probability']:5.1f}%  ({r['churn_risk_level']})")
        lines.append(f"")
        lines.append(f"  Recommended Actions:")
        for a in r["retention_actions"]:
            lines.append(f"    → {a}")
        lines.append("")

    lines.append("\n" + "=" * 70)
    lines.append("  END OF REPORT")
    lines.append("=" * 70)
    return "\n".join(lines)

def generate_csv_report(results, filepath):
    with open(filepath, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow([
            "Client", "Industry", "Months", "Happiness", "Engagement", "Adoption",
            "Loyalty", "Timeliness", "Trend", "Composite", "Category",
            "Churn%", "Risk", "NPS", "Tickets", "OpenRate%", "Usage%",
            "PaymentDelays", "Attendance%", "UpsellAccepted"
        ])
        for r in results:
            s = r["health_scores"]
            m = r["metrics"]
            writer.writerow([
                r["name"], r["industry"], r["months_as_client"],
                s["happiness"], s["engagement"], s["adoption"],
                s["loyalty"], s["timeliness"], s["trend"],
                r["composite_health"], r["health_category"],
                r["churn_probability"], r["churn_risk_level"],
                m["nps_score"], m["support_tickets_last_30d"],
                m["email_open_rate_pct"], m["feature_usage_pct"],
                m["payment_delays_last_6m"], m["meeting_attendance_pct"],
                "Yes" if m["upsell_accepted"] else "No"
            ])
    print(f"  ✓ CSV report saved to {filepath}")

def generate_json_report(results, filepath):
    report = {
        "generated": datetime.now().isoformat(),
        "tool": "Client Health Score & Churn Predictor",
        "version": __version__,
        "total_clients": len(results),
        "clients": results
    }
    with open(filepath, "w") as f:
        json.dump(report, f, indent=2)
    print(f"  ✓ JSON report saved to {filepath}")

def generate_html_dashboard(results, avg_health, at_risk, critical, filepath):
    """Generate an interactive HTML dashboard."""
    clients_json = json.dumps(results)

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Client Health Dashboard — H.E.A.L.T.H. Score Report</title>
<style>
* {{ margin: 0; padding: 0; box-sizing: border-box; }}
body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; background: #0f172a; color: #e2e8f0; min-height: 100vh; }}
.container {{ max-width: 1400px; margin: 0 auto; padding: 2rem; }}
.header {{ text-align: center; margin-bottom: 2.5rem; }}
.header h1 {{ font-size: 2.2rem; background: linear-gradient(135deg, #38bdf8, #818cf8, #34d399); -webkit-background-clip: text; -webkit-text-fill-color: transparent; background-clip: text; }}
.header p {{ color: #94a3b8; font-size: 1.1rem; margin-top: 0.5rem; }}
.summary-cards {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 1rem; margin-bottom: 2rem; }}
.card {{ background: #1e293b; border-radius: 12px; padding: 1.5rem; border: 1px solid #334155; }}
.card h3 {{ color: #94a3b8; font-size: 0.85rem; text-transform: uppercase; letter-spacing: 0.05em; }}
.card .value {{ font-size: 2.2rem; font-weight: 700; margin-top: 0.5rem; }}
.card .value.green {{ color: #34d399; }}
.card .value.yellow {{ color: #fbbf24; }}
.card .value.red {{ color: #ef4444; }}
.card .value.blue {{ color: #38bdf8; }}
.client-grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(380px, 1fr)); gap: 1.5rem; }}
.client-card {{ background: #1e293b; border-radius: 12px; padding: 1.5rem; border: 1px solid #334155; transition: transform 0.2s; }}
.client-card:hover {{ transform: translateY(-2px); border-color: #38bdf8; }}
.client-header {{ display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 1rem; }}
.client-name {{ font-size: 1.15rem; font-weight: 600; }}
.client-industry {{ color: #94a3b8; font-size: 0.85rem; }}
.badge {{ padding: 0.25rem 0.75rem; border-radius: 999px; font-size: 0.75rem; font-weight: 600; }}
.badge-healthy {{ background: rgba(52,211,153,0.15); color: #34d399; }}
.badge-risk {{ background: rgba(251,191,36,0.15); color: #fbbf24; }}
.badge-declining {{ background: rgba(239,68,68,0.15); color: #ef6b6b; }}
.badge-critical {{ background: rgba(239,68,68,0.25); color: #ef4444; }}
.scores {{ display: grid; grid-template-columns: 1fr 1fr; gap: 0.5rem; margin-bottom: 1rem; }}
.score-item {{ display: flex; justify-content: space-between; font-size: 0.9rem; padding: 0.3rem 0; border-bottom: 1px solid #1e293b; }}
.score-bar {{ height: 6px; background: #334155; border-radius: 3px; margin-top: 0.25rem; overflow: hidden; }}
.score-fill {{ height: 100%; border-radius: 3px; transition: width 0.5s; }}
.churn-indicator {{ margin: 1rem 0; padding: 0.75rem; border-radius: 8px; text-align: center; font-weight: 600; }}
.churn-low {{ background: rgba(52,211,153,0.1); color: #34d399; }}
.churn-moderate {{ background: rgba(251,191,36,0.1); color: #fbbf24; }}
.churn-high {{ background: rgba(239,68,68,0.1); color: #ef4444; }}
.churn-critical {{ background: rgba(239,68,68,0.2); color: #ef4444; }}
.actions {{ margin-top: 1rem; }}
.actions h4 {{ color: #94a3b8; font-size: 0.8rem; text-transform: uppercase; margin-bottom: 0.5rem; }}
.actions li {{ font-size: 0.85rem; color: #cbd5e1; margin-bottom: 0.3rem; list-style: none; padding-left: 1rem; border-left: 2px solid #38bdf8; }}
.footer {{ text-align: center; margin-top: 2rem; padding: 1.5rem; color: #64748b; font-size: 0.85rem; }}
</style>
</head>
<body>
<div class="container">
<div class="header">
<h1>🏥 Client Health Dashboard</h1>
<p>H.E.A.L.T.H. Score Report — AI Automation Agency Client Retention System</p>
</div>

<div class="summary-cards">
<div class="card"><h3>Portfolio Health</h3><div class="value blue">{avg_health:.1f}<span style="font-size:1rem;color:#94a3b8;"> / 10</span></div></div>
<div class="card"><h3>Clients Analyzed</h3><div class="value blue">{len(results)}</div></div>
<div class="card"><h3>At Risk ⚠️</h3><div class="value yellow">{at_risk}</div></div>
<div class="card"><h3>Critical ⛔</h3><div class="value red">{critical}</div></div>
</div>

<div class="client-grid" id="clientGrid"></div>
<div class="footer">
H.E.A.L.T.H. Scoring Model — Generated {datetime.now().strftime('%Y-%m-%d %H:%M')} · v{__version__}
</div>
</div>

<script>
const clients = {clients_json};

const colors = {{ happiness: '#38bdf8', engagement: '#818cf8', adoption: '#34d399', loyalty: '#fbbf24', timeliness: '#f472b6', trend: '#a78bfa' }};
const catBadge = {{'✅ Healthy': 'badge-healthy', '⚠️  At Risk': 'badge-risk', '🔴 Declining': 'badge-declining', '⛔ Critical': 'badge-critical'}};
const churnClass = {{'LOW': 'churn-low', 'MODERATE': 'churn-moderate', 'HIGH': 'churn-high', 'CRITICAL': 'churn-critical'}};

function render() {{
  const grid = document.getElementById('clientGrid');
  clients.forEach(c => {{
    const s = c.health_scores;
    const card = document.createElement('div');
    card.className = 'client-card';
    let scoreBars = '';
    Object.entries(s).forEach(([k, v]) => {{
      scoreBars += `<div class="score-item"><span>${{k.charAt(0).toUpperCase()+k.slice(1)}}</span><span style="font-weight:600">${{v.toFixed(1)}}</span></div>
        <div class="score-bar"><div class="score-fill" style="width:${{(v/10)*100}}%;background:${{colors[k]||'#38bdf8'}}"></div></div>`;
    }});
    card.innerHTML = `
      <div class="client-header">
        <div>
          <div class="client-name">${{c.name}}</div>
          <div class="client-industry">${{c.industry}} · ${{c.months_as_client}}mo</div>
        </div>
        <span class="badge ${{catBadge[c.health_category]||'badge-healthy'}}">${{c.churn_risk_level}}</span>
      </div>
      <div class="scores">${{scoreBars}}</div>
      <div style="display:flex;justify-content:space-between;font-size:0.9rem;margin-bottom:0.5rem;">
        <span>Composite: <strong>${{c.composite_health.toFixed(1)}}</strong>/10</span>
        <span>Churn: <strong>${{c.churn_probability.toFixed(1)}}%</strong></span>
      </div>
      <div class="churn-indicator ${{churnClass[c.churn_risk_level]||'churn-low'}}">
        ${{c.churn_risk_level}} Churn Risk — ${{c.health_category}}
      </div>
      <div class="actions">
        <h4>📋 Retention Actions</h4>
        <ul>${{c.retention_actions.map(a => `<li>${{a}}</li>`).join('')}}</ul>
      </div>
    `;
    grid.appendChild(card);
  }});
}}
render();
</script>
</body>
</html>"""

    with open(filepath, "w") as f:
        f.write(html)
    print(f"  ✓ HTML dashboard saved to {filepath}")

# ──────────────────────────────────────────────────────────
# CLI Entry Point
# ──────────────────────────────────────────────────────────

def main():
    output_dir = None
    clients_file = None

    # Parse args
    args = sys.argv[1:]
    i = 0
    while i < len(args):
        if args[i] == "--output-dir" and i + 1 < len(args):
            output_dir = args[i + 1]
            i += 2
        elif args[i] == "--clients" and i + 1 < len(args):
            clients_file = args[i + 1]
            i += 2
        else:
            print(f"Unknown option: {args[i]}")
            sys.exit(1)

    if output_dir:
        os.makedirs(output_dir, exist_ok=True)
    else:
        output_dir = "client_health_reports"
        os.makedirs(output_dir, exist_ok=True)

    # Load clients
    if clients_file:
        with open(clients_file, "r") as f:
            clients = json.load(f)
    else:
        clients = SAMPLE_CLIENTS

    print(f"\n  {'=' * 60}")
    print(f"  Client Health Score & Churn Predictor v{__version__}")
    print(f"  H.E.A.L.T.H. Scoring Model Engine")
    print(f"  {'=' * 60}")
    print(f"  Analyzing {len(clients)} clients...\n")

    results, avg_health, at_risk, critical = analyze_clients(clients)

    # Generate reports
    # 1. Text report
    report = generate_text_report(results, avg_health, at_risk, critical)
    txt_path = os.path.join(output_dir, "client_health_report.txt")
    with open(txt_path, "w") as f:
        f.write(report)
    print(f"  ✓ Text report saved to {txt_path}")

    # 2. CSV
    csv_path = os.path.join(output_dir, "client_health_scores.csv")
    generate_csv_report(results, csv_path)

    # 3. JSON
    json_path = os.path.join(output_dir, "client_health_analysis.json")
    generate_json_report(results, json_path)

    # 4. HTML Dashboard
    html_path = os.path.join(output_dir, "client_health_dashboard.html")
    generate_html_dashboard(results, avg_health, at_risk, critical, html_path)

    # Print summary to console
    print(f"\n  {'=' * 60}")
    print(f"  PORTFOLIO SUMMARY")
    print(f"  {'=' * 60}")
    print(f"  Average Portfolio Health:  {avg_health:.1f} / 10")
    print(f"  Clients at Risk (≥40%):    {at_risk}")
    print(f"  Clients Critical (≥70%):   {critical}")
    print(f"  {'=' * 60}")
    print(f"\n  All outputs in: {os.path.abspath(output_dir)}/")
    print(f"  Open the HTML dashboard in a browser for an interactive view.\n")


if __name__ == "__main__":
    main()