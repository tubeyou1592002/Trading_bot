"""Mofid regular-stock submission using the bound authenticated session."""

from dataclasses import dataclass
from enum import Enum

from brokers.mofid.order_payload import build_order_payload
from brokers.mofid.calculator_result_store import MOFID_CALCULATOR_RESULTS
from models.order import BUY

ORDER_URL = "https://api-mts.orbis.easytrader.ir/core/api/v2/order"


class MofidOrderTransport:
    """One-shot production POST through the account adapter's session."""

    def __init__(self, *, session=None, timeout=(5, 15)):
        self._session = session
        self._timeout = timeout

    @property
    def session(self):
        return self._session

    def send(self, authenticated_session, payload):
        session = getattr(authenticated_session, "_http_session", None)
        if session is None or self._session is not session:
            raise RuntimeError("Mofid transport requires account-bound HTTP session")
        response = session.request(
            "POST", ORDER_URL,
            headers={"Authorization": "Bearer " + authenticated_session.access_token,
                     "Content-Type": "application/json"},
            json=payload, allow_redirects=False, timeout=self._timeout,
        )
        return response


class SubmissionState(str, Enum):
    REJECTED = "REJECTED"
    ACCEPTED = "ACCEPTED"
    UNKNOWN = "UNKNOWN"


@dataclass(frozen=True)
class SubmissionResult:
    state: SubmissionState
    order_id: str | None = None
    message: str | None = None


class MofidSubmissionDisabledError(RuntimeError):
    """Submission is disabled until order authentication is evidenced."""


def classify_order_response(*, http_status, body=None, transport_error=False,
                            parse_error=False):
    """Classify only an unambiguous initial HTTP/application response."""
    if transport_error or parse_error or http_status != 200 or type(body) is not dict:
        return SubmissionResult(SubmissionState.UNKNOWN)
    if type(body.get("isSuccessful")) is not bool:
        return SubmissionResult(SubmissionState.UNKNOWN)
    if body["isSuccessful"] is False:
        return SubmissionResult(SubmissionState.REJECTED, message=body.get("message"))
    order_id = body.get("id")
    if isinstance(order_id, str) and order_id.strip():
        return SubmissionResult(SubmissionState.ACCEPTED, order_id=order_id)
    return SubmissionResult(SubmissionState.UNKNOWN)


class MofidOrderSubmission:
    """Account-bound, evidence-checked Mofid BUY submitter."""

    def __init__(self, account_id, *, adapter=None, transport=None):
        if account_id is None or not str(account_id).strip():
            raise ValueError("account_id is required")
        self._account_id = account_id
        self._adapter = adapter
        self._transport = transport
        self._used = False

    @property
    def account_id(self):
        return self._account_id

    def build_payload(self, order, instrument, *, origin, create_date_time):
        return build_order_payload(order, instrument, origin=origin,
                                   create_date_time=create_date_time)

    def submit(self, payload):
        """Use only an explicitly injected transport; never retry a handoff."""
        if self._used:
            return SubmissionResult(SubmissionState.UNKNOWN,
                                    message="submission already attempted")
        self._used = True
        if self._transport is None or self._adapter is None:
            raise MofidSubmissionDisabledError(
                "Mofid order sending is disabled: verified production transport is not configured"
            )
        authenticated = self._adapter.get_authenticated_session()
        if authenticated is None or not self._adapter.is_authenticated():
            raise MofidSubmissionDisabledError("Mofid account is not authenticated")
        adapter_session = getattr(self._adapter, "http_session", None)
        authenticated_http_session = getattr(authenticated, "_http_session", None)
        if (adapter_session is None or authenticated_http_session is not adapter_session
                or getattr(self._transport, "session", None) is not adapter_session):
            raise MofidSubmissionDisabledError(
                "Mofid transport is not bound to the authenticated account session"
            )
        try:
            # A transport receives the exact authenticated-session object. It
            # cannot substitute an independently selected account/session.
            response = self._transport.send(authenticated, payload)
            return classify_order_response(
                http_status=response.status_code, body=response.json()
            )
        except Exception:
            # The request may have reached the server; retry is unsafe.
            return SubmissionResult(SubmissionState.UNKNOWN)

    def submit_order(self, order, instrument, *, origin="desktop", create_date_time):
        if type(getattr(order, "side", None)) is not int or order.side != BUY:
            raise ValueError("Mofid live submission supports BUY only")
        evidence = (
            getattr(order, "mofid_buy_calculator_account_id", None),
            getattr(order, "mofid_buy_calculator_broker_name", None),
            getattr(order, "mofid_buy_calculator_ins_code", None),
            getattr(order, "mofid_buy_calculator_side", None),
            getattr(order, "mofid_buy_calculator_price", None),
            getattr(order, "mofid_buy_calculator_quantity", None),
        )
        expected = (self._account_id, "مفید", getattr(order, "ins_code", None),
                    order.side, order.price, order.quantity)
        result = MOFID_CALCULATOR_RESULTS.matches(
            self._account_id, broker_name="مفید", ins_code=getattr(order, "ins_code", None),
            side=order.side, price=order.price, quantity=order.quantity,
        )
        total = getattr(order, "mofid_buy_calculator_total", None)
        if (result is None or result.result_id != getattr(order, "mofid_buy_calculator_result_id", None)
                or evidence != expected or result.total != total
                or type(total) is not int or total < 0):
            raise ValueError("Latest exact Mofid BUY calculator evidence is required")
        payload = build_order_payload(order, instrument, origin=origin,
                                      create_date_time=create_date_time)
        if payload["order"]["totalValue"] != total:
            raise ValueError("Mofid payload total does not match calculator total")
        return self.submit(payload)
