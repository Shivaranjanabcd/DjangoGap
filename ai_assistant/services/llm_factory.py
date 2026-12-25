from functools import lru_cache

from django.conf import settings

from langchain_groq import ChatGroq
from langchain_openai import ChatOpenAI
from langchain_ollama import ChatOllama

from ai_assistant.exceptions import AIConfigurationError


@lru_cache(maxsize=8)
def get_llm(*, task: str = "chat"):

    config = settings.AI_CONFIG
    
    if task == "chat":

        max_output_tokens = config["MAX_OUTPUT_TOKENS"]

    elif task == "extraction":

        max_output_tokens = config[
            "EXTRACTION_MAX_OUTPUT_TOKENS"
        ]

    else:

        raise AIConfigurationError(
            "Unsupported AI task."
        )

    provider = config["PROVIDER"].strip().lower()

    common_config = {
        "temperature": config["TEMPERATURE"],
        "top_p": config["TOP_P"],
    }

    if provider == "groq":

        if not config["GROQ_API_KEY"]:
            raise AIConfigurationError(
                "Groq API key is not configured."
            )

        return ChatGroq(
            model=config["GROQ_MODEL"],
            api_key=config["GROQ_API_KEY"],
            max_tokens=config["MAX_OUTPUT_TOKENS"],
            timeout=config["TIMEOUT"],
            max_retries=config["MAX_RETRIES"],
            **common_config,
        )

    elif provider == "openai":

        if not config["OPENAI_API_KEY"]:
            raise AIConfigurationError(
                "OpenAI API key is not configured."
            )

        return ChatOpenAI(
            model=config["OPENAI_MODEL"],
            api_key=config["OPENAI_API_KEY"],
            max_tokens=config["MAX_OUTPUT_TOKENS"],
            timeout=config["TIMEOUT"],
            max_retries=config["MAX_RETRIES"],
            **common_config,
        )

    elif provider == "ollama":

        return ChatOllama(
            model=config["OLLAMA_MODEL"],
            base_url=config["OLLAMA_BASE_URL"],
            top_k=config["TOP_K"],
            num_predict=config["MAX_OUTPUT_TOKENS"],
            num_ctx=config["CONTEXT_WINDOW"],
            client_kwargs={
                "timeout": config["TIMEOUT"]
            },
            **common_config,
        )

    raise AIConfigurationError(
        "Unsupported AI provider."
    )