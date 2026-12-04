from copy import deepcopy
from decimal import Decimal
from types import SimpleNamespace

import pytest

from brokers.mofid.manual_preflight import check_mofid_affordability, check_mofid_buy_eligibility
from models.order import BUY, SELL, Order
from models.trading_state import MarketStatus, TradingState


BROKER = "مفید"
ACCOUNT = "account-1"


def buy_check(state=None, price=10, quantity=2, minimum=1, maximum=3, total=20):
    state = state or TradingState(True, True, market_status=MarketStatus.PERMITTED)
    instrument = SimpleNamespace(
        minimum_order_quantity=minimum, maximum_order_quantity_for_buy=maximum,
    )
    return check_mofid_buy_eligibility(
        trading_state=state, price=price, quantity=quantity,
        instrument=instrument, calculator_total=total,
    )


def test_buy_eligibility_permitted_and_boundaries():
    assert buy_check().allowed
    assert buy_check(quantity=1).allowed
    assert buy_check(quantity=3).allowed


def test_reserved_requires_shared_state_policy_to_allow():
    allowed = TradingState(True, True, market_status=MarketStatus.PERMITTED_RESERVED)
    assert buy_check(state=allowed).allowed
    blocked = TradingState(False, True, market_status=MarketStatus.PERMITTED_RESERVED)
    result = buy_check(state=blocked)
    assert not result.allowed
    assert result.reason_code == "trading_state_policy_discrepancy"


@pytest.mark.parametrize("status", [MarketStatus.PERMITTED_BLOCKED, MarketStatus.PERMITTED_STOPPED, None])
def test_nontradable_or_unknown_state_rejected(status):
    state = TradingState(True, True, market_status=status)
    assert not buy_check(state=state).allowed


def test_unverified_state_rejected():
    state = TradingState(True, False, market_status=MarketStatus.PERMITTED)
    assert not buy_check(state=state).allowed


@pytest.mark.parametrize("minimum,maximum", [(None, 3), (1, None), (-1, 3), (1, -1), (4, 3), (0, 0)])
def test_missing_invalid_or_zero_limits_fail_positive_order(minimum, maximum):
    assert not buy_check(minimum=minimum, maximum=maximum).allowed


@pytest.mark.parametrize("field,value", [("price", True), ("price", 0), ("price", 1.0), ("quantity", True), ("quantity", 0), ("quantity", 1.0), ("total", True), ("total", -1), ("total", 1.0)])
def test_invalid_numeric_inputs_rejected(field, value):
    assert not buy_check(**{field: value}).allowed


def test_quantity_outside_limits_rejected():
    assert not buy_check(quantity=4).allowed


def entry(side=BUY, total=10, account=ACCOUNT, broker=BROKER):
    order = Order("instrument", side, 1, 1, ins_code="instrument", mofid_buy_calculator_total=total)
    order.mofid_buy_calculator_account_id = account
    order.mofid_buy_calculator_broker_name = broker
    order.mofid_buy_calculator_ins_code = order.ins_code
    order.mofid_buy_calculator_side = side
    order.mofid_buy_calculator_price = order.price
    order.mofid_buy_calculator_quantity = order.quantity
    return SimpleNamespace(
        order=order,
        account_id=account,
        broker_name=broker,
    )


def test_affordability_rejects_mismatched_entry_identity():
    item = entry()
    item.order.mofid_buy_calculator_ins_code = "other"
    result = check_mofid_affordability(
        broker_name=BROKER, account_id=ACCOUNT, entries=[item], purchase_power=100,
    )
    assert not result.allowed and result.reason_code == "mismatched_buy_evidence"


def test_buy_eligibility_checks_bound_entry_and_max_valid_volume():
    item = entry()
    instrument = SimpleNamespace(minimum_order_quantity=1, max_valid_buy_volume=3)
    instrument.ins_code = item.order.ins_code
    item.order.mofid_buy_calculator_total = 20
    result = check_mofid_buy_eligibility(
        trading_state=TradingState(True, True, market_status=MarketStatus.PERMITTED),
        price=1, quantity=1, instrument=instrument, calculator_total=20, entry=item,
    )
    assert result.allowed
    item.order.quantity = 4
    item.order.mofid_buy_calculator_quantity = 4
    assert check_mofid_buy_eligibility(
        trading_state=TradingState(True, True, market_status=MarketStatus.PERMITTED),
        price=1, quantity=4, instrument=instrument, calculator_total=20, entry=item,
    ).reason_code == "quantity_out_of_range"


@pytest.mark.parametrize("field", ["account", "broker", "instrument", "side", "price", "quantity"])
def test_buy_eligibility_rejects_mismatched_bound_evidence(field):
    item = entry()
    instrument = SimpleNamespace(
        ins_code=item.order.ins_code,
        minimum_order_quantity=1,
        maximum_order_quantity_for_buy=3,
    )
    if field == "account":
        item.account_id = "other"
    elif field == "broker":
        item.broker_name = "آگاه"
    elif field == "instrument":
        item.order.mofid_buy_calculator_ins_code = "other"
    else:
        attribute = {"side": "side", "price": "price", "quantity": "quantity"}[field]
        setattr(item.order, attribute, getattr(item.order, attribute) + 1)

    result = check_mofid_buy_eligibility(
        trading_state=TradingState(True, True, market_status=MarketStatus.PERMITTED),
        price=1, quantity=1, instrument=instrument, calculator_total=10, entry=item,
    )
    assert not result.allowed
    assert result.reason_code == "mismatched_buy_evidence"


@pytest.mark.parametrize("ins_code", [None, "", "other"])
def test_buy_eligibility_rejects_unbound_or_mismatched_instrument(ins_code):
    item = entry()
    instrument = SimpleNamespace(
        ins_code=ins_code,
        minimum_order_quantity=1,
        maximum_order_quantity_for_buy=3,
    )
    result = check_mofid_buy_eligibility(
        trading_state=TradingState(True, True, market_status=MarketStatus.PERMITTED),
        price=1, quantity=1, instrument=instrument, calculator_total=10, entry=item,
    )
    assert not result.allowed
    assert result.reason_code in {"mismatched_instrument", "mismatched_buy_evidence"}


@pytest.mark.parametrize("total", [None, 9, 11])
def test_buy_eligibility_rejects_mismatched_evidence_total(total):
    item = entry(total=10)
    item.order.mofid_buy_calculator_total = total
    instrument = SimpleNamespace(
        ins_code=item.order.ins_code,
        minimum_order_quantity=1,
        maximum_order_quantity_for_buy=3,
    )
    result = check_mofid_buy_eligibility(
        trading_state=TradingState(True, True, market_status=MarketStatus.PERMITTED),
        price=1, quantity=1, instrument=instrument, calculator_total=10, entry=item,
    )
    assert not result.allowed
    assert result.reason_code == "mismatched_buy_evidence"


def test_sums_multiple_buy_calculator_totals_only():
    result = check_mofid_affordability(
        broker_name=BROKER, account_id=ACCOUNT,
        entries=[entry(total=10), entry(total=20)], purchase_power=30,
    )
    assert (result.allowed, result.total_buy_required) == (True, 30)


def test_exact_boundary_passes():
    result = check_mofid_affordability(
        broker_name=BROKER, account_id=ACCOUNT,
        entries=[entry(total=30)], purchase_power=30,
    )
    assert result.allowed


def test_insufficient_purchase_power_fails():
    result = check_mofid_affordability(
        broker_name=BROKER, account_id=ACCOUNT,
        entries=[entry(total=31)], purchase_power=30,
    )
    assert not result.allowed
    assert result.reason_code == "insufficient_purchase_power"


@pytest.mark.parametrize("value", [None, -1, True, 1.0, "1"])
def test_missing_or_invalid_buy_total_fails(value):
    result = check_mofid_affordability(
        broker_name=BROKER, account_id=ACCOUNT,
        entries=[entry(total=value)], purchase_power=100,
    )
    assert not result.allowed
    assert result.reason_code == "invalid_buy_total"


def test_sell_only_does_not_consume_power_or_require_total():
    result = check_mofid_affordability(
        broker_name=BROKER, account_id=ACCOUNT,
        entries=[entry(side=SELL, total=None)], purchase_power=0,
    )
    assert result.allowed and result.total_buy_required == 0


@pytest.mark.parametrize("side", [True, False, 1.0, Decimal("1"), "1", None])
def test_non_exact_int_order_side_is_rejected(side):
    result = check_mofid_affordability(
        broker_name=BROKER, account_id=ACCOUNT,
        entries=[entry(side=side)], purchase_power=100,
    )
    assert not result.allowed and result.reason_code == "invalid_order_side"


def test_empty_batch_is_denied():
    result = check_mofid_affordability(
        broker_name=BROKER, account_id=ACCOUNT, entries=[], purchase_power=0,
    )
    assert not result.allowed and result.reason_code == "empty_batch"


@pytest.mark.parametrize("broker,account", [("آگاه", ACCOUNT), (BROKER, ""), (BROKER, " \t\n")])
def test_wrong_explicit_destination_rejected(broker, account):
    result = check_mofid_affordability(
        broker_name=broker, account_id=account, entries=[entry()], purchase_power=100,
    )
    assert not result.allowed


@pytest.mark.parametrize("item", [entry(account="other"), entry(broker="آگاه")])
def test_mixed_entry_destination_rejected(item):
    result = check_mofid_affordability(
        broker_name=BROKER, account_id=ACCOUNT, entries=[item], purchase_power=100,
    )
    assert not result.allowed and result.reason_code == "mixed_destination"


@pytest.mark.parametrize("balance", [True, float("nan"), float("inf"), -1])
def test_invalid_balance_rejected(balance):
    result = check_mofid_affordability(
        broker_name=BROKER, account_id=ACCOUNT, entries=[entry()], purchase_power=balance,
    )
    assert not result.allowed and result.reason_code == "invalid_purchase_power"


def test_input_is_not_mutated():
    items = [entry(total=10), entry(side=SELL, total=-1)]
    before = deepcopy(items)
    check_mofid_affordability(
        broker_name=BROKER, account_id=ACCOUNT, entries=items, purchase_power=10,
    )
    assert items == before
