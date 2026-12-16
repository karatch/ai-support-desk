import json

from pydantic import ValidationError

from app.config import Settings
from app.llm.client import LLMClient, LLMResult, Message
from app.llm.errors import LLMClientError
from app.schemas.support_request import (
    SUPPORT_REQUEST_SCHEMA,
    SUPPORT_REQUEST_SCHEMA_NAME,
)

from app.models.support_request import SupportRequestAnalysis


DEVELOPER_INSTRUCTION = """
Проанализируй обращение клиента службы поддержки.
Используй только сведения из обращения.
Не придумывай номер заказа, товар и другие отсутствующие факты.
Определи категорию, срочность и недостающие сведения.
""".strip()

class StructuredResultError(RuntimeError):
    pass


class ModelRefusalError(StructuredResultError):
    pass


class IncompleteStructuredResultError(StructuredResultError):
    pass


class StructuredResultValidationError(StructuredResultError):
    pass


def build_messages(user_text: str) -> list[Message]:
    return [
        {
            "role": "developer",
            "content": DEVELOPER_INSTRUCTION,
        },
        {
            "role": "user",
            "content": (
                "<customer_request>\n"
                f"{user_text}\n"
                "</customer_request>"
            ),
        },
    ]

def parse_result(
    result: LLMResult,
) -> SupportRequestAnalysis:
    if result.refusal is not None:
        raise ModelRefusalError(result.refusal)

    if result.finish_reason == "length":
        raise IncompleteStructuredResultError(
            "Модели не хватило разрешенного количества токенов."
        )

    if result.finish_reason != "stop":
        raise StructuredResultError(
            "Неожиданная причина завершения генерации: "
            f"{result.finish_reason}."
        )

    if result.text is None:
        raise StructuredResultValidationError(
            "Модель не вернула структурированный результат."
        )

    try:
        return SupportRequestAnalysis.model_validate_json(result.text)
    except ValidationError as error:
        raise StructuredResultValidationError(
            "Ответ модели не соответствует контракту."
        ) from error


def print_result(
    analysis: SupportRequestAnalysis,
    result: LLMResult,
) -> None:
    print("\nПроверенный результат:")
    print(
        json.dumps(
            analysis.model_dump(mode="json"),
            ensure_ascii=False,
            indent=2,
        )
    )
    print(f"\nМодель: {result.model}")
    print(f"Причина завершения: {result.finish_reason}")
    print(f"Всего токенов: {result.total_tokens}")
    print(f"ID ответа: {result.response_id}")


def main() -> None:
    try:
        settings = Settings()
    except ValidationError as error:
        print("Ошибка конфигурации:")
        for issue in error.errors():
            field = ".".join(str(part) for part in issue["loc"])
            print(f"- {field}: {issue['msg']}")
        return

    user_text = input("Введите обращение клиента: ").strip()
    if not user_text:
        print("Обращение не должно быть пустым.")
        return

    llm_client = LLMClient(settings)
    # try:
    #     result = llm_client.generate_structured(
    #         messages=build_messages(user_text),
    #         schema_name=SUPPORT_REQUEST_SCHEMA_NAME,
    #         schema=SUPPORT_REQUEST_SCHEMA,
    #     )
    # except LLMClientError as error:
    #     print(f"Не удалось проанализировать обращение: {error}")
    #     return
    # finally:
    #     llm_client.close()
    #
    # print_result(result)

    try:
        result = llm_client.generate_structured(
            messages=build_messages(user_text),
            schema_name=SUPPORT_REQUEST_SCHEMA_NAME,
            schema=SUPPORT_REQUEST_SCHEMA,
        )
        analysis = parse_result(result)
    except LLMClientError as error:
        print(f"Не удалось обратиться к модели: {error}")
        return
    except ModelRefusalError as error:
        print(f"Модель отказалась анализировать обращение: {error}")
        return
    except IncompleteStructuredResultError as error:
        print(f"Получен незавершенный ответ: {error}")
        return
    except StructuredResultValidationError as error:
        print(f"Ответ не прошел проверку: {error}")
        return
    except StructuredResultError as error:
        print(f"Не удалось обработать результат: {error}")
        return
    finally:
        llm_client.close()

    print_result(analysis, result)


if __name__ == "__main__":
    main()