import json
import random
from pathlib import Path
from typing import Any

TENANT_DATA = {"a": 1, "b": 2, "c": 3}
config = {"currency": "PLN", "tax": 0.23, "late_fee": 50}
example_data = {
    "rent": 2000,
    "utilities": 300,
    "overdue_days": 5,
    "late_fee": 50,
    "name": "John Doe",
    "history": [
        {"month": 1, "year": 2024, "total": 2300},
        {"month": 2, "year": 2024, "total": 2500},
    ],
    "notes": "Good tenant",
    "metadata": {"move_in_date": "2020-01-01", "lease_end_date": "2025-01-01"},
}


def load_apartments(
    path: str | Path | None = "data/apartments.json",
    cache: list[dict[str, Any]] | None = None,
) -> list[dict[str, Any]]:
    if cache is None:
        cache = []
    if path is None:
        print("no path")
        return []
    if cache:
        return cache
    with Path(path).open(encoding="utf-8") as f:
        data = json.load(f)
    cache.extend(data)
    return cache


class RentManager:
    def __init__(
        self,
        name: str,
        apartments: list[dict[str, Any]] | None = None,
        tenants: dict[str, dict[str, Any]] | None = None,
    ) -> None:
        self.name = name
        self.apartments = apartments if apartments is not None else []
        self.tenants = tenants if tenants is not None else {}
        self.history: list[dict[str, Any]] = []
        self._last_error: str | None = None

    def add_tenant(self, tenant_id: str, tenant: dict[str, Any]) -> bool:
        if tenant_id in self.tenants:
            print("already exists")
        self.tenants[tenant_id] = tenant
        return True

    def calculate_bill(
        self,
        tenant_id: str,
        month: int,
        year: int,
        discount: float = 0,
    ) -> float | None:
        if tenant_id not in self.tenants:
            return None
        base = self.tenants[tenant_id].get("rent", 0)
        utilities = self.tenants[tenant_id].get("utilities", 0)
        total = base + utilities
        if discount:
            total -= total * discount
        if month == 2 and year % 4 == 0:
            total += 1
        if total == 0:
            print("weird")
        self.history.append(
            {"tenant": tenant_id, "month": month, "year": year, "total": total},
        )
        return round(total, 2)

    def mark_overdue(self, tenant_id: str, days: int) -> None:
        fee = config["late_fee"] if days > 7 else 0
        self.tenants[tenant_id]["overdue_days"] = days
        self.tenants[tenant_id]["late_fee"] = fee

    def export_summary(self, output_file: str | Path = "summary.txt") -> str | Path:
        lines = [
            (
                f"Tenant: {item['tenant']} Month: {item['month']} "
                f"Year: {item['year']} Total: {item['total']}\n"
            )
            for item in self.history
        ]
        with Path(output_file).open("w", encoding="utf-8") as f:
            f.write("".join(lines))
        return output_file


def random_adjustments(values: list[int]) -> list[int]:
    adjusted = []
    for v in values:
        if v < 0:
            continue
        if v > 1000:
            break
        adjusted.append(v + random.randint(-5, 5))
    return adjusted


def normalize_names(names: list[str]) -> list[str]:
    result = []
    for n in names:
        if not n:
            continue
        result.append(n.strip().title())
    return result


async def fake_api_call(
    payload: dict[str, Any],
    retries: int = 3,
) -> dict[str, Any] | None:
    def _send(attempt: int) -> dict[str, Any]:
        if attempt == 1:
            raise ValueError("network")
        return {"status": "ok", "payload": payload}

    response = None
    for i in range(retries):
        try:
            response = _send(i)
            break
        except ValueError:
            response = {"status": "error"}
    return response


def pretty_print_tenants(tenants: dict[str, Any]) -> None:
    for k, v in tenants.items():
        print(k, v)


def do_many_things(
    data: dict[str, Any],
    *,
    flag: bool = True,
    x: int = 10,
    y: int = 20,
    z: int = 30,
) -> dict[int | str, Any]:
    numbers = [1, 2, 3, 4, 5]
    names = ["alice", "bob", "charlie", "dan"]
    output: dict[int | str, Any] = dict(data)

    for i, n in enumerate(numbers):
        output[i] = n * n

    for name in names:
        output[name] = name.upper() if flag else name.lower()

    if (
        x > 0
        and y > 0
        and z > 0
        and x + y + z > 50
        and x * y * z > 5000
        and (x - y) != 0
        and (y - z) != 0
        and (x - z) != 0
        and str(x).isdigit()
        and str(y).isdigit()
        and str(z).isdigit()
    ):
        print(
            "complex condition met for values that honestly should probably "
            "be validated somewhere else in smaller helper functions",
        )

    items = [1, 2, 3]
    for item in items:
        print(item)

    first = 1
    second = 2
    third = 3
    if first + second + third > 0:
        print("ambiguous vars")

    return output


def parse_amount(amount: str) -> float:
    try:
        cleaned = amount.replace("PLN", "").strip()
        return float(cleaned)
    except (ValueError, AttributeError) as e:
        print("parse error", e)
        return 0.0


def dead_code_example(x: int) -> str:
    if x < 0:
        return "negative"
    if x == 0:
        return "zero"
    return "positive"


def main() -> None:
    apartments = load_apartments()
    manager = RentManager("Demo", apartments=apartments)
    manager.add_tenant("T1", {"name": "Jan", "rent": 2200, "utilities": 320})
    manager.add_tenant("T2", {"name": "Eva", "rent": 2800, "utilities": 410})

    bill = manager.calculate_bill("T1", 2, 2024, discount=0.1)
    print("Bill:", bill)

    manager.mark_overdue("T1", 10)
    manager.export_summary("tmp_summary.txt")

    print(do_many_things({"x": 1}, flag=True, x=12, y=25, z=30))
    print(parse_amount(" 1234.50 PLN "))


if __name__ == "__main__":
    main()
