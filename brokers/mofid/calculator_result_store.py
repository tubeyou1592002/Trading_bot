"""Process-local, account-scoped latest Mofid BUY calculator evidence."""

from dataclasses import dataclass
from threading import RLock
from uuid import uuid4


@dataclass(frozen=True)
class CalculatorResult:
    result_id: str
    account_id: str
    broker_name: str
    ins_code: str
    side: int
    price: int
    quantity: int
    total: int


class MofidCalculatorResultStore:
    """Keep exactly one confirmed calculation per account in this process."""

    def __init__(self):
        self._latest_by_account = {}
        self._lock = RLock()

    def record(self, *, account_id, broker_name, ins_code, side, price, quantity, total):
        if (not isinstance(account_id, str) or not account_id
                or broker_name != "مفید" or not isinstance(ins_code, str) or not ins_code
                or type(side) is not int or side != 1
                or type(price) is not int or price <= 0
                or type(quantity) is not int or quantity <= 0
                or type(total) is not int or total < 0):
            raise ValueError("invalid Mofid BUY calculator result")
        result = CalculatorResult(
            uuid4().hex, account_id, broker_name, ins_code, side, price, quantity, total
        )
        with self._lock:
            self._latest_by_account[account_id] = result
        return result

    def latest(self, account_id):
        with self._lock:
            return self._latest_by_account.get(account_id)

    def matches(self, account_id, *, broker_name, ins_code, side, price, quantity):
        result = self.latest(account_id)
        return result if result is not None and (
            result.account_id, result.broker_name, result.ins_code,
            result.side, result.price, result.quantity,
        ) == (account_id, broker_name, ins_code, side, price, quantity) else None


MOFID_CALCULATOR_RESULTS = MofidCalculatorResultStore()
