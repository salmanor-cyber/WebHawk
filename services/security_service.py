from repositories.security_log_repository import create_security_log
from repositories.rate_limit_repository import (
    get_rate_limit_record,
    create_rate_limit_record,
    update_rate_limit_record
)


def detect_sql_injection(value):
    if value is None:
        return False

    value = str(value).lower()

    sql_patterns = [
        "' or",
        "\" or",
        "1=1",
        "--",
        ";",
        "drop table",
        "union select",
        "insert into",
        "delete from",
        "update "
    ]

    for pattern in sql_patterns:
        if pattern in value:
            return True

    return False


def detect_xss(value):
    if value is None:
        return False

    value = str(value).lower()

    xss_patterns = [
        "<script",
        "</script>",
        "javascript:",
        "onerror=",
        "onload=",
        "alert("
    ]

    for pattern in xss_patterns:
        if pattern in value:
            return True

    return False


def scan_request_data(data, backend_id, method, endpoint, ip_address):
    if data is None:
        return {
            "is_safe": True,
            "attack_type": None
        }

    for key, value in data.items():
        if detect_sql_injection(value):
            security_log = create_security_log(
                backend_id,
                method,
                endpoint,
                "SQL Injection",
                True,
                ip_address
            )

            return {
                "is_safe": False,
                "attack_type": "SQL Injection",
                "security_log": security_log
            }

        if detect_xss(value):
            security_log = create_security_log(
                backend_id,
                method,
                endpoint,
                "XSS",
                True,
                ip_address
            )

            return {
                "is_safe": False,
                "attack_type": "XSS",
                "security_log": security_log
            }

    return {
        "is_safe": True,
        "attack_type": None
    }

def check_rate_limit(backend_id, endpoint, ip_address):
    max_requests = 5

    record = get_rate_limit_record(backend_id, endpoint, ip_address)

    if record is None:
        new_record = create_rate_limit_record(backend_id, endpoint, ip_address)

        return {
            "is_allowed": True,
            "rate_limit": new_record
        }

    new_request_count = record["request_count"] + 1
    is_blocked = new_request_count > max_requests

    updated_record = update_rate_limit_record(
        record["id"],
        new_request_count,
        is_blocked
    )

    if is_blocked:
        create_security_log(
            backend_id,
            "POST",
            endpoint,
            "Rate Limiting",
            True,
            ip_address
        )

    return {
        "is_allowed": not is_blocked,
        "rate_limit": updated_record
    }