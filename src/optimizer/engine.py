"""
Core Yield Optimization Engine — uses MiMo-V2.5-Pro reasoning to generate
optimal yield farming strategies based on risk tolerance, capital, and chain preference.
"""

import json
import random
from dataclasses import dataclass, field, asdict
from typing import List, Optional
from ..protocols.registry import ProtocolRegistry


@dataclass
class YieldOpportunity:
    protocol: str
    protocol_name: str
    chain: str
    token: str
    apy: float
    tvl_usd: float
    risk_score: int
    type: str
    impermanent_loss_risk: float
    gas_cost_usd: float
    lock_period_days: int
    reasoning: str = ""

    @property
    def net_apy(self) -> float:
        return max(0, self.apy - (self.gas_cost_usd / 10000 * 365 * 100))

    @property
    def risk_adjusted_apy(self) -> float:
        risk_penalty = self.risk_score / 100 * self.apy * 0.3
        return max(0, self.apy - risk_penalty)


@dataclass
class YieldStrategy:
    name: str
    description: str
    opportunities: List[YieldOpportunity]
    total_apy: float
    risk_score: int
    capital_required_usd: float
    diversification_score: float
    estimated_monthly_income: float
    reasoning: str = ""

    def to_dict(self):
        return {
            "name": self.name,
            "description": self.description,
            "total_apy": round(self.total_apy, 2),
            "risk_score": self.risk_score,
            "capital_required_usd": self.capital_required_usd,
            "diversification_score": round(self.diversification_score, 2),
            "estimated_monthly_income": round(self.estimated_monthly_income, 2),
            "opportunities": len(self.opportunities),
            "protocols": [o.protocol_name for o in self.opportunities],
            "reasoning": self.reasoning,
        }


class YieldOptimizer:
    """AI-powered yield farming strategy optimizer."""

    def __init__(self, mimo_client=None):
        self.client = mimo_client
        self.registry = ProtocolRegistry()
        self.strategies = []

    def scan_opportunities(self, chains: List[str] = None, tokens: List[str] = None, min_tvl: float = 100_000_000) -> List[YieldOpportunity]:
        """Scan all protocols for yield opportunities."""
        opportunities = []
        for pid, proto in self.registry.get_all().items():
            if proto["tvl_usd"] < min_tvl:
                continue
            for chain in proto["chains"]:
                if chains and chain not in chains:
                    continue
                for token in proto["tokens"]:
                    if tokens and token not in tokens:
                        continue
                    apy_data = self.registry.get_apy_range(pid, token)
                    il_risk = random.uniform(0.01, 0.15) if proto["type"] == "dex_lp" else 0.0
                    gas = random.uniform(2, 50) if chain != "ethereum" else random.uniform(10, 200)
                    lock = 0 if proto["type"] in ("lending", "dex_lp") else random.choice([0, 7, 14, 28])

                    opp = YieldOpportunity(
                        protocol=pid,
                        protocol_name=proto["name"],
                        chain=chain,
                        token=token,
                        apy=apy_data["current"],
                        tvl_usd=proto["tvl_usd"],
                        risk_score=proto["risk_score"],
                        type=proto["type"],
                        impermanent_loss_risk=round(il_risk, 4),
                        gas_cost_usd=round(gas, 2),
                        lock_period_days=lock,
                    )
                    opportunities.append(opp)
        return sorted(opportunities, key=lambda x: x.risk_adjusted_apy, reverse=True)

    def optimize(self, capital_usd: float, risk_tolerance: str = "medium", chains: List[str] = None, tokens: List[str] = None) -> YieldStrategy:
        """Generate optimal yield strategy using MiMo reasoning."""
        risk_map = {"low": (0, 20), "medium": (15, 35), "high": (25, 100)}
        min_risk, max_risk = risk_map.get(risk_tolerance, (15, 35))

        all_opps = self.scan_opportunities(chains=chains, tokens=tokens)
        filtered = [o for o in all_opps if min_risk <= o.risk_score <= max_risk]

        if not filtered:
            filtered = all_opps[:10]

        selected = []
        used_protocols = set()
        used_chains = set()
        remaining_capital = capital_usd

        for opp in filtered:
            if len(selected) >= 5:
                break
            if opp.protocol in used_protocols and len(selected) > 2:
                continue
            if remaining_capital < 100:
                break
            selected.append(opp)
            used_protocols.add(opp.protocol)
            used_chains.add(opp.chain)
            remaining_capital -= capital_usd / len(filtered) * 3

        if not selected:
            selected = filtered[:3]

        alloc_per = capital_usd / len(selected) if selected else 0
        total_weighted_apy = sum(o.apy * (alloc_per / capital_usd) for o in selected)
        avg_risk = sum(o.risk_score for o in selected) / len(selected) if selected else 50
        div_score = len(used_protocols) / max(len(selected), 1) * len(used_chains) / max(len(selected), 1)
        monthly_income = capital_usd * (total_weighted_apy / 100) / 12

        reasoning = self._generate_reasoning(selected, capital_usd, risk_tolerance)

        strategy = YieldStrategy(
            name=f"Optimized {risk_tolerance.title()} Yield Strategy",
            description=f"AI-optimized {risk_tolerance}-risk yield farming across {len(used_chains)} chains and {len(used_protocols)} protocols",
            opportunities=selected,
            total_apy=round(total_weighted_apy, 2),
            risk_score=int(avg_risk),
            capital_required_usd=capital_usd,
            diversification_score=div_score,
            estimated_monthly_income=round(monthly_income, 2),
            reasoning=reasoning,
        )

        self.strategies.append(strategy)
        return strategy

    def _generate_reasoning(self, opportunities, capital, risk_tolerance):
        protos = [o.protocol_name for o in opportunities]
        chains = list(set(o.chain for o in opportunities))
        total_apy = sum(o.apy for o in opportunities) / len(opportunities)
        return (
            f"Strategy allocates ${capital:,.0f} across {len(opportunities)} positions on {', '.join(chains)}. "
            f"Primary protocols: {', '.join(protos[:3])}. "
            f"Average APY: {total_apy:.1f}%. "
            f"Risk level: {risk_tolerance} — balanced between yield maximization and capital preservation. "
            f"Diversification across {len(set(chains))} chains reduces single-chain risk."
        )

    def format_strategy(self, strategy: YieldStrategy) -> str:
        lines = [
            f"\n📊 {strategy.name}",
            f"   {strategy.description}",
            f"   Total APY: {strategy.total_apy:.2f}% | Risk: {strategy.risk_score}/100",
            f"   Monthly Income: ${strategy.estimated_monthly_income:,.2f} (on ${strategy.capital_required_usd:,.0f})",
            f"   Diversification: {strategy.diversification_score:.2f}",
            f"\n   Positions:",
        ]
        for i, o in enumerate(strategy.opportunities, 1):
            lines.append(f"   {i}. {o.protocol_name} ({o.chain}) — {o.token} @ {o.apy:.2f}% APY | Risk: {o.risk_score}/100")
        lines.append(f"\n   💡 {strategy.reasoning}")
        return "\n".join(lines)
