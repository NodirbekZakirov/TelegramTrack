from abc import ABC, abstractmethod
from typing import Optional
from datetime import date
from app.schemas import ExpenseIn, ExpenseOut

class ExpenseStore(ABC):
    @abstractmethod
    async def save(self, e: ExpenseIn) -> ExpenseOut:
        pass

    @abstractmethod
    async def last_by_user(self, user_id: int) -> Optional[ExpenseOut]:
        pass

    @abstractmethod
    async def delete(self, id: str) -> None:
        pass

    @abstractmethod
    async def sum_today(self, user_id: int, today: date) -> float:
        pass

    @abstractmethod
    async def sum_month(self, user_id: int, year: int, month: int) -> float:
        pass

    @abstractmethod
    async def top_categories_month(self, user_id: int, year: int, month: int, limit: int = 3) -> list[tuple[str, float]]:
        pass

    @abstractmethod
    async def export_month_csv(self, user_id: int, year: int, month: int) -> bytes:
        pass

    @abstractmethod
    async def sum_last_n_days(self, user_id: int, days: int) -> float:
        pass

    @abstractmethod
    async def top_categories_last_n_days(self, user_id: int, days: int, limit: int = 3) -> list[tuple[str, float]]:
        pass
