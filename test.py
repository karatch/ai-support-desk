import json

MAX_ATTEMPTS = 1


def request_valid_analysis(client, messages, schema_name, schema, validator):
    request_messages = messages
    for attempt in range(MAX_ATTEMPTS + 1):
        result = client.generate_structured(
            messages=request_messages,
            schema_name=schema_name,
            schema=schema
        )
        if not result.refusal is None:
            raise ValueError
        if result.finish_reason != "stop":
            raise ValueError
        if not isinstance(result.text, str) or not result.text.strip():
            raise ValueError

        try:
            payload = json.loads(result.text)
        except:
            raise ValueError
        if not isinstance(payload, dict):
            raise ValueError

        issues = validator(payload)
        if not issues:
            return payload, attempt

        if attempt == 1:
            raise ValueError
        message = {
            "role": "developer",
            "content": (
                "Исправь ошибки:\n- "
                f"{'\n- '.join(issues)}"
            ),
        }
        request_messages = [message, ]
