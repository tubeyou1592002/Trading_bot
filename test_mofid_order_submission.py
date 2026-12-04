import pytest

from brokers.mofid.order_submission import (
    MofidOrderSubmission,
    MofidSubmissionDisabledError,
    SubmissionState,
    classify_order_response,
)
from brokers.mofid.broker import MofidBroker


def test_classifies_business_rejection_even_when_http_ok():
    result = classify_order_response(http_status=200, body={
        "isSuccessful": False, "id": "", "message": "rejected",
    })
    assert result.state is SubmissionState.REJECTED


def test_success_with_id_is_only_initial_acceptance():
    result = classify_order_response(http_status=200, body={
        "isSuccessful": True, "id": "order-1", "message": "",
    })
    assert result.state is SubmissionState.ACCEPTED
    assert result.order_id == "order-1"


@pytest.mark.parametrize("kwargs", [
    {"http_status": 500, "body": {"isSuccessful": True, "id": "x"}},
    {"http_status": 200, "body": {"isSuccessful": True, "id": ""}},
    {"http_status": 200, "body": None},
    {"http_status": 200, "body": {"isSuccessful": False}, "parse_error": True},
    {"http_status": None, "transport_error": True},
])
def test_ambiguous_result_is_unknown(kwargs):
    assert classify_order_response(**kwargs).state is SubmissionState.UNKNOWN


def test_sender_is_disabled_single_use_and_account_scoped_without_network():
    first = MofidOrderSubmission("account-a")
    second = MofidOrderSubmission("account-b")
    assert first.account_id != second.account_id
    with pytest.raises(MofidSubmissionDisabledError, match="disabled"):
        first.submit({"order": {}})
    assert first.submit({"order": {}}).state is SubmissionState.UNKNOWN
    # A separate account has an independent one-shot guard.
    with pytest.raises(MofidSubmissionDisabledError, match="disabled"):
        second.submit({"order": {}})


def test_fake_transport_receives_exact_authenticated_session_and_sends_once():
    session = object()

    class Authenticated:
        _http_session = session

    class Adapter:
        http_session = session

        def get_authenticated_session(self):
            return Authenticated()

        def is_authenticated(self):
            return True

    class Response:
        status_code = 200

        def json(self):
            return {"isSuccessful": True, "id": "order-1"}

    class Transport:
        def __init__(self):
            self.calls = []
            self.session = session

        def send(self, authenticated_session, payload):
            self.calls.append((authenticated_session, payload))
            return Response()

    transport = Transport()
    sender = MofidOrderSubmission("account-a", adapter=Adapter(), transport=transport)
    result = sender.submit({"order": {"quantity": 1}})
    assert len(transport.calls) == 1
    assert transport.calls[0][0]._http_session is session
    assert transport.calls[0][1] == {"order": {"quantity": 1}}
    assert result.state is SubmissionState.ACCEPTED
    assert sender.submit({}).state is SubmissionState.UNKNOWN
    assert len(transport.calls) == 1


@pytest.mark.parametrize("body, expected", [
    ({"isSuccessful": False, "message": "rejected"}, SubmissionState.REJECTED),
    ({"isSuccessful": True, "id": "id-1"}, SubmissionState.ACCEPTED),
    ({"isSuccessful": True, "id": ""}, SubmissionState.UNKNOWN),
])
def test_injected_transport_outcome_classification(body, expected):
    class Response:
        status_code = 200

        def json(self):
            return body

    class Adapter:
        http_session = object()

        def get_authenticated_session(self):
            return type("Authenticated", (), {"_http_session": self.http_session})()

        def is_authenticated(self):
            return True

    class Transport:
        session = Adapter.http_session

        def send(self, session, payload):
            return Response()

    sender = MofidOrderSubmission("account-a", adapter=Adapter(), transport=Transport())
    assert sender.submit({}).state is expected


def test_injected_transport_ambiguity_is_unknown_without_retry():
    class Adapter:
        http_session = object()

        def get_authenticated_session(self):
            return type("Authenticated", (), {"_http_session": self.http_session})()

        def is_authenticated(self):
            return True

    class Transport:
        session = Adapter.http_session

        calls = 0

        def send(self, session, payload):
            self.calls += 1
            raise TimeoutError()

    transport = Transport()
    sender = MofidOrderSubmission("account-a", adapter=Adapter(), transport=transport)
    assert sender.submit({}).state is SubmissionState.UNKNOWN
    assert transport.calls == 1


def test_mismatched_transport_session_fails_closed_before_send():
    class Adapter:
        http_session = object()

        def get_authenticated_session(self):
            return type("Authenticated", (), {"_http_session": self.http_session})()

        def is_authenticated(self):
            return True

    class Transport:
        session = object()
        calls = 0

        def send(self, session, payload):
            self.calls += 1
            raise AssertionError("must not send")

    transport = Transport()
    sender = MofidOrderSubmission("account-a", adapter=Adapter(), transport=transport)
    with pytest.raises(MofidSubmissionDisabledError, match="not bound"):
        sender.submit({})
    assert transport.calls == 0


def test_default_broker_transport_is_bound_to_adapter_http_session():
    from brokers.mofid.auth_adapter import MofidAuthenticationAdapter

    session = object()
    adapter = MofidAuthenticationAdapter(
        client_id="test", redirect_uri="https://example.test/callback", build_no="test",
        session=type("Session", (), {"headers": {}, "request": lambda *args, **kwargs: None})(),
        platform_info="test",
    )
    adapter._session = session
    broker = MofidBroker(lambda account_id: adapter)
    broker.bind_account_identity("account-a")
    assert broker._submission._transport.session is session
