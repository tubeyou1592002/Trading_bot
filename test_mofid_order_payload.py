from copy import deepcopy
from decimal import Decimal

import pytest

from brokers.mofid.order_payload import build_order_payload, MofidOrderPayloadValidationError
from models.broker_instrument import BrokerInstrument
from models.order import BUY, SELL, Order


def data(side=BUY):
    order = Order("internal", side, 101, 3, validity_type=0)
    instrument = BrokerInstrument(nsc_id="ISIN-1", name="Sample", buy_commission="0.01",
                                  sell_commission="0.02", csize=1.5, hide_price="0.25")
    return order, instrument


def test_buy_payload_ceils_and_maps_origin_without_mutating_inputs():
    order, instrument = data()
    before = deepcopy((order, instrument))
    result = build_order_payload(order, instrument, origin="desktop", create_date_time="provided")
    assert result == {"order": {"price": 101, "quantity": 3, "side": 0, "validityType": 0,
        "createDateTime": "provided", "commission": 0.01, "symbolIsin": "ISIN-1",
        "symbolName": "Sample", "orderModelType": 1, "totalValue": 461, "orderFrom": 34}}
    assert "validityDate" not in result["order"]
    assert (order, instrument) == before


def test_buy_payload_matches_sanitized_network_sample_schema():
    """Conform to observed fields/types without asserting unknown wire semantics."""
    result = build_order_payload(*data(), origin="desktop", create_date_time="provided")
    payload = result["order"]

    # network-discovery.md records only these field names and JSON types; the
    # historical values were redacted. In particular, this does not assert
    # enum meanings or timestamp formatting.
    assert set(result) == {"order"}
    assert set(payload) == {
        "price", "quantity", "side", "validityType", "createDateTime",
        "commission", "symbolIsin", "symbolName", "orderModelType",
        "totalValue", "orderFrom",
    }
    assert type(payload["price"]) in (int, float)
    assert type(payload["quantity"]) in (int, float)
    assert type(payload["side"]) in (int, float)
    assert type(payload["validityType"]) in (int, float)
    assert isinstance(payload["createDateTime"], str)
    assert type(payload["commission"]) in (int, float)
    assert isinstance(payload["symbolIsin"], str)
    assert isinstance(payload["symbolName"], str)
    assert type(payload["orderModelType"]) in (int, float)
    assert type(payload["totalValue"]) in (int, float)
    assert type(payload["orderFrom"]) in (int, float)


def test_sell_payload_floors_and_maps_mobile():
    order, instrument = data(SELL)
    result = build_order_payload(order, instrument, origin="mobile", create_date_time="time")
    assert result["order"] == {"price": 101, "quantity": 3, "side": 1, "validityType": 0,
        "createDateTime": "time", "commission": 0.02, "symbolIsin": "ISIN-1",
        "symbolName": "Sample", "orderModelType": 1, "totalValue": 445, "orderFrom": 33}


@pytest.mark.parametrize("origin", ["unknown", None])
def test_rejects_unknown_origin(origin):
    with pytest.raises(MofidOrderPayloadValidationError, match="origin"):
        build_order_payload(*data(), origin=origin, create_date_time="x")


@pytest.mark.parametrize("field,value", [("side", 3), ("side", True), ("side", 1.0),
    ("side", Decimal("1")), ("price", True), ("price", 1.5),
    ("price", 0), ("quantity", False), ("quantity", 1.0), ("quantity", -1),
    ("validity_type", 1)])
def test_rejects_invalid_order_fields(field, value):
    order, instrument = data()
    setattr(order, field, value)
    with pytest.raises(MofidOrderPayloadValidationError):
        build_order_payload(order, instrument, origin="desktop", create_date_time="x")


@pytest.mark.parametrize("field,value", [("nsc_id", None), ("nsc_id", " "), ("name", None),
    ("name", " "), ("buy_commission", None), ("csize", 0), ("csize", "NaN"),
    ("hide_price", -1)])
def test_rejects_missing_or_invalid_instrument_metadata(field, value):
    order, instrument = data()
    setattr(instrument, field, value)
    with pytest.raises(MofidOrderPayloadValidationError):
        build_order_payload(order, instrument, origin="desktop", create_date_time="x")


def test_create_date_time_must_be_nonempty_text():
    with pytest.raises(MofidOrderPayloadValidationError, match="createDateTime"):
        build_order_payload(*data(), origin="desktop", create_date_time=" ")
