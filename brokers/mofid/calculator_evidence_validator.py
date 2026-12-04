"""Offline validation of prepared-order Mofid calculator evidence."""


def validate_prepared_order_calculator_evidence(entry, latest_result):
    """Return ``(allowed, reason)`` for exact latest calculator evidence.

    This helper is diagnostic only and is deliberately not connected to order
    submission or any live dispatch path.
    """
    try:
        order = entry.order
        account_id = entry.account_id
        broker_name = entry.broker_name
        fields = (
            account_id,
            broker_name,
            order.ins_code,
            order.side,
            order.price,
            order.quantity,
            order.mofid_buy_calculator_total,
            order.mofid_buy_calculator_result_id,
        )
        evidence = (
            order.mofid_buy_calculator_account_id,
            order.mofid_buy_calculator_broker_name,
            order.mofid_buy_calculator_ins_code,
            order.mofid_buy_calculator_side,
            order.mofid_buy_calculator_price,
            order.mofid_buy_calculator_quantity,
        )
        expected = fields[:6]
        if broker_name != "مفید":
            return False, "broker is not Mofid"
        if (not isinstance(account_id, str) or not account_id
                or not isinstance(broker_name, str) or not broker_name
                or not isinstance(order.ins_code, str) or not order.ins_code
                or not isinstance(order.mofid_buy_calculator_result_id, str)
                or not order.mofid_buy_calculator_result_id
                or not isinstance(order.mofid_buy_calculator_account_id, str)
                or not order.mofid_buy_calculator_account_id
                or not isinstance(order.mofid_buy_calculator_broker_name, str)
                or not order.mofid_buy_calculator_broker_name
                or not isinstance(order.mofid_buy_calculator_ins_code, str)
                or not order.mofid_buy_calculator_ins_code):
            return False, "calculator identity fields are invalid"
        if (type(order.side) is not int or order.side != 1
                or type(order.price) is not int or order.price <= 0
                or type(order.quantity) is not int or order.quantity <= 0
                or type(order.mofid_buy_calculator_total) is not int
                or order.mofid_buy_calculator_total < 0
                or type(order.mofid_buy_calculator_side) is not int
                or order.mofid_buy_calculator_side != 1
                or type(order.mofid_buy_calculator_price) is not int
                or order.mofid_buy_calculator_price <= 0
                or type(order.mofid_buy_calculator_quantity) is not int
                or order.mofid_buy_calculator_quantity <= 0):
            return False, "calculator values are invalid"
        if evidence != expected:
            return False, "prepared order calculator snapshot mismatch"
        if latest_result is None:
            return False, "latest calculator result is missing"
        result_fields = (
            latest_result.account_id, latest_result.broker_name,
            latest_result.ins_code, latest_result.side, latest_result.price,
            latest_result.quantity, latest_result.total, latest_result.result_id,
        )
        if (not isinstance(latest_result.account_id, str) or not latest_result.account_id
                or not isinstance(latest_result.broker_name, str) or not latest_result.broker_name
                or not isinstance(latest_result.ins_code, str) or not latest_result.ins_code
                or not isinstance(latest_result.result_id, str) or not latest_result.result_id
                or type(latest_result.side) is not int or latest_result.side != 1
                or type(latest_result.price) is not int or latest_result.price <= 0
                or type(latest_result.quantity) is not int or latest_result.quantity <= 0
                or type(latest_result.total) is not int or latest_result.total < 0):
            return False, "latest calculator result fields are invalid"
        if result_fields != fields:
            return False, "latest calculator result mismatch"
        return True, "latest calculator evidence matches"
    except (AttributeError, TypeError):
        return False, "prepared order or calculator result is invalid"
