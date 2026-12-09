from dataclasses import asdict
from datetime import datetime, timezone
import json
from pathlib import Path

from pydantic import ValidationError

from app.chat_history import SlidingWindowHistory, TokenCounter
from app.chat_service import ChatService
from app.config import Settings
from app.conversation_summary_service import ConversationSummaryService
from app.llm.client import LLMClient
from app.prompts.support_chat import get_support_chat_prompt
from app.prompts.template import PromptTemplate
from evals.chat_checks import run_suite
from evals.chat_models import TurnEvalResult


PROMPT_VERSIONS = ("1.0.0", "1.1.0")
RESULTS_DIR = Path(__file__).resolve().parent / "results"


def build_chat_service(
    settings: Settings,
    llm_client: LLMClient,
    prompt: PromptTemplate,
) -> ChatService:
    token_counter = TokenCounter()
    history_policy = SlidingWindowHistory(
        token_counter=token_counter,
        input_token_budget=settings.chat_input_token_budget,
    )
    summary_service = ConversationSummaryService(llm_client)

    return ChatService(
        llm_client=llm_client,
        history_policy=history_policy,
        summary_service=summary_service,
        prompt=prompt,
    )