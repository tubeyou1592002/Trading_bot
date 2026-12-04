"""Account-scoped, fail-closed Mofid broker shell."""

from brokers.base import Broker
from brokers.mofid.auth_adapter import MofidAuthenticationAdapter
from brokers.mofid.order_submission import MofidOrderSubmission, MofidSubmissionDisabledError, MofidOrderTransport
from brokers.mofid.calculator_result_store import MOFID_CALCULATOR_RESULTS
from models.order import BUY
from models.trading_state import TradingStateUnavailable
from models.trading_state import TradingState, MarketStatus, market_status_from_code


class MofidBroker(Broker):
    """Minimal account-owned broker; trading operations are intentionally disabled."""

    def __init__(self, adapter_factory=None, *, submission_transport=None,
                 live_trading_enabled=False):
        self._adapter_factory = adapter_factory
        self._submission_transport = submission_transport
        self._adapter = None
        self._account_id = None
        self._submission = None
        self._instrument_provider = None
        self.live_trading_enabled = live_trading_enabled

    @property
    def name(self):
        return "مفید"

    @property
    def adapter(self):
        return self._adapter

    @property
    def account_id(self):
        return self._account_id

    def bind_account_identity(self, account_id):
        if not isinstance(account_id, str) or not account_id.strip():
            raise ValueError("Invalid account id")
        if self._account_id is not None and self._account_id != account_id:
            raise ValueError("Mofid broker is already bound to another account")
        if self._account_id is None:
            if self._adapter_factory is not None:
                adapter = self._adapter_factory(account_id)
                if not isinstance(adapter, MofidAuthenticationAdapter):
                    raise ValueError("Invalid Mofid authentication adapter")
                if adapter.broker_name != self.name:
                    raise ValueError("Mofid adapter broker identity mismatch")
                self._adapter = adapter
            self._submission = MofidOrderSubmission(
                account_id, adapter=self._adapter,
                transport=(self._submission_transport or
                           (MofidOrderTransport(session=self._adapter.http_session)
                            if self._adapter is not None else None)),
            )
            self._account_id = account_id

    def login(self, username, password, **kwargs):
        if self._adapter is None:
            raise RuntimeError("Mofid authentication adapter is unavailable")
        return self._adapter.begin_login(username, password)

    def get_account(self):
        if self._account_id is None:
            raise RuntimeError("Mofid broker is not bound to an account")
        return self._account_id

    def get_instrument(self, nsc_id):
        raise NotImplementedError("Mofid broker instrument detail is provider-owned")

    def place_order(self, order, live=False):
        if not self.live_trading_enabled:
            raise MofidSubmissionDisabledError("Mofid live trading is disabled")
        if not live:
            raise MofidSubmissionDisabledError("Mofid order placement requires live mode")
        if type(getattr(order, "side", None)) is not int or order.side != BUY:
            raise MofidSubmissionDisabledError("Mofid live submission supports BUY only")
        if self._submission is None or self._adapter is None or not self._adapter.is_authenticated():
            raise MofidSubmissionDisabledError("Mofid account is not authenticated")
        ins_code = getattr(order, "ins_code", None)
        matches = [(source, details) for source, details in self._instrument_provider._cache.values()
                   if getattr(source, "ins_code", None) == ins_code] if self._instrument_provider else []
        if len(matches) != 1:
            raise MofidSubmissionDisabledError("Mofid instrument identity is unavailable")
        source, details = matches[0]
        if getattr(order, "nsc_id", None) != details.nsc_id:
            raise MofidSubmissionDisabledError("Mofid instrument identity mismatch")
        latest = MOFID_CALCULATOR_RESULTS.matches(
            self._account_id, broker_name=self.name, ins_code=ins_code,
            side=order.side, price=order.price, quantity=order.quantity,
        )
        if latest is None:
            raise MofidSubmissionDisabledError("Latest Mofid BUY calculator result is required")
        return self._submission.submit_order(
            order, details, origin="desktop",
            create_date_time=order.creation_date.strftime("%Y-%m-%d %H:%M:%S"),
        )

    def cancel_order(self, order_id):
        raise MofidSubmissionDisabledError("Mofid order cancellation is disabled")

    def get_trading_state(self, nsc_id):
        provider = self._instrument_provider
        if provider is None or not isinstance(nsc_id, str) or not nsc_id:
            raise TradingStateUnavailable("Mofid trading state identity is unavailable")
        try:
            matches = [(source, details) for source, details in provider._cache.values()
                       if details.nsc_id == nsc_id]
            if len(matches) != 1:
                raise ValueError
            source, _ = matches[0]
            ins_code = getattr(source, "ins_code", None)
            if not isinstance(ins_code, str) or not ins_code:
                raise ValueError
            rows = provider._tsetmc.get_trading_state(ins_code)
            valid = [row for row in rows if type(row) is dict and
                     str(row.get("insCode")) == ins_code and
                     type(row.get("dEven")) is int and type(row.get("hEven")) is int]
            if not valid:
                raise ValueError
            latest = max(valid, key=lambda row: (row["dEven"], row["hEven"]))
            code = latest.get("cEtaval")
            status = market_status_from_code(code)
            if status is None:
                raise ValueError
            allowed = code.strip() in {"A", "AR"}
            return TradingState(is_order_entry_allowed=allowed, is_verified=True,
                                source="TSETMC", market_status=status)
        except Exception:
            raise TradingStateUnavailable("Mofid trading state is unavailable") from None

    def get_buy_capacity(self, nsc_id, side_code, fund, price):
        if type(side_code) is not int or side_code != 1:
            raise NotImplementedError("Mofid capacity is BUY-only")
        provider = self._instrument_provider
        if provider is None:
            raise NotImplementedError("Mofid buy capacity is unavailable")
        matches = [details.max_valid_buy_volume for _, details in provider._cache.values()
                   if details.nsc_id == nsc_id]
        if len(matches) != 1 or type(matches[0]) is not int or matches[0] <= 0:
            raise NotImplementedError("Mofid buy capacity is unavailable")
        return matches[0]

    def get_sell_capacity(self, nsc_id, side_code, fund, price):
        raise NotImplementedError("Mofid sell capacity is unavailable")
