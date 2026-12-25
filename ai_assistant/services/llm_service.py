import logging
import time

from django.conf import settings
from langchain_core.output_parsers import StrOutputParser

from ai_assistant.services.llm_factory import get_llm

from ai_assistant.services.token_service import (
    validate_context_window,
)

from ai_assistant.prompts.chat_prompts import (
    insurance_chat_prompt,
)

from ai_assistant.exceptions import (
    AIServiceError,
    AIProviderError,
    AIInvalidResponseError,
)

logger = logging.getLogger(__name__)


def generate_response(
    *,
    message: str,
    user_id=None,
    organization_id=None,
) -> dict:

    start_time = time.perf_counter()

    provider = settings.AI_CONFIG["PROVIDER"]

    try:

        # 1. Format the prompt.

        prompt = insurance_chat_prompt.invoke(
            {
                "message": message,
            }
        )

        # 2. Validate the token budget.

        estimated_input_tokens = validate_context_window(prompt.to_messages())

        # 3. Get the configured LLM.

        llm = get_llm()

        # 4. Invoke the LLM.

        response = llm.invoke(prompt)

        # 5. Extract and validate the response.

        answer = StrOutputParser().invoke(response)

        if not answer.strip():

            raise AIInvalidResponseError("AI returned an empty response.")

        # 6. Extract provider token usage.

        usage = response.usage_metadata or {}

        # 7. Calculate response latency.

        elapsed_ms = round(
            (time.perf_counter() - start_time) * 1000,
            2,
        )

        model = getattr(llm, "model_name", None) or getattr(llm, "model", None)

        # 8. Log successful execution.

        logger.info(
            "AI_GENERATION_SUCCESS "
            "provider=%s model=%s user_id=%s "
            "organization_id=%s input_tokens=%s "
            "output_tokens=%s latency_ms=%s",
            provider,
            model,
            user_id,
            organization_id,
            usage.get("input_tokens"),
            usage.get("output_tokens"),
            elapsed_ms,
        )

        # 9. Return a standardized response.

        return {
            "message": answer,
            "provider": provider,
            "model": model,
            "usage": {
                "estimated_input_tokens": (estimated_input_tokens),
                "input_tokens": usage.get("input_tokens"),
                "output_tokens": usage.get("output_tokens"),
                "total_tokens": usage.get("total_tokens"),
            },
            "response_time_ms": elapsed_ms,
        }

    except AIServiceError as exc:

        logger.warning(
            "AI_SERVICE_ERROR "
            "provider=%s user_id=%s "
            "organization_id=%s error_type=%s",
            provider,
            user_id,
            organization_id,
            type(exc).__name__,
        )

        raise

    except Exception as exc:

        logger.error(
            "AI_PROVIDER_ERROR "
            "provider=%s user_id=%s "
            "organization_id=%s error_type=%s",
            provider,
            user_id,
            organization_id,
            type(exc).__name__,
        )

        raise AIProviderError("Unable to generate an AI response.") from exc
