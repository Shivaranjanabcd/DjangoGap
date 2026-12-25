import json
import logging
import time

from django.conf import settings

from ai_assistant.services.llm_factory import get_llm

from ai_assistant.services.token_service import (
    count_tokens,
    validate_context_window,
)

from ai_assistant.schemas.policy_schema import (
    PolicyExtractionSchema,
)

from ai_assistant.prompts.extraction_prompts import (
    policy_extraction_prompt,
)

from ai_assistant.exceptions import (
    AIServiceError,
    AIProviderError,
    AIConfigurationError,
    AIStructuredOutputError,
)


logger = logging.getLogger(__name__)


REVIEW_REQUIRED_FIELDS = (
    "policy_number",
    "policyholder_name",
    "policy_type",
    "coverage_amount",
    "currency",
    "effective_date",
    "expiry_date",
)


def extract_policy_information(
    *,
    document_text: str,
    user_id=None,
    organization_id=None,
) -> dict:

    start_time = time.perf_counter()

    config = settings.AI_CONFIG

    provider = config["PROVIDER"]

    try:

        # 1. Format extraction prompt.

        prompt = policy_extraction_prompt.invoke({
            "document_text": document_text,
        })

        # 2. Estimate schema token consumption.

        schema_json = json.dumps(
            PolicyExtractionSchema.model_json_schema()
        )

        schema_tokens = count_tokens(schema_json)

        # 3. Validate the context budget.

        estimated_input_tokens = validate_context_window(
            prompt.to_messages(),
            max_output_tokens=config[
                "EXTRACTION_MAX_OUTPUT_TOKENS"
            ],
            extra_input_tokens=schema_tokens,
        )

        # 4. Get extraction-specific LLM.

        llm = get_llm(task="extraction")

        # 5. Configure structured output.

        try:

            structured_llm = llm.with_structured_output(
                PolicyExtractionSchema,
                include_raw=True,
            )

        except (NotImplementedError, ValueError) as exc:

            raise AIConfigurationError(
                "Configured model does not support "
                "the required structured output."
            ) from exc

        # 6. Invoke the LLM.

        result = structured_llm.invoke(prompt)

        # 7. Check parsing and validation errors.

        if result["parsing_error"] is not None:

            raise AIStructuredOutputError(
                "AI output failed schema validation."
            )

        parsed = result["parsed"]

        if not isinstance(
            parsed,
            PolicyExtractionSchema,
        ):

            raise AIStructuredOutputError(
                "AI returned an invalid extraction."
            )

        # 8. Convert Pydantic object to JSON-safe data.

        policy_data = parsed.model_dump(
            mode="json"
        )

        # 9. Identify missing business information.

        missing_fields = [

            field

            for field in REVIEW_REQUIRED_FIELDS

            if policy_data.get(field) is None

        ]

        warnings = []

        if missing_fields:

            warnings.append(
                "Required policy information is missing."
            )

        if not policy_data["coverage_details"]:

            warnings.append(
                "No coverage details were extracted."
            )

        if not policy_data["exclusions"]:

            warnings.append(
                "No exclusions were extracted. "
                "Verify the original document."
            )

        # 10. Extract provider metadata.

        raw_response = result["raw"]

        usage = raw_response.usage_metadata or {}

        model = (
            getattr(llm, "model_name", None)
            or getattr(llm, "model", None)
        )

        elapsed_ms = round(
            (time.perf_counter() - start_time) * 1000,
            2,
        )

        # 11. Log execution metadata.

        logger.info(
            "AI_POLICY_EXTRACTION_SUCCESS "
            "provider=%s model=%s user_id=%s "
            "organization_id=%s missing_fields=%s "
            "input_tokens=%s output_tokens=%s "
            "latency_ms=%s",
            provider,
            model,
            user_id,
            organization_id,
            len(missing_fields),
            usage.get("input_tokens"),
            usage.get("output_tokens"),
            elapsed_ms,
        )

        # 12. Return standardized response.

        return {
            "extracted_data": policy_data,

            "extraction_status": (
                "INCOMPLETE"
                if missing_fields
                else "COMPLETE"
            ),

            "requires_review": True,

            "missing_fields": missing_fields,

            "warnings": warnings,

            "provider": provider,

            "model": model,

            "usage": {
                "estimated_input_tokens": (
                    estimated_input_tokens
                ),
                "input_tokens": usage.get(
                    "input_tokens"
                ),
                "output_tokens": usage.get(
                    "output_tokens"
                ),
                "total_tokens": usage.get(
                    "total_tokens"
                ),
            },

            "response_time_ms": elapsed_ms,
        }

    except AIServiceError as exc:

        logger.warning(
            "AI_POLICY_EXTRACTION_ERROR "
            "user_id=%s organization_id=%s "
            "error_type=%s",
            user_id,
            organization_id,
            type(exc).__name__,
        )

        raise

    except Exception as exc:

        logger.error(
            "AI_POLICY_PROVIDER_ERROR "
            "user_id=%s organization_id=%s "
            "error_type=%s",
            user_id,
            organization_id,
            type(exc).__name__,
        )

        raise AIProviderError(
            "Unable to extract policy information."
        ) from exc