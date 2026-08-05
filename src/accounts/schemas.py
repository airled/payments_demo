from pydantic import BaseModel, ConfigDict

class AccountResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    user_account_id: int
    balance: int
