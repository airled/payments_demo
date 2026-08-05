import uuid

from pydantic import BaseModel, ConfigDict


class PaymentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    amount: int

class PaymentCreateParams(BaseModel):
    transaction_id: uuid.UUID
    user_id: int
    account_id: int
    amount: int
    signature: str
