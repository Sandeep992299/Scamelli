"""Configuration models, constants, and scoring weights for Scamelli."""

from __future__ import annotations

from enum import Enum

from pydantic import BaseModel, Field, model_validator


class CommunicationMode(str, Enum):
    """Supported report presentation styles."""

    PROFESSIONAL = "professional"
    BRUTAL_TRUTH = "brutal_truth"
    EXECUTIVE = "executive"
    SCAMELLI = "scamelli"


class RoastIntensity(str, Enum):
    """Available Lolan Scamelli roast intensity personalities."""

    FRIENDLY = "friendly"
    SAVAGE = "savage"
    BILLIONAIRE = "billionaire"


CURRENCY_SYMBOLS: dict[str, str] = {
    "USD": "$",
    "EUR": "€",
    "GBP": "£",
    "JPY": "¥",
    "AED": "AED ",
    "CHF": "CHF ",
    "CAD": "C$",
    "AUD": "A$",
    "INR": "₹",
    "SGD": "S$",
    "LKR": "Rs ",
}

ZERO_DECIMAL_CURRENCIES: frozenset[str] = frozenset({"JPY", "KRW", "VND"})


class HealthScoreWeights(BaseModel):
    """Transparent configurable weights for the Financial Health Score (sum = 1.0)."""

    savings_rate: float = Field(default=0.25, ge=0.0, le=1.0)
    debt_to_income: float = Field(default=0.20, ge=0.0, le=1.0)
    emergency_coverage: float = Field(default=0.25, ge=0.0, le=1.0)
    cash_flow_margin: float = Field(default=0.15, ge=0.0, le=1.0)
    expense_stability: float = Field(default=0.15, ge=0.0, le=1.0)

    @model_validator(mode="after")
    def _validate_sum(self) -> HealthScoreWeights:
        total = (
            self.savings_rate
            + self.debt_to_income
            + self.emergency_coverage
            + self.cash_flow_margin
            + self.expense_stability
        )
        if abs(total - 1.0) > 1e-6:
            raise ValueError(f"HealthScoreWeights must sum to 1.0, got {total:.4f}")
        return self


class RealityIndexWeights(BaseModel):
    """Configurable weights for the Scamelli Reality Index™ (SRI)."""

    financial_stability: float = Field(default=0.25, ge=0.0, le=1.0)
    luxury_lifestyle: float = Field(default=0.15, ge=0.0, le=1.0)
    executive_confidence: float = Field(default=0.15, ge=0.0, le=1.0)
    cash_liquidity: float = Field(default=0.25, ge=0.0, le=1.0)
    empire_sustainability: float = Field(default=0.20, ge=0.0, le=1.0)

    @model_validator(mode="after")
    def _validate_sum(self) -> RealityIndexWeights:
        total = (
            self.financial_stability
            + self.luxury_lifestyle
            + self.executive_confidence
            + self.cash_liquidity
            + self.empire_sustainability
        )
        if abs(total - 1.0) > 1e-6:
            raise ValueError(f"RealityIndexWeights must sum to 1.0, got {total:.4f}")
        return self


class ScamelliMeterWeights(BaseModel):
    """Configurable weights for the 5 dimensions of The Scamelli Meter™."""

    flex_factor: float = Field(default=0.20, ge=0.0, le=1.0)
    empire_illusion: float = Field(default=0.20, ge=0.0, le=1.0)
    luxury_addiction: float = Field(default=0.20, ge=0.0, le=1.0)
    cash_flow_drama: float = Field(default=0.20, ge=0.0, le=1.0)
    ceo_confidence: float = Field(default=0.20, ge=0.0, le=1.0)

    @model_validator(mode="after")
    def _validate_sum(self) -> ScamelliMeterWeights:
        total = (
            self.flex_factor
            + self.empire_illusion
            + self.luxury_addiction
            + self.cash_flow_drama
            + self.ceo_confidence
        )
        if abs(total - 1.0) > 1e-6:
            raise ValueError(f"ScamelliMeterWeights must sum to 1.0, got {total:.4f}")
        return self


class AnomalyConfig(BaseModel):
    """Thresholds for explainable transaction anomaly detection."""

    zscore_threshold: float = Field(default=2.5, gt=0.0)
    iqr_multiplier: float = Field(default=1.5, gt=0.0)
    duplicate_window_days: int = Field(default=3, ge=0)
    round_amount_min: float = Field(default=500.0, gt=0.0)
    cashflow_spike_ratio: float = Field(default=2.0, gt=1.0)
    enable_ml: bool = Field(default=False)
    ml_contamination: float = Field(default=0.05, gt=0.0, lt=0.5)


class ScamelliConfig(BaseModel):
    """Top-level configuration object for Scamelli."""

    default_currency: str = Field(default="USD", min_length=3, max_length=3)
    default_mode: CommunicationMode = Field(default=CommunicationMode.SCAMELLI)
    roast_intensity: RoastIntensity = Field(default=RoastIntensity.SAVAGE)
    health_weights: HealthScoreWeights = Field(default_factory=HealthScoreWeights)
    reality_weights: RealityIndexWeights = Field(default_factory=RealityIndexWeights)
    meter_weights: ScamelliMeterWeights = Field(default_factory=ScamelliMeterWeights)
    anomaly: AnomalyConfig = Field(default_factory=AnomalyConfig)
    random_seed: int = Field(default=42)
