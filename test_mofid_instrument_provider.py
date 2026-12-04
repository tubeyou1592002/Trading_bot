from dataclasses import asdict, fields
from types import SimpleNamespace

import pytest

from brokers.base import InstrumentLookupError
from brokers.mofid.instrument_provider import MofidInstrumentProvider
from models.broker_instrument import BrokerInstrument


INS_CODE = "123"
ISIN = "ISIN-123"


class FakeTsetmc:
    def get_info(self, ins_code):
        return SimpleNamespace(instrument_id=ISIN, ins_code=ins_code)


class FakeAdapter:
    def __init__(self, commission="0.01", ratio="0.02", sell_commission="0.03",
                 volumes=None):
        self.commission, self.ratio = commission, ratio
        self.sell_commission = sell_commission
        self.calls = 0
        self.volumes = volumes or {"minValidBuyVolume": 1, "maxValidBuyVolume": 100,
                                   "minValidSellVolume": 2, "maxValidSellVolume": 200}

    def _read_symbol_data(self, path, payload):
        self.calls += 1
        if path.endswith("symbols/all"):
            return {"symbols": [{"symbolIsin": ISIN, "symbolName": "Test Symbol",
                                 "buyCommission": self.commission,
                                 "sellCommission": self.sell_commission,
                                 "hidePrice": "0.5", "csize": 1,
                                 "minDealableCount": 1}]}
        if path.endswith("marketdata/v2"):
            return [{"symbolIsin": ISIN, "buyRatio": self.ratio, **self.volumes}]
        return {"symbolISIN": ISIN}


def test_provider_preserves_validated_catalogue_commission_and_market_ratio():
    adapter = FakeAdapter()
    _, details = MofidInstrumentProvider(FakeTsetmc(), adapter).get_instrument(INS_CODE)
    assert str(details.buy_commission) == "0.01"
    assert str(details.sell_commission) == "0.03"
    assert str(details.buy_ratio) == "0.02"
    assert details.name == "Test Symbol"
    assert "sell_commission" in {field.name for field in fields(BrokerInstrument)}
    assert asdict(details)["sell_commission"] == details.sell_commission
    assert details.buy_commission != details.sell_commission
    assert (details.min_valid_buy_volume, details.max_valid_buy_volume,
            details.min_valid_sell_volume, details.max_valid_sell_volume) == (1, 100, 2, 200)
    assert adapter.calls == 3


@pytest.mark.parametrize("commission,ratio", [
    (None, "0.02"), ("NaN", "0.02"), ("Infinity", "0.02"),
    ("-0.01", "0.02"), ("0.01", None), ("0.01", "NaN"),
    ("0.01", "Infinity"), ("0.01", "-0.02"), (True, "0.02"),
])
def test_provider_rejects_invalid_pricing_fields(commission, ratio):
    provider = MofidInstrumentProvider(FakeTsetmc(), FakeAdapter(commission, ratio))
    with pytest.raises(InstrumentLookupError):
        provider.get_instrument(INS_CODE)


def test_provider_reports_missing_pricing_field_without_response_values():
    provider = MofidInstrumentProvider(FakeTsetmc(), FakeAdapter(commission=None))
    with pytest.raises(InstrumentLookupError) as caught:
        provider.get_instrument(INS_CODE)
    assert caught.value.stage == "pricing_metadata"
    assert caught.value.reason_code == "PRICING_FIELD_INVALID"
    assert caught.value.diagnostic == {"field": "buyCommission"}
    assert "buyCommission" in str(caught.value)


def test_provider_rejects_missing_or_invalid_sell_commission_without_fallback():
    for sell_commission in (None, "NaN", "-0.01"):
        provider = MofidInstrumentProvider(
            FakeTsetmc(), FakeAdapter(commission="0.01", sell_commission=sell_commission)
        )
        with pytest.raises(InstrumentLookupError) as caught:
            provider.get_instrument(INS_CODE)
        assert caught.value.diagnostic == {"field": "sellCommission"}


@pytest.mark.parametrize("field,value", [
    ("minValidBuyVolume", None), ("maxValidBuyVolume", True),
    ("minValidSellVolume", 1.5), ("maxValidSellVolume", float("nan")),
    ("minValidBuyVolume", float("inf")), ("maxValidBuyVolume", -1),
    ("minValidSellVolume", "2"),
])
def test_provider_fails_closed_for_invalid_valid_volumes(field, value):
    volumes = {"minValidBuyVolume": 1, "maxValidBuyVolume": 100,
               "minValidSellVolume": 2, "maxValidSellVolume": 200}
    volumes[field] = value
    adapter = FakeAdapter(volumes=volumes)
    with pytest.raises(InstrumentLookupError):
        MofidInstrumentProvider(FakeTsetmc(), adapter).get_instrument(INS_CODE)
    assert adapter.calls == 2


@pytest.mark.parametrize("field", [
    "minValidBuyVolume", "maxValidBuyVolume",
    "minValidSellVolume", "maxValidSellVolume",
])
def test_provider_accepts_integer_valid_volume_for_each_field(field):
    volumes = {"minValidBuyVolume": 1, "maxValidBuyVolume": 100,
               "minValidSellVolume": 2, "maxValidSellVolume": 200}
    volumes[field] = 7630
    _, details = MofidInstrumentProvider(
        FakeTsetmc(), FakeAdapter(volumes=volumes)
    ).get_instrument(INS_CODE)
    attribute = {
        "minValidBuyVolume": "min_valid_buy_volume",
        "maxValidBuyVolume": "max_valid_buy_volume",
        "minValidSellVolume": "min_valid_sell_volume",
        "maxValidSellVolume": "max_valid_sell_volume",
    }[field]
    assert getattr(details, attribute) == 7630


@pytest.mark.parametrize("field", [
    "minValidBuyVolume", "maxValidBuyVolume",
    "minValidSellVolume", "maxValidSellVolume",
])
def test_provider_rejects_integral_float_valid_volume_for_each_field(field):
    volumes = {"minValidBuyVolume": 1, "maxValidBuyVolume": 100,
               "minValidSellVolume": 2, "maxValidSellVolume": 200}
    volumes[field] = 7630.0
    with pytest.raises(InstrumentLookupError):
        MofidInstrumentProvider(
            FakeTsetmc(), FakeAdapter(volumes=volumes)
        ).get_instrument(INS_CODE)


def test_provider_preserves_zero_valid_volume_without_interpreting_it():
    volumes = {"minValidBuyVolume": 0, "maxValidBuyVolume": 0,
               "minValidSellVolume": 0, "maxValidSellVolume": 0}
    _, details = MofidInstrumentProvider(
        FakeTsetmc(), FakeAdapter(volumes=volumes)
    ).get_instrument(INS_CODE)
    assert (details.min_valid_buy_volume, details.max_valid_buy_volume,
            details.min_valid_sell_volume, details.max_valid_sell_volume) == (0, 0, 0, 0)


def test_provider_reports_tsetmc_lookup_failure_stage():
    class FailedTsetmc:
        def get_info(self, ins_code):
            raise RuntimeError("private body")

    with pytest.raises(InstrumentLookupError) as caught:
        MofidInstrumentProvider(FailedTsetmc(), FakeAdapter()).get_instrument(INS_CODE)
    assert caught.value.stage == "tsetmc_lookup"
    assert caught.value.reason_code == "LOOKUP_FAILED"
    assert "private body" not in str(caught.value)
