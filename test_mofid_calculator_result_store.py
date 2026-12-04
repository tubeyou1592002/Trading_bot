import pytest

from brokers.mofid.calculator_result_store import MofidCalculatorResultStore
from brokers.mofid.calculator_evidence_validator import validate_prepared_order_calculator_evidence
from core.order_queue import QueueEntry
from models.order import Order


def test_account_scoped_latest_replaces_and_requires_exact_snapshot():
    store = MofidCalculatorResultStore()
    first = store.record(account_id="A", broker_name="مفید", ins_code="I", side=1,
                        price=10, quantity=2, total=25)
    assert store.matches("A", broker_name="مفید", ins_code="I", side=1,
                         price=10, quantity=2) == first
    assert store.matches("B", broker_name="مفید", ins_code="I", side=1,
                         price=10, quantity=2) is None
    assert store.matches("A", broker_name="مفید", ins_code="I", side=1,
                         price=11, quantity=2) is None
    latest = store.record(account_id="A", broker_name="مفید", ins_code="I", side=1,
                          price=10, quantity=2, total=30)
    assert latest.result_id != first.result_id
    assert store.matches("A", broker_name="مفید", ins_code="I", side=1,
                         price=10, quantity=2).total == 30


@pytest.mark.parametrize("fields", [
    {"account_id": "", "broker_name": "مفید", "ins_code": "I", "side": 1, "price": 1, "quantity": 1, "total": 0},
    {"account_id": "A", "broker_name": "Other", "ins_code": "I", "side": 1, "price": 1, "quantity": 1, "total": 0},
    {"account_id": "A", "broker_name": "مفید", "ins_code": "I", "side": 2, "price": 1, "quantity": 1, "total": 0},
])
def test_rejects_invalid_calculator_record(fields):
    with pytest.raises(ValueError):
        MofidCalculatorResultStore().record(**fields)


def _prepared_evidence():
    store = MofidCalculatorResultStore()
    result = store.record(account_id="A", broker_name="مفید", ins_code="I",
                          side=1, price=10, quantity=2, total=25)
    order = Order("N", 1, 10, 2, ins_code="I")
    order.mofid_buy_calculator_account_id = "A"
    order.mofid_buy_calculator_broker_name = "مفید"
    order.mofid_buy_calculator_ins_code = "I"
    order.mofid_buy_calculator_side = 1
    order.mofid_buy_calculator_price = 10
    order.mofid_buy_calculator_quantity = 2
    order.mofid_buy_calculator_total = 25
    order.mofid_buy_calculator_result_id = result.result_id
    return store, QueueEntry(order, "A", "مفید"), result


def test_prepared_order_evidence_accepts_exact_latest_result():
    store, entry, result = _prepared_evidence()
    assert validate_prepared_order_calculator_evidence(entry, store.latest("A")) == (
        True, "latest calculator evidence matches"
    )


@pytest.mark.parametrize("field,value", [
    ("account_id", "B"), ("broker_name", "Other"), ("ins_code", "J"),
    ("side", 2), ("price", 11), ("quantity", 3), ("total", 26),
    ("result_id", "replaced"),
])
def test_prepared_order_evidence_rejects_mismatched_or_replaced_latest_result(field, value):
    _, entry, result = _prepared_evidence()
    from dataclasses import replace
    assert validate_prepared_order_calculator_evidence(entry, replace(result, **{field: value}))[0] is False


@pytest.mark.parametrize("field,value", [
    ("account_id", "B"), ("broker_name", "Other"), ("ins_code", "J"),
    ("side", 2), ("price", 11), ("quantity", 3), ("total", 26),
    ("result_id", "replaced"),
])
def test_prepared_order_evidence_rejects_order_snapshot_mismatch(field, value):
    from dataclasses import replace
    _, entry, result = _prepared_evidence()
    changed = replace(entry.order, **{
        {"account_id": "mofid_buy_calculator_account_id",
         "broker_name": "mofid_buy_calculator_broker_name",
         "ins_code": "mofid_buy_calculator_ins_code",
         "side": "mofid_buy_calculator_side",
         "price": "mofid_buy_calculator_price",
         "quantity": "mofid_buy_calculator_quantity",
         "total": "mofid_buy_calculator_total",
         "result_id": "mofid_buy_calculator_result_id"}[field]: value
    })
    changed_entry = replace(entry, order=changed)
    assert validate_prepared_order_calculator_evidence(changed_entry, result)[0] is False


@pytest.mark.parametrize("field,value", [
    ("ins_code", ""), ("side", True), ("price", True), ("price", 0),
    ("quantity", 1.0), ("quantity", 0), ("mofid_buy_calculator_total", True),
    ("mofid_buy_calculator_total", -1),
    ("mofid_buy_calculator_account_id", ""),
    ("mofid_buy_calculator_broker_name", None),
    ("mofid_buy_calculator_ins_code", ""),
    ("mofid_buy_calculator_side", True),
    ("mofid_buy_calculator_price", 10.0),
    ("mofid_buy_calculator_quantity", False),
    ("mofid_buy_calculator_result_id", ""),
])
def test_prepared_order_evidence_rejects_malformed_but_matching_order_values(field, value):
    from dataclasses import replace
    _, entry, result = _prepared_evidence()
    changed = replace(entry.order, **{field: value})
    changed_entry = replace(entry, order=changed)
    assert validate_prepared_order_calculator_evidence(changed_entry, result)[0] is False


@pytest.mark.parametrize("field,value", [
    ("account_id", ""), ("broker_name", None), ("ins_code", ""),
    ("side", True), ("price", 10.0), ("price", 0), ("quantity", False),
    ("quantity", 0), ("total", True), ("total", -1), ("result_id", ""),
])
def test_prepared_order_evidence_rejects_malformed_but_matching_latest_values(field, value):
    from dataclasses import replace
    _, entry, result = _prepared_evidence()
    assert validate_prepared_order_calculator_evidence(
        entry, replace(result, **{field: value})
    )[0] is False
