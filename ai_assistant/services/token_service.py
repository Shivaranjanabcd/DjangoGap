from functools import lru_cache

import tiktoken

from django.conf import settings

from ai_assistant.exceptions import (
    AIContextLimitError,
    AIConfigurationError,
)


@lru_cache(maxsize=1)
def get_tokenizer():

    return tiktoken.get_encoding("cl100k_base")


def count_tokens(text: str) -> int:

    tokenizer = get_tokenizer()

    return len(
        tokenizer.encode(
            text,
            disallowed_special=(),
        )
    )


def count_message_tokens(messages) -> int:

    total_tokens = 3

    for message in messages:

        total_tokens += count_tokens(
            str(message.content)
        )

        # Approximate message formatting overhead.
        total_tokens += 4

    return total_tokens


def validate_context_window(
    messages,
    *,
    max_output_tokens: int | None = None,
    extra_input_tokens: int = 0,
) -> int:

    config = settings.AI_CONFIG

    context_window = config["CONTEXT_WINDOW"]

    if max_output_tokens is None:

        max_output_tokens = config[
            "MAX_OUTPUT_TOKENS"
        ]

    safety_margin = config[
        "TOKEN_SAFETY_MARGIN"
    ]

    if max_output_tokens <= 0 or extra_input_tokens < 0:

        raise AIConfigurationError(
            "Invalid AI token budget configuration."
        )

    available_input_tokens = (
        context_window
        - max_output_tokens
        - safety_margin
    )

    if available_input_tokens <= 0:

        raise AIConfigurationError(
            "Invalid AI token budget configuration."
        )

    input_tokens = (
        count_message_tokens(messages)
        + extra_input_tokens
    )

    if input_tokens > available_input_tokens:

        raise AIContextLimitError(
            f"Input exceeds the configured token budget. "
            f"Estimated input: {input_tokens}. "
            f"Allowed input: {available_input_tokens}."
        )

    return input_tokens