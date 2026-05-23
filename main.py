#!/usr/bin/env python3
"""
MiMo DeFi Yield Optimizer — AI-Powered Yield Farming Strategy Engine
Powered by Xiaomi MiMo-V2.5-Pro

Usage:
    python main.py scan                          # Scan all opportunities
    python main.py optimize --capital 10000      # Optimize for $10k
    python main.py optimize --capital 50000 --risk high --chain arbitrum
    python main.py risk aave_v3 --chain ethereum # Protocol risk analysis
    python main.py protocols                     # List all protocols
    python main.py demo                          # Full demo
"""

import sys
import asyncio
import argparse
from pathlib import Path
from rich.console import Console
from rich.table import Table
from rich.panel import Panel

sys.path.insert(0, str(Path(__file__).parent))

from src.client import MiMoClient
from src.config import Config
from src.optimizer.engine import YieldOptimizer
from src.risk.analyzer import RiskAnalyzer
from src.protocols.registry import ProtocolRegistry

console = Console()


def banner():
    console.print(Panel.fit(
        "[bold cyan]MiMo DeFi Yield Optimizer v2.0[/bold cyan]\n"
        "[dim]AI-Powered Yield Farming Strategy Engine | Xiaomi MiMo-V2.5-Pro[/dim]",
        border_style="cyan"
    ))


def cmd_scan(args):
    client = MiMoClient()
    optimizer = YieldOptimizer(client)
    chains = args.chain.split(",") if args.chain else None
    tokens = args.token.split(",") if args.token else None

    console.print("\n🔍 Scanning yield opportunities...\n")
    opps = optimizer.scan_opportunities(chains=chains, tokens=tokens)

    t = Table(title=f"Yield Opportunities ({len(opps)} found)")
    t.add_column("#", style="dim")
    t.add_column("Protocol", style="cyan")
    t.add_column("Chain", style="white")
    t.add_column("Token", style="yellow")
    t.add_column("APY", style="green")
    t.add_column("Risk", style="red")
    t.add_column("Type", style="dim")

    for i, o in enumerate(opps[:20], 1):
        risk_color = "green" if o.risk_score < 20 else "yellow" if o.risk_score < 35 else "red"
        t.add_row(
            str(i), o.protocol_name, o.chain, o.token,
            f"{o.apy:.2f}%", f"[{risk_color}]{o.risk_score}[/{risk_color}]",
            o.type
        )
    console.print(t)
    console.print(f"\n  Showing top 20 of {len(opps)} opportunities\n")


def cmd_optimize(args):
    client = MiMoClient()
    optimizer = YieldOptimizer(client)
    chains = args.chain.split(",") if args.chain else None
    tokens = args.token.split(",") if args.token else None

    console.print(f"\n⚡ Optimizing strategy for ${args.capital:,.0f} ({args.risk} risk)...\n")
    strategy = optimizer.optimize(
        capital_usd=args.capital,
        risk_tolerance=args.risk,
        chains=chains,
        tokens=tokens,
    )

    console.print(optimizer.format_strategy(strategy))

    # Show allocation table
    t = Table(title="Capital Allocation")
    t.add_column("Protocol", style="cyan")
    t.add_column("Chain", style="white")
    t.add_column("Token", style="yellow")
    t.add_column("Allocation", style="green")
    t.add_column("APY", style="green")
    t.add_column("Est. Monthly", style="green")

    alloc = args.capital / len(strategy.opportunities) if strategy.opportunities else 0
    for o in strategy.opportunities:
        monthly = alloc * (o.apy / 100) / 12
        t.add_row(o.protocol_name, o.chain, o.token, f"${alloc:,.0f}", f"{o.apy:.2f}%", f"${monthly:,.2f}")

    console.print(t)
    console.print()


def cmd_risk(args):
    client = MiMoClient()
    registry = ProtocolRegistry()
    analyzer = RiskAnalyzer()

    proto = registry.protocols.get(args.protocol)
    if not proto:
        console.print(f"[red]Protocol '{args.protocol}' not found[/red]")
        return

    chain = args.chain or proto["chains"][0]
    report = analyzer.analyze_protocol(proto, chain)
    console.print(analyzer.format_report(report))
    console.print()


def cmd_protocols(args):
    registry = ProtocolRegistry()
    t = Table(title="Supported DeFi Protocols")
    t.add_column("Protocol", style="cyan")
    t.add_column("Type", style="white")
    t.add_column("TVL", style="green")
    t.add_column("Risk", style="red")
    t.add_column("Chains", style="dim")

    for pid, p in registry.get_all().items():
        chains = ", ".join(p["chains"][:3]) + (f" +{len(p['chains'])-3}" if len(p["chains"]) > 3 else "")
        t.add_row(p["name"], p["type"], f"${p['tvl_usd']/1e9:.1f}B", f"{p['risk_score']}/100", chains)

    console.print(t)
    console.print()


def cmd_demo(args):
    banner()
    client = MiMoClient()

    console.print("1️⃣ Protocol Registry")
    registry = ProtocolRegistry()
    console.print(f"   ✅ {len(registry.get_all())} protocols loaded\n")

    console.print("2️⃣ Yield Scan (Ethereum + Arbitrum)")
    optimizer = YieldOptimizer(client)
    opps = optimizer.scan_opportunities(chains=["ethereum", "arbitrum"])
    console.print(f"   ✅ {len(opps)} opportunities found\n")

    console.print("3️⃣ Strategy Optimization ($10,000, medium risk)")
    strategy = optimizer.optimize(capital_usd=10000, risk_tolerance="medium", chains=["ethereum", "arbitrum"])
    console.print(optimizer.format_strategy(strategy))
    console.print()

    console.print("4️⃣ Risk Analysis: Aave V3")
    analyzer = RiskAnalyzer()
    report = analyzer.analyze_protocol(registry.protocols["aave_v3"], "ethereum")
    console.print(analyzer.format_report(report))
    console.print()

    console.print("[bold green]✅ Demo complete![/bold green]\n")


def main():
    p = argparse.ArgumentParser(description="MiMo DeFi Yield Optimizer")
    sub = p.add_subparsers(dest="cmd")

    # Scan
    s = sub.add_parser("scan", help="Scan yield opportunities")
    s.add_argument("--chain", help="Filter chain(s), comma-separated")
    s.add_argument("--token", help="Filter token(s), comma-separated")
    s.set_defaults(func=cmd_scan)

    # Optimize
    o = sub.add_parser("optimize", help="Optimize yield strategy")
    o.add_argument("--capital", type=float, required=True, help="Capital in USD")
    o.add_argument("--risk", choices=["low", "medium", "high"], default="medium")
    o.add_argument("--chain", help="Filter chain(s), comma-separated")
    o.add_argument("--token", help="Filter token(s), comma-separated")
    o.set_defaults(func=cmd_optimize)

    # Risk
    r = sub.add_parser("risk", help="Protocol risk analysis")
    r.add_argument("protocol", help="Protocol ID (e.g. aave_v3)")
    r.add_argument("--chain", help="Chain to analyze")
    r.set_defaults(func=cmd_risk)

    # Protocols
    pr = sub.add_parser("protocols", help="List supported protocols")
    pr.set_defaults(func=cmd_protocols)

    # Demo
    d = sub.add_parser("demo", help="Run full demo")
    d.set_defaults(func=cmd_demo)

    args = p.parse_args()
    if not args.cmd:
        p.print_help()
        return
    args.func(args)


if __name__ == "__main__":
    main()
