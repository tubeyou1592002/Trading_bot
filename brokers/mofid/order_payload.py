"""Pure construction of the documented daily regular-stock Mofid order body.

``createDateTime`` is only known to be a string in the sanitized Network
sample. The caller must supply its already-formatted value; this mapper does
not choose locale or timezone semantics.
"""

from decimal import Decimal, InvalidOperation, ROUND_CEILING, ROUND_FLOOR

from models.order import BUY, SELL


class MofidOrderPayloadValidationError(ValueError):
    """An order cannot be represented safely by the supported payload."""


def _decimal(value, field):
    if isinstance(value, bool) or not isinstance(value, (int, float, str, Decimal)):
        raise MofidOrderPayloadValidationError(f"{field} must be a finite number")
    try:
        result = Decimal(str(value))
    except (InvalidOperation, ValueError):
        raise MofidOrderPayloadValidationError(f"{field} must be a finite number") from None
    if not result.is_finite():
        raise MofidOrderPayloadValidationError(f"{field} must be a finite number")
    return result


def build_order_payload(order, instrument, *, origin, create_date_time):
    """Build the exact daily-stock payload; no input objects are mutated."""
    if type(order.side) is not int or order.side not in (BUY, SELL):
        raise MofidOrderPayloadValidationError("side must be BUY (1) or SELL (2)")
    for field in ("price", "quantity"):
        value = getattr(order, field, None)
        if type(value) is not int or value <= 0:
            raise MofidOrderPayloadValidationError(f"{field} must be a positive integer")
    if order.validity_type != 0:
        raise MofidOrderPayloadValidationError("validity_type must be daily (0)")
    if not isinstance(create_date_time, str) or not create_date_time.strip():
        raise MofidOrderPayloadValidationError("createDateTime must be non-empty text")
    origins = {"desktop": 34, "mobile": 33}
    if origin not in origins:
        raise MofidOrderPayloadValidationError("origin must be 'desktop' or 'mobile'")
    isin = getattr(instrument, "nsc_id", None)
    name = getattr(instrument, "name", None)
    if not isinstance(isin, str) or not isin.strip():
        raise MofidOrderPayloadValidationError("instrument nsc_id (symbolIsin) is required")
    if not isinstance(name, str) or not name.strip():
        raise MofidOrderPayloadValidationError("instrument name (symbolName) is required")
    commission_field = "buy_commission" if order.side == BUY else "sell_commission"
    commission = _decimal(getattr(instrument, commission_field, None), commission_field)
    csize = _decimal(getattr(instrument, "csize", None), "csize")
    hide_price = _decimal(getattr(instrument, "hide_price", None), "hide_price")
    if commission < 0 or csize <= 0 or hide_price < 0:
        raise MofidOrderPayloadValidationError("commission/hide_price must be nonnegative and csize positive")
    q, p = Decimal(order.quantity), Decimal(order.price)
    if order.side == BUY:
        total = (q * (p * (1 + commission) + hide_price) * csize).to_integral_value(rounding=ROUND_CEILING)
        wire_side = 0
    else:
        total = (q * p * (1 - commission) * csize).to_integral_value(rounding=ROUND_FLOOR)
        wire_side = 1
    return {"order": {
        "price": order.price, "quantity": order.quantity, "side": wire_side,
        "validityType": 0, "createDateTime": create_date_time,
        "commission": float(commission), "symbolIsin": isin, "symbolName": name,
        "orderModelType": 1, "totalValue": int(total), "orderFrom": origins[origin],
    }}
