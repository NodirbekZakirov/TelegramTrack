from pydantic import BaseModel, Field
from datetime import datetime, date

class ExpenseIn(BaseModel):
    user_id: int
    amount: float = Field(gt=0, lt=1e9)
    currency: str = "UZS"
    category: str
    note: str = ""
    tx_date: date

class ExpenseOut(ExpenseIn):
    id: str
    created_at: datetime
