from dataclasses import dataclass

from pydantic import ValidationError

from app.llm.client import (
    LLMClient,
    LLMResult,
    Message,
    ToolCall,
)
from app.llm.errors import LLMClientError
from app.prompts.order_status_assistant import (
    ORDER_STATUS_ASSISTANT_PROMPT,
)
from app.tools.order_status import (
    GET_ORDER_STATUS_TOOL_NAME,
    GetOrderStatusArguments,
    ORDER_STATUS_TOOL,
    get_order_status,
)

class OrderStatusAssistantError(RuntimeError):
    pass


class UnknownToolError(OrderStatusAssistantError):
    pass


class InvalidToolArgumentsError(OrderStatusAssistantError):
    pass


class UnexpectedToolFlowError(OrderStatusAssistantError):
    pass

@dataclass(frozen=True)
class OrderStatusAnswer:
    text: str
    tool_used: bool
    order_id: str | None
    model: str
    prompt_id: str
    prompt_version: str
    total_tokens: int | None
    response_ids: tuple[str, ...]

class OrderStatusAssistant:
    def __init__(self, llm_client: LLMClient) -> None:
        self._llm_client = llm_client
        self._instruction = (
            ORDER_STATUS_ASSISTANT_PROMPT.render()
        )

    def _build_messages(
        self,
        user_text: str,
    ) -> list[Message]:
        return [
            {
                "role": "developer",
                "content": self._instruction,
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

