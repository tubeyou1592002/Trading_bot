"""Pure offline Mofid affordability check, not wired to runtime authorization.

This contract/test-preparation component must be separately reviewed and
approved before it is injected into manual Live preflight.
"""

from dataclasses import dataclass
import math
from numbers import Real
from typing import Sequence

from models.order import BUY, SELL
from models.trading_state import MarketStatus


@dataclass(frozen=True)
class MofidAffordabilityResult:
    allowed: bool
    reason_code: str
    total_buy_required: int


@dataclass(frozen=True)
class MofidBuyEligibilityResult:
    allowed: bool
    reason_code: str


def check_mofid_buy_eligibility(
    *, trading_state, price, quantity, instrument, calculator_total, entry=None,
) -> MofidBuyEligibilityResult:
    """Validate offline BUY eligibility against explicitly supplied snapshots.

    The caller must supply current TSETMC state and a current Mofid instrument
    snapshot; this helper does not establish freshness or access either source.
    It performs no fee recomputation, I/O, logging, or mutation and is not wired
    into runtime.
    """
    if getattr(trading_state, "is_verified", None) is not True:
        return MofidBuyEligibilityResult(False, "unverified_trading_state")
    if getattr(trading_state, "market_status", None) not in (
        MarketStatus.PERMITTED, MarketStatus.PERMITTED_RESERVED,
    ):
        return MofidBuyEligibilityResult(False, "nontradable_market_status")
    if getattr(trading_state, "is_order_entry_allowed", None) is not True:
        return MofidBuyEligibilityResult(False, "trading_state_policy_discrepancy")
    if type(price) is not int or price <= 0:
        return MofidBuyEligibilityResult(False, "invalid_price")
    if type(quantity) is not int or quantity <= 0:
        return MofidBuyEligibilityResult(False, "invalid_quantity")
    if type(calculator_total) is not int or calculator_total < 0:
        return MofidBuyEligibilityResult(False, "invalid_calculator_total")
    if entry is not None:
        instrument_ins_code = getattr(instrument, "ins_code", None)
        if not isinstance(instrument_ins_code, str) or not instrument_ins_code:
            return MofidBuyEligibilityResult(False, "mismatched_instrument")
        order = getattr(entry, "order", None)
        bound = (
            getattr(order, "mofid_buy_calculator_account_id", None),
            getattr(order, "mofid_buy_calculator_broker_name", None),
            getattr(order, "mofid_buy_calculator_ins_code", None),
            getattr(order, "mofid_buy_calculator_side", None),
            getattr(order, "mofid_buy_calculator_price", None),
            getattr(order, "mofid_buy_calculator_quantity", None),
        )
        actual = (
            getattr(entry, "account_id", None), getattr(entry, "broker_name", None),
            getattr(order, "ins_code", None), getattr(order, "side", None),
            getattr(order, "price", None), getattr(order, "quantity", None),
        )
        if (bound != actual or getattr(order, "mofid_buy_calculator_total", None) != calculator_total
                or getattr(order, "price", None) != price or getattr(order, "quantity", None) != quantity
                or getattr(entry, "broker_name", None) != "مفید"
                or getattr(order, "ins_code", None) != instrument_ins_code
                or getattr(order, "mofid_buy_calculator_ins_code", None) != instrument_ins_code):
            return MofidBuyEligibilityResult(False, "mismatched_buy_evidence")
    minimum = getattr(instrument, "minimum_order_quantity", None)
    if minimum is None:
        minimum = getattr(instrument, "min_valid_buy_volume", None)
    maximum = getattr(instrument, "maximum_order_quantity_for_buy", None)
    if maximum is None:
        maximum = getattr(instrument, "max_valid_buy_volume", None)
    if type(minimum) is not int or minimum < 0 or type(maximum) is not int or maximum < 0:
        return MofidBuyEligibilityResult(False, "invalid_buy_volume_limits")
    if minimum > maximum:
        return MofidBuyEligibilityResult(False, "invalid_buy_volume_limits")
    if not minimum <= quantity <= maximum:
        return MofidBuyEligibilityResult(False, "quantity_out_of_range")
    return MofidBuyEligibilityResult(True, "allowed")


def check_mofid_affordability(
    *, broker_name: str, account_id: str, entries: Sequence,
    purchase_power: Real,
) -> MofidAffordabilityResult:
    """Check explicitly destination-bound entries against supplied power.

    No account/session/network access, I/O, logging, or mutation occurs. This
    component remains unused by runtime until separately reviewed and approved
    for injection into manual Live preflight.
    """
    if broker_name != "مفید" or not isinstance(account_id, str) or not account_id.strip():
        return MofidAffordabilityResult(False, "invalid_destination", 0)
    if isinstance(purchase_power, bool) or not isinstance(purchase_power, Real):
        return MofidAffordabilityResult(False, "invalid_purchase_power", 0)
    if not math.isfinite(purchase_power) or purchase_power < 0:
        return MofidAffordabilityResult(False, "invalid_purchase_power", 0)
    if not entries:
        return MofidAffordabilityResult(False, "empty_batch", 0)

    total = 0
    for entry in entries:
        if (getattr(entry, "account_id", None) != account_id or
                getattr(entry, "broker_name", None) != broker_name):
            return MofidAffordabilityResult(False, "mixed_destination", total)
        order = getattr(entry, "order", entry)
        side = getattr(order, "side", None)
        if type(side) is not int:
            return MofidAffordabilityResult(False, "invalid_order_side", total)
        if side == BUY:
            value = getattr(order, "mofid_buy_calculator_total", None)
            if type(value) is not int or value < 0:
                return MofidAffordabilityResult(False, "invalid_buy_total", total)
            evidence = (
                getattr(order, "mofid_buy_calculator_account_id", None),
                getattr(order, "mofid_buy_calculator_broker_name", None),
                getattr(order, "mofid_buy_calculator_ins_code", None),
                getattr(order, "mofid_buy_calculator_side", None),
                getattr(order, "mofid_buy_calculator_price", None),
                getattr(order, "mofid_buy_calculator_quantity", None),
            )
            identity = (account_id, broker_name, getattr(order, "ins_code", None),
                        side, getattr(order, "price", None), getattr(order, "quantity", None))
            if evidence != identity:
                return MofidAffordabilityResult(False, "mismatched_buy_evidence", total)
            total += value
        elif side != SELL:
            return MofidAffordabilityResult(False, "invalid_order_side", total)

    if total > purchase_power:
        return MofidAffordabilityResult(False, "insufficient_purchase_power", total)
    return MofidAffordabilityResult(True, "allowed", total)
