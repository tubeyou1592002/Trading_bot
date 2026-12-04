"""Purely offline diagnostic for Mofid confirmation preparation."""

from dataclasses import dataclass

from brokers.mofid.calculator_result_store import MOFID_CALCULATOR_RESULTS
from brokers.mofid.calculator_evidence_validator import (
    validate_prepared_order_calculator_evidence,
)
from core.order_queue import QueueEntry
from models.order import Order


@dataclass(frozen=True)
class _CalculatorResult:
    account_id: str
    broker_name: str
    ins_code: str
    side: int
    price: int
    quantity: int
    total: int
    result_id: str


class _FakeCalculatorRegistry:
    def __init__(self, result):
        self.result = result

    def latest(self, account_id):
        return self.result if self.result and self.result.account_id == account_id else None


def _diagnose(entry, registry):
    """Run the offline preconfirmation summary; never dispatches."""
    if entry.broker_name != "مفید":
        return {"ready": True, "summary": "Order prepared"}
    allowed, reason = validate_prepared_order_calculator_evidence(
        entry, registry.latest(entry.account_id)
    )
    order = entry.order
    return {
        "ready": allowed,
        "summary": (
            f"{order.ins_code}: {order.quantity} @ {order.price}; "
            f"calculator total {order.mofid_buy_calculator_total}"
            if allowed else f"Not ready: {reason}"
        ),
    }


def _prepared():
    result = _CalculatorResult("acct", "مفید", "ABC", 1, 120, 3, 367, "result-1")
    order = Order("ABC", 1, 120, 3, ins_code="ABC")
    order.mofid_buy_calculator_account_id = result.account_id
    order.mofid_buy_calculator_broker_name = result.broker_name
    order.mofid_buy_calculator_ins_code = result.ins_code
    order.mofid_buy_calculator_side = result.side
    order.mofid_buy_calculator_price = result.price
    order.mofid_buy_calculator_quantity = result.quantity
    order.mofid_buy_calculator_total = result.total
    order.mofid_buy_calculator_result_id = result.result_id
    return QueueEntry(order, result.account_id, result.broker_name), result


def test_valid_evidence_shows_expected_confirmation_summary():
    entry, result = _prepared()
    assert _diagnose(entry, _FakeCalculatorRegistry(result)) == {
        "ready": True,
        "summary": "ABC: 3 @ 120; calculator total 367",
    }


def test_real_ui_queue_and_result_registry_feed_offline_preconfirmation():
    """Exercise real calculator confirmation and queue creation, stopping pre-dispatch."""
    from types import SimpleNamespace
    from PySide6.QtWidgets import QApplication

    from core.order_queue import OrderQueue
    from models.instrument import Instrument
    from ui.account_store import AccountStore
    from ui.order_configuration_page import OrderConfigurationPage

    MOFID_CALCULATOR_RESULTS._latest_by_account.clear()
    app = QApplication.instance() or QApplication([])
    store = AccountStore(repository=False)
    store.add("acct", "مفید", "Offline")
    store.set_active("acct")
    queue = OrderQueue()
    page = OrderConfigurationPage(store, order_queue=queue)
    page.config.select_instrument(Instrument(symbol="ABC", name="ABC", ins_code="ABC"))
    page._order_nsc_id = "ABC"
    page._order_identity_account = "acct"
    page._order_identity_broker = "مفید"
    page._order_identity_instrument = "ABC"
    page._order_identity_scope = ("acct", "مفید", "ABC")
    page._order_authorization = lambda *_: SimpleNamespace(authorized=True)
    page._buy_preview_dialog_snapshot = ("acct", "مفید", "ABC", "ABC", 120, 0, 1)
    page._buy_preview_snapshot_value = page._buy_preview_dialog_snapshot + (1000,)
    page.preview_price_input = type("Input", (), {"text": lambda self: "120"})()
    page.preview_amount_input = type("Input", (), {"text": lambda self: "1000"})()
    page._buy_preview_result = {"price": 120, "quantity": 3, "amount": 360,
                                "fee": 7, "total": 367}
    page.preview_confirm_button = type("Button", (), {"setEnabled": lambda *_: None})()
    page._buy_preview_dialog = type("Dialog", (), {"accept": lambda *_: None})()

    page._apply_buy_preview()
    saved = MOFID_CALCULATOR_RESULTS.latest("acct")
    assert saved is not None
    assert (saved.account_id, saved.broker_name, saved.ins_code, saved.side,
            saved.price, saved.quantity, saved.total) == (
                "acct", "مفید", "ABC", 1, 120, 3, 367)
    assert page._on_add_to_queue()
    entry = queue.list_pending()[0]
    assert entry.order is queue.list_pending()[0].order
    assert (entry.order.mofid_buy_calculator_account_id,
            entry.order.mofid_buy_calculator_broker_name,
            entry.order.mofid_buy_calculator_ins_code,
            entry.order.mofid_buy_calculator_side,
            entry.order.mofid_buy_calculator_price,
            entry.order.mofid_buy_calculator_quantity,
            entry.order.mofid_buy_calculator_total,
            entry.order.mofid_buy_calculator_result_id) == (
                saved.account_id, saved.broker_name, saved.ins_code, saved.side,
                saved.price, saved.quantity, saved.total, saved.result_id)
    summary = _diagnose(entry, MOFID_CALCULATOR_RESULTS)
    assert summary == {"ready": True,
                       "summary": "ABC: 3 @ 120; calculator total 367"}

    from dataclasses import replace
    assert not _diagnose(entry, _FakeCalculatorRegistry(
        replace(saved, result_id="replacement")))['ready']
    account_mismatch = replace(entry, account_id="other")
    assert not _diagnose(account_mismatch, MOFID_CALCULATOR_RESULTS)['ready']
    page.close()
    app.processEvents()


def test_missing_replaced_and_mismatched_evidence_is_not_ready():
    from dataclasses import replace

    entry, result = _prepared()
    assert "Not ready: latest calculator result is missing" in _diagnose(
        entry, _FakeCalculatorRegistry(None)
    )["summary"]
    assert "Not ready" in _diagnose(
        entry, _FakeCalculatorRegistry(replace(result, result_id="replacement"))
    )["summary"]
    changed = replace(entry.order, mofid_buy_calculator_price=121)
    assert "Not ready" in _diagnose(
        replace(entry, order=changed), _FakeCalculatorRegistry(result)
    )["summary"]


def test_non_mofid_preconfirmation_behavior_is_unchanged():
    from dataclasses import replace

    entry, _ = _prepared()
    other = replace(entry, broker_name="Other")
    assert _diagnose(other, _FakeCalculatorRegistry(None)) == {
        "ready": True, "summary": "Order prepared"
    }
