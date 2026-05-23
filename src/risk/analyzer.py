"""
Risk Analyzer — evaluates protocol safety, impermanent loss, smart contract risk,
and portfolio concentration risk.
"""

from dataclasses import dataclass
from typing import List


@dataclass
class RiskReport:
    protocol: str
    chain: str
    overall_risk: str  # LOW, MEDIUM, HIGH, CRITICAL
    risk_score: int  # 0-100
    smart_contract_risk: int
    liquidity_risk: int
    impermanent_loss_risk: float
    oracle_risk: int
    admin_key_risk: int
    findings: List[str]
    recommendation: str


class RiskAnalyzer:
    """Multi-dimensional DeFi risk analyzer."""

    RISK_THRESHOLDS = {"LOW": (0, 25), "MEDIUM": (26, 50), "HIGH": (51, 75), "CRITICAL": (76, 100)}

    def analyze_protocol(self, protocol: dict, chain: str) -> RiskReport:
        findings = []
        sc_risk = max(5, 100 - protocol.get("audits", 0) * 10)
        liq_risk = min(30, max(5, int(1e10 / max(protocol["tvl_usd"], 1))))
        il_risk = 0.05 if protocol["type"] == "dex_lp" else 0.0
        oracle_risk = 15 if protocol["type"] in ("lending", "yield_aggregator") else 25
        admin_risk = 10 if protocol.get("audits", 0) > 6 else 30

        if protocol["tvl_usd"] > 5_000_000_000:
            findings.append("High TVL — battle-tested protocol")
        elif protocol["tvl_usd"] < 500_000_000:
            findings.append("Lower TVL — higher concentration risk")

        if protocol.get("audits", 0) >= 6:
            findings.append(f"Well audited ({protocol['audits']} audits)")
        else:
            findings.append(f"Limited audits ({protocol.get('audits', 0)}) — proceed with caution")

        if protocol["type"] == "dex_lp":
            findings.append("LP position — impermanent loss risk applies")

        if chain == "ethereum":
            findings.append("Ethereum L1 — highest security, highest gas")
        elif chain in ("arbitrum", "optimism", "base"):
            findings.append(f"L2 ({chain}) — lower gas, inherits Ethereum security")

        raw_score = int((sc_risk * 0.35 + liq_risk * 0.2 + oracle_risk * 0.2 + admin_risk * 0.25))
        overall = "LOW"
        for label, (lo, hi) in self.RISK_THRESHOLDS.items():
            if lo <= raw_score <= hi:
                overall = label
                break

        if overall == "LOW":
            rec = "Safe to deploy significant capital. Standard monitoring recommended."
        elif overall == "MEDIUM":
            rec = "Acceptable risk. Diversify and set alerts for TVL changes."
        elif overall == "HIGH":
            rec = "Elevated risk. Limit exposure to <20% of portfolio. Monitor closely."
        else:
            rec = "Critical risk. Avoid or use minimal experimental capital only."

        return RiskReport(
            protocol=protocol["name"],
            chain=chain,
            overall_risk=overall,
            risk_score=raw_score,
            smart_contract_risk=sc_risk,
            liquidity_risk=liq_risk,
            impermanent_loss_risk=il_risk,
            oracle_risk=oracle_risk,
            admin_key_risk=admin_risk,
            findings=findings,
            recommendation=rec,
        )

    def format_report(self, report: RiskReport) -> str:
        emoji = {"LOW": "🟢", "MEDIUM": "🟡", "HIGH": "🟠", "CRITICAL": "🔴"}.get(report.overall_risk, "⚪")
        lines = [
            f"\n{emoji} Risk Report: {report.protocol} ({report.chain})",
            f"   Overall: {report.overall_risk} ({report.risk_score}/100)",
            f"   Smart Contract: {report.smart_contract_risk}/100",
            f"   Liquidity: {report.liquidity_risk}/100",
            f"   Impermanent Loss: {report.impermanent_loss_risk:.2%}",
            f"   Oracle: {report.oracle_risk}/100",
            f"   Admin Keys: {report.admin_key_risk}/100",
            f"\n   Findings:",
        ]
        for f in report.findings:
            lines.append(f"   • {f}")
        lines.append(f"\n   💡 {report.recommendation}")
        return "\n".join(lines)
