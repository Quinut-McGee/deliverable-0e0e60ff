from datetime import datetime
from typing import Optional
from pydantic import BaseModel, field_validator, model_validator
from typing import List

class Receipt(BaseModel):
    """Model representing a NEAR receipt with type safety and timestamp parsing."""
    receipt_id: str
    signer_id: str
    receiver_id: str
    block_height: int
    block_timestamp: int
    status: str
    actions: List[dict]
    outcome: dict
    parent_receipt_id: str
    created_at: datetime

    @field_validator("created_at", mode="before")
    @classmethod
    def parse_timestamp(cls, v: int) -> datetime:
        """Parse timestamp from nanoseconds to datetime."""
        if isinstance(v, int):
            return datetime.fromtimestamp(v / 1_000_000_000)
        return v

    @model_validator(mode="after")
    def validate_receipt_status(self) -> "Receipt":
        """Ensure status is valid."""
        valid_statuses = {"success", "failure", "incomplete"}
        if self.status not in valid_statuses:
            raise ValueError(f"Status must be one of {valid_statuses}")
        return self

    @model_validator(mode="after")
    def validate_block_height(self) -> "Receipt":
        """Ensure block height is non-negative."""
        if self.block_height < 0:
            raise ValueError("Block height must be non-negative")
        return self


class Transaction(BaseModel):
    """Model representing a NEAR transaction with type safety and timestamp parsing."""
    transaction_hash: str
    signer_id: str
    receiver_id: str
    block_height: int
    block_timestamp: int
    status: str
    actions: List[dict]
    outcome: dict
    created_at: datetime
    receipt_ids: List[str]

    @field_validator("created_at", mode="before")
    @classmethod
    def parse_timestamp(cls, v: int) -> datetime:
        """Parse timestamp from nanoseconds to datetime."""
        if isinstance(v, int):
            return datetime.fromtimestamp(v / 1_000_000_000)
        return v

    @model_validator(mode="after")
    def validate_transaction_status(self) -> "Transaction":
        """Ensure status is valid."""
        valid_statuses = {"success", "failure", "incomplete"}
        if self.status not in valid_statuses:
            raise ValueError(f"Status must be one of {valid_statuses}")
        return self

    @model_validator(mode="after")
    def validate_block_height(self) -> "Transaction":
        """Ensure block height is non-negative."""
        if self.block_height < 0:
            raise ValueError("Block height must be non-negative")
        return self

    @model_validator(mode="after")
    def validate_receipt_ids(self) -> "Transaction":
        """Ensure receipt_ids is not empty."""
        if not self.receipt_ids:
            raise ValueError("Receipt IDs list cannot be empty")
        return self
