from datetime import date
from decimal import Decimal
from typing import Self

from pydantic import (
    BaseModel,
    Field,
    ConfigDict,
    field_validator,
    model_validator,
)


class PolicyExtractionSchema(BaseModel):

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
    )

    policy_number: str | None = Field(
        default=None,
        description=(
            "Insurance policy number explicitly "
            "mentioned in the document."
        ),
    )

    policyholder_name: str | None = Field(
        default=None,
        description="Name of the insured policyholder.",
    )

    policy_type: str | None = Field(
        default=None,
        description="Type of insurance policy.",
    )

    coverage_amount: Decimal | None = Field(
        default=None,
        gt=0,
        description=(
            "Explicit overall coverage amount. "
            "Return null if missing or ambiguous."
        ),
    )

    currency: str | None = Field(
        default=None,
        min_length=3,
        max_length=3,
        pattern=r"^[A-Z]{3}$",
        description=(
            "Three-letter currency code, "
            "such as INR, USD or EUR."
        ),
    )

    effective_date: date | None = Field(
        default=None,
        description="Policy start date in YYYY-MM-DD format.",
    )

    expiry_date: date | None = Field(
        default=None,
        description="Policy expiry date in YYYY-MM-DD format.",
    )

    coverage_details: list[str] = Field(
        default_factory=list,
        description="Explicitly mentioned insurance coverage.",
    )

    exclusions: list[str] = Field(
        default_factory=list,
        description="Explicitly mentioned policy exclusions.",
    )

    @field_validator(
        "policy_number",
        "policyholder_name",
        "policy_type",
        mode="before",
    )
    @classmethod
    def normalize_empty_strings(cls, value):

        if isinstance(value, str):

            value = value.strip()

            if not value:
                return None

        return value

    @field_validator("currency", mode="before")
    @classmethod
    def normalize_currency(cls, value):

        if isinstance(value, str):
            return value.strip().upper()

        return value

    @model_validator(mode="after")
    def validate_policy_dates(self) -> Self:

        if self.effective_date and self.expiry_date:

            if self.expiry_date < self.effective_date:

                raise ValueError(
                    "Expiry date cannot be earlier "
                    "than the effective date."
                )

        return self