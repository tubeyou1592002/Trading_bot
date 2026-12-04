import pytest

from models.account import Account
from models.broker_instrument import BrokerInstrument
from models.order import BUY, SELL, Order
from models.order_validator import OrderValidationError, OrderValidator


@pytest.fixture
def fixture_data():
    instrument = BrokerInstrument(
        nsc_id="instrument",
        minimum_order_quantity=1,
        lot_size=1,
        fixed_price_tick=1,
        lower_price_threshold=1,
        upper_price_threshold=100,
        maximum_order_quantity_for_buy=100,
        maximum_order_quantity_for_sell=100,
    )
    account = Account(tradable_balance_t1=100)
    return instrument, account


def validate(order, instrument, account):
    OrderValidator().validate(order, instrument, account)


def test_buy_uses_exact_calculator_total_and_payload_excludes_it(fixture_data):
    instrument, account = fixture_data
    # Calculator total is used instead of the legacy price * quantity amount.
    order = Order("instrument", BUY, 2, 100, mofid_buy_calculator_total=100)
    validate(order, instrument, account)
    assert "mofid_buy_calculator_total" not in order.to_payload()


def test_buy_rejects_insufficient_balance_against_calculator_total(fixture_data):
    instrument, account = fixture_data
    account.tradable_balance_t1 = 99
    order = Order("instrument", BUY, 1, 1, mofid_buy_calculator_total=100)
    with pytest.raises(OrderValidationError):
        validate(order, instrument, account)


@pytest.mark.parametrize("metadata", [-1, True, 1.0, "1"])
def test_buy_rejects_invalid_calculator_total(fixture_data, metadata):
    instrument, account = fixture_data
    order = Order("instrument", BUY, 1, 1, mofid_buy_calculator_total=metadata)
    with pytest.raises(OrderValidationError):
        validate(order, instrument, account)


def test_none_metadata_preserves_price_times_quantity(fixture_data):
    instrument, account = fixture_data
    order = Order("instrument", BUY, 1, 1)
    validate(order, instrument, account)


def test_none_metadata_rejects_insufficient_price_times_quantity(fixture_data):
    instrument, account = fixture_data
    order = Order("instrument", BUY, 11, 10)
    with pytest.raises(OrderValidationError):
        validate(order, instrument, account)


def test_sell_path_ignores_calculator_total(fixture_data):
    instrument, account = fixture_data
    order = Order("instrument", SELL, 1, 1, mofid_buy_calculator_total=-1)
    validate(order, instrument, account)
