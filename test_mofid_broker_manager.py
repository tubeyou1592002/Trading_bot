"""Offline tests for Mofid account selection and fail-closed wiring."""

import pytest

from brokers.manager import BrokerManager
from brokers.mofid.auth_adapter import MofidAuthenticationAdapter
from brokers.mofid.broker import MofidBroker
from brokers.mofid.instrument_provider import MofidInstrumentProvider
from brokers.mofid.order_submission import MofidSubmissionDisabledError
from brokers.agaah import AgaahBroker
from models.trading_state import TradingStateUnavailable
from types import SimpleNamespace


def _adapter_factory(account_id):
    return MofidAuthenticationAdapter(
        client_id="offline", redirect_uri="https://example.test/callback",
        build_no="offline", platform_info="offline-agent",
    )


def test_mofid_selection_and_per_account_instances_are_isolated():
    manager = BrokerManager()
    assert "مفید" in manager.names()
    first = MofidBroker(_adapter_factory)
    second = MofidBroker(_adapter_factory)
    manager.register("مفید تست", first, lambda broker: MofidInstrumentProvider(None, broker.adapter, broker=broker),
                     broker_factory=lambda: MofidBroker(_adapter_factory))
    resolved_a = manager.get_for_account("a", "مفید تست")
    resolved_b = manager.get_for_account("b", "مفید تست")
    assert resolved_a is not resolved_b
    assert resolved_a.account_id == "a" and resolved_b.account_id == "b"
    assert resolved_a.adapter is not resolved_b.adapter
    assert manager.get("مفید") is not None


def test_mofid_account_provider_uses_exact_broker_and_isolation():
    manager = BrokerManager()
    manager._broker_factories["مفید"] = lambda: MofidBroker(_adapter_factory)
    provider_a = manager.get_instrument_provider_for_account("a", "مفید")
    provider_b = manager.get_instrument_provider_for_account("b", "مفید")
    assert provider_a is not provider_b
    assert provider_a._broker is manager.get_for_account("a", "مفید")
    assert provider_b._broker is manager.get_for_account("b", "مفید")
    assert provider_a._adapter is provider_a._broker.adapter
    assert provider_b._adapter is provider_b._broker.adapter
    assert provider_a._tsetmc is not None and provider_b._tsetmc is not None
    assert provider_a._tsetmc is not provider_b._tsetmc


def test_both_mofid_provider_resolvers_pair_client_adapter_and_broker(monkeypatch):
    class SpyTsetmc:
        def __init__(self):
            self.calls = []

        def get_info(self, ins_code):
            self.calls.append(ins_code)

    clients = []

    def make_client():
        client = SpyTsetmc()
        clients.append(client)
        return client

    monkeypatch.setattr("brokers.manager.TSETMC", make_client)
    manager = BrokerManager()

    shared_broker = manager.get("مفید")
    with pytest.raises(ValueError, match="account-bound adapter"):
        manager.get_instrument_provider("مفید")
    assert "مفید" not in manager.providers
    assert shared_broker.adapter is None

    account_provider = manager.get_instrument_provider_for_account("isolated", "مفید")
    account_broker = manager.get_for_account("isolated", "مفید")
    assert isinstance(account_provider, MofidInstrumentProvider)
    assert account_provider._broker is account_broker
    assert account_provider._adapter is account_broker.adapter
    assert account_provider._broker is not shared_broker
    assert account_provider._adapter is not shared_broker.adapter
    assert account_provider._tsetmc is clients[0]
    assert clients[0].calls == []


def test_manager_enables_live_trading_only_for_account_scoped_mofid():
    manager = BrokerManager()
    mofid = manager.get_for_account("live-account", "مفید")
    agaah = manager.get_for_account("agaah-account", "آگاه")

    assert mofid.live_trading_enabled is True
    assert isinstance(agaah, AgaahBroker)
    assert agaah.live_trading_enabled is False
    assert MofidBroker().live_trading_enabled is False


def test_mofid_unsupported_operations_fail_closed():
    broker = MofidBroker()
    broker.bind_account_identity("account")
    for operation in (lambda: broker.place_order({}, live=True),
                      lambda: broker.cancel_order("order")):
        with pytest.raises(MofidSubmissionDisabledError):
            operation()
    with pytest.raises(TradingStateUnavailable):
        broker.get_trading_state("instrument")
    with pytest.raises(NotImplementedError):
        broker.get_buy_capacity("instrument", 1, None, 10)
    with pytest.raises(NotImplementedError):
        broker.get_sell_capacity("instrument", 2, None, 10)


def test_registration_and_resolution_do_not_call_network(monkeypatch):
    class SpyTsetmc:
        def __init__(self):
            self.calls = []

        def get_info(self, ins_code):
            self.calls.append(ins_code)
            return SimpleNamespace(instrument_id="ISIN", ins_code=ins_code)

    clients = []

    def make_client():
        client = SpyTsetmc()
        clients.append(client)
        return client

    monkeypatch.setattr("brokers.manager.TSETMC", make_client)
    manager = BrokerManager()
    broker = manager.get_for_account("account", "مفید")
    provider = manager.get_instrument_provider_for_account("account", "مفید")
    assert broker.account_id == "account"
    assert broker.adapter is not None
    assert not broker.adapter.is_authenticated()
    assert provider._broker is broker
    assert provider._tsetmc is clients[-1]
    assert provider._tsetmc.calls == []


def test_account_provider_cache_miss_uses_bound_tsetmc_and_adapter(monkeypatch):
    class SpyTsetmc:
        def __init__(self):
            self.calls = []

        def get_info(self, ins_code):
            self.calls.append(ins_code)
            return SimpleNamespace(instrument_id="ISIN", ins_code=ins_code)

    client = SpyTsetmc()
    monkeypatch.setattr("brokers.manager.TSETMC", lambda: client)
    manager = BrokerManager()
    manager._broker_factories["مفید"] = lambda: MofidBroker(_adapter_factory)
    provider = manager.get_instrument_provider_for_account("a", "مفید")
    adapter_calls = []

    def read_symbol_data(path, payload):
        adapter_calls.append((path, payload))
        if path.endswith("symbols/all"):
            return {"symbols": [{"symbolIsin": "ISIN", "symbolName": "Test",
                                 "buyCommission": "0", "sellCommission": "0",
                                 "minDealableCount": 1}]}
        if path.endswith("marketdata/v2"):
            return [{"symbolIsin": "ISIN", "buyRatio": "0",
                     "minValidBuyVolume": 1, "maxValidBuyVolume": 2,
                     "minValidSellVolume": 1, "maxValidSellVolume": 2}]
        return {"symbolISIN": "ISIN"}

    provider._adapter._read_symbol_data = read_symbol_data
    provider.get_instrument("123")
    assert client.calls == ["123"]
    assert len(adapter_calls) == 3
    assert provider._adapter is manager.get_for_account("a", "مفید").adapter
