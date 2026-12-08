"""Net worth snapshot, history tracking, and business P&L calculations."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from pydantic import BaseModel, Field

from scamelli.core import CurrencyMismatchError, Money, validate_currency_code
from scamelli.finance.assets import AssetPortfolio
from scamelli.finance.liabilities import LiabilityLedger


class NetWorthSnapshot(BaseModel):
    """Point-in-time net worth snapshot."""

    as_of: date
    total_assets: Money
    total_liabilities: Money
    net_worth: Money
    liquid_assets: Money
    debt_to_asset_ratio: float


class NetWorthTracker:
    """Tracks net worth over time and computes growth metrics."""

    def __init__(self, currency: str = "USD") -> None:
        self.currency = validate_currency_code(currency)
        self.snapshots: list[NetWorthSnapshot] = []

    def record(
        self,
        as_of: date,
        assets: AssetPortfolio,
        liabilities: LiabilityLedger,
    ) -> NetWorthSnapshot:
        """Compute and append a net worth snapshot."""
        if assets.currency != self.currency or liabilities.currency != self.currency:
            raise CurrencyMismatchError(
                "Assets and liabilities currencies must match tracker currency."
            )
        tot_a = assets.total()
        tot_l = liabilities.total()
        nw = tot_a - tot_l
        ratio = (
            float((tot_l.amount / tot_a.amount).quantize(Decimal("0.0001")))
            if tot_a.amount > 0
            else (1.0 if tot_l.amount > 0 else 0.0)
        )
        snap = NetWorthSnapshot(
            as_of=as_of,
            total_assets=tot_a,
            total_liabilities=tot_l,
            net_worth=nw,
            liquid_assets=assets.liquid_total(),
            debt_to_asset_ratio=ratio,
        )
        self.snapshots.append(snap)
        self.snapshots.sort(key=lambda s: s.as_of)
        return snap

    def growth_since_start(self) -> Money | None:
        """Return absolute net worth change from first to latest snapshot."""
        if len(self.snapshots) < 2:
            return None
        return self.snapshots[-1].net_worth - self.snapshots[0].net_worth

    def growth_rate_pct(self) -> float | None:
        """Return percentage net worth growth from first to latest snapshot."""
        if len(self.snapshots) < 2:
            return None
        start = self.snapshots[0].net_worth.amount
        if start == 0:
            return None
        delta = self.snapshots[-1].net_worth.amount - start
        return float(((delta / abs(start)) * Decimal("100")).quantize(Decimal("0.01")))


class BusinessPnLReport(BaseModel):
    """Profit and Loss statement for business financial analysis."""

    entity_name: str
    currency: str
    revenue: Money
    cost_of_goods_sold: Money
    gross_profit: Money
    operating_expenses: Money
    ebit: Money
    taxes_and_interest: Money
    net_income: Money
    gross_margin_pct: float | None
    operating_margin_pct: float | None
    net_margin_pct: float | None


def calculate_business_pnl(
    entity_name: str,
    revenue: Decimal | int | float | str,
    cogs: Decimal | int | float | str = 0,
    operating_expenses: Decimal | int | float | str = 0,
    taxes_and_interest: Decimal | int | float | str = 0,
    currency: str = "USD",
) -> BusinessPnLReport:
    """Compute a business Profit & Loss summary with exact margins."""
    curr = validate_currency_code(currency)
    rev = Money(amount=revenue, currency=curr)
    cost = Money(amount=cogs, currency=curr)
    opex = Money(amount=operating_expenses, currency=curr)
    tax_int = Money(amount=taxes_and_interest, currency=curr)

    gross = rev - cost
    ebit = gross - opex
    net = ebit - tax_int

    def _pct(num: Decimal, den: Decimal) -> float | None:
        if den <= 0:
            return None
        return float(((num / den) * Decimal("100")).quantize(Decimal("0.01")))

    return BusinessPnLReport(
        entity_name=entity_name,
        currency=curr,
        revenue=rev,
        cost_of_goods_sold=cost,
        gross_profit=gross,
        operating_expenses=opex,
        ebit=ebit,
        taxes_and_interest=tax_int,
        net_income=net,
        gross_margin_pct=_pct(gross.amount, rev.amount),
        operating_margin_pct=_pct(ebit.amount, rev.amount),
        net_margin_pct=_pct(net.amount, rev.amount),
    )
