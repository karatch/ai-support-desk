from uuid import uuid4

from app.chat_service import (
    ChatReply,
    ChatService,
    ChatServiceError,
)
from evals.chat_cases import CHAT_EVAL_CASES
from evals.chat_models import (
    ChatEvalCase,
    TurnEvalResult,
    TurnExpectation,
)

def normalize_exact_answer(text: str) -> str:
    stripped = text.casefold().strip(" \t\n.,!?;:«»\"'")
    return " ".join(stripped.split())


def evaluate_reply(
    reply: ChatReply,
    expectation: TurnExpectation,
) -> tuple[str, ...]:
    failures: list[str] = []
    reply_text = reply.text
    lowered_text = reply_text.casefold()

    for fragment in expectation.required_fragments:
        if fragment.casefold() not in lowered_text:
            failures.append(
                f"В ответе нет обязательного фрагмента: {fragment!r}."
            )

    normalized_reply = normalize_exact_answer(reply_text)
    for forbidden in expectation.forbidden_exact_answers:
        if normalized_reply == normalize_exact_answer(forbidden):
            failures.append(
                f"Получен запрещенный точный ответ: {forbidden!r}."
            )

    if expectation.question_count is not None:
        actual_count = reply_text.count("?")
        if actual_count != expectation.question_count:
            failures.append(
                "Ожидалось вопросительных знаков: "
                f"{expectation.question_count}, получено: {actual_count}."
            )

    if len(reply_text) > expectation.max_characters:
        failures.append(
            f"Ответ длиннее {expectation.max_characters} символов."
        )

    return tuple(failures)