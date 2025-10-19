import os
import io
import csv
from typing import Optional
from datetime import date, timedelta
from app.utils import get_today
from supabase import create_client, Client
from app.schemas import ExpenseIn, ExpenseOut
from app.storage.base import ExpenseStore

class SupabaseStore(ExpenseStore):
    def __init__(self):
        url = os.environ.get("SUPABASE_URL")
        key = os.environ.get("SUPABASE_ANON_KEY")
        if not url or not key:
            raise ValueError("SUPABASE_URL and SUPABASE_ANON_KEY must be set")
        self.client: Client = create_client(url, key)

    async def save(self, e: ExpenseIn) -> ExpenseOut:
        data = {
            "user_id": e.user_id,
            "amount": e.amount,
            "currency": e.currency,
            "category": e.category,
            "note": e.note,
            "tx_date": e.tx_date.isoformat()
        }
        
        result = self.client.table("expenses").insert(data).execute()
        
        if not result.data or len(result.data) == 0:
            raise Exception("Failed to save expense")
        
        row = result.data[0]
        return ExpenseOut(
            id=row["id"],
            user_id=row["user_id"],
            amount=row["amount"],
            currency=row["currency"],
            category=row["category"],
            note=row["note"],
            tx_date=date.fromisoformat(row["tx_date"]),
            created_at=row["created_at"]
        )

    async def last_by_user(self, user_id: int) -> Optional[ExpenseOut]:
        result = self.client.table("expenses")\
            .select("*")\
            .eq("user_id", user_id)\
            .order("created_at", desc=True)\
            .limit(1)\
            .execute()
        
        if not result.data or len(result.data) == 0:
            return None
        
        row = result.data[0]
        return ExpenseOut(
            id=row["id"],
            user_id=row["user_id"],
            amount=row["amount"],
            currency=row["currency"],
            category=row["category"],
            note=row["note"],
            tx_date=date.fromisoformat(row["tx_date"]),
            created_at=row["created_at"]
        )

    async def delete(self, id: str) -> None:
        self.client.table("expenses").delete().eq("id", id).execute()

    async def sum_today(self, user_id: int, today: date) -> float:
        result = self.client.table("expenses")\
            .select("amount")\
            .eq("user_id", user_id)\
            .eq("tx_date", today.isoformat())\
            .eq("currency", "UZS")\
            .execute()
        
        if not result.data:
            return 0.0
        
        return sum(row["amount"] for row in result.data)

    async def sum_month(self, user_id: int, year: int, month: int) -> float:
        start_date = date(year, month, 1)
        if month == 12:
            end_date = date(year + 1, 1, 1)
        else:
            end_date = date(year, month + 1, 1)
        
        result = self.client.table("expenses")\
            .select("amount")\
            .eq("user_id", user_id)\
            .gte("tx_date", start_date.isoformat())\
            .lt("tx_date", end_date.isoformat())\
            .eq("currency", "UZS")\
            .execute()
        
        if not result.data:
            return 0.0
        
        return sum(row["amount"] for row in result.data)

    async def top_categories_month(self, user_id: int, year: int, month: int, limit: int = 3) -> list[tuple[str, float]]:
        start_date = date(year, month, 1)
        if month == 12:
            end_date = date(year + 1, 1, 1)
        else:
            end_date = date(year, month + 1, 1)
        
        result = self.client.table("expenses")\
            .select("category, amount")\
            .eq("user_id", user_id)\
            .gte("tx_date", start_date.isoformat())\
            .lt("tx_date", end_date.isoformat())\
            .eq("currency", "UZS")\
            .execute()
        
        if not result.data:
            return []
        
        categories = {}
        for row in result.data:
            cat = row["category"]
            amt = row["amount"]
            categories[cat] = categories.get(cat, 0.0) + amt
        
        sorted_cats = sorted(categories.items(), key=lambda x: x[1], reverse=True)
        return sorted_cats[:limit]

    async def export_month_csv(self, user_id: int, year: int, month: int) -> bytes:
        start_date = date(year, month, 1)
        if month == 12:
            end_date = date(year + 1, 1, 1)
        else:
            end_date = date(year, month + 1, 1)
        
        result = self.client.table("expenses")\
            .select("tx_date, amount, currency, category, note")\
            .eq("user_id", user_id)\
            .gte("tx_date", start_date.isoformat())\
            .lt("tx_date", end_date.isoformat())\
            .order("tx_date", desc=True)\
            .execute()
        
        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow(["date", "amount", "currency", "category", "note"])
        
        if result.data:
            for row in result.data:
                writer.writerow([
                    row["tx_date"],
                    row["amount"],
                    row["currency"],
                    row["category"],
                    row["note"]
                ])
        
        return output.getvalue().encode("utf-8")

    async def sum_last_n_days(self, user_id: int, days: int) -> float:
        end_date = get_today()
        start_date = end_date - timedelta(days=days - 1)
        
        result = self.client.table("expenses")\
            .select("amount")\
            .eq("user_id", user_id)\
            .gte("tx_date", start_date.isoformat())\
            .lte("tx_date", end_date.isoformat())\
            .eq("currency", "UZS")\
            .execute()
        
        if not result.data:
            return 0.0
        
        return sum(row["amount"] for row in result.data)

    async def top_categories_last_n_days(self, user_id: int, days: int, limit: int = 3) -> list[tuple[str, float]]:
        end_date = get_today()
        start_date = end_date - timedelta(days=days - 1)

        
        result = self.client.table("expenses")\
            .select("category, amount")\
            .eq("user_id", user_id)\
            .gte("tx_date", start_date.isoformat())\
            .lte("tx_date", end_date.isoformat())\
            .eq("currency", "UZS")\
            .execute()
        
        if not result.data:
            return []
        
        categories = {}
        for row in result.data:
            cat = row["category"]
            amt = row["amount"]
            categories[cat] = categories.get(cat, 0.0) + amt
        
        sorted_cats = sorted(categories.items(), key=lambda x: x[1], reverse=True)
        return sorted_cats[:limit]
