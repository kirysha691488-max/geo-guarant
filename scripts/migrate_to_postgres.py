"""Перенос базы бота из SQLite в Postgres (Neon/Supabase).

Пример:
    .venv\\Scripts\\python.exe scripts\\migrate_to_postgres.py ^
        --source sqlite+aiosqlite:///data/otc.db ^
        --target "postgresql+asyncpg://user:pass@host/db?ssl=require"

Скрипт создаёт таблицы в целевой базе и копирует все строки.
Флаг --no-clean оставляет существующие данные (по умолчанию база очищается).
"""

from __future__ import annotations

import argparse
import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from sqlalchemy import insert, select, text  # noqa: E402
from sqlalchemy.ext.asyncio import create_async_engine  # noqa: E402

from app.db import models  # noqa: E402,F401
from app.db.base import Base  # noqa: E402


async def migrate(source_url: str, target_url: str, clean: bool) -> None:
    source = create_async_engine(source_url)
    target = create_async_engine(target_url)
    tables = list(Base.metadata.sorted_tables)

    try:
        async with target.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)

        data: dict[str, list[dict]] = {}
        async with source.connect() as conn:
            for table in tables:
                rows = (await conn.execute(select(table))).mappings().all()
                data[table.name] = [dict(row) for row in rows]

        is_postgres = target_url.startswith("postgresql")

        async with target.begin() as conn:
            if clean:
                if is_postgres:
                    names = ", ".join(f'"{t.name}"' for t in reversed(tables))
                    await conn.execute(
                        text(
                            f"TRUNCATE TABLE {names} "
                            "RESTART IDENTITY CASCADE"
                        )
                    )
                else:
                    for table in reversed(tables):
                        await conn.execute(table.delete())

            for table in tables:
                rows = data[table.name]
                if not rows:
                    print(f"{table.name}: пусто")
                    continue

                # users ссылается сам на себя (referred_by_id). Порядок вставки
                # может нарушить FK, поэтому сначала вставляем без ссылки,
                # затем проставляем её отдельным UPDATE.
                deferred: list[tuple[int, int | None]] = []
                if table.name == "users":
                    deferred = [
                        (row["id"], row["referred_by_id"]) for row in rows
                    ]
                    rows = [
                        {**row, "referred_by_id": None} for row in rows
                    ]

                await conn.execute(insert(table), rows)
                print(f"{table.name}: перенесено {len(rows)}")

                if deferred:
                    for user_id, referred_by in deferred:
                        if referred_by is None:
                            continue
                        await conn.execute(
                            table.update()
                            .where(table.c.id == user_id)
                            .values(referred_by_id=referred_by)
                        )

            if is_postgres:
                for table in tables:
                    if "id" not in table.c:
                        continue
                    await conn.execute(
                        text(
                            "SELECT setval("
                            f"pg_get_serial_sequence('{table.name}', 'id'), "
                            f"GREATEST((SELECT COALESCE(MAX(id), 1) "
                            f'FROM "{table.name}"), 1))'
                        )
                    )
    finally:
        await source.dispose()
        await target.dispose()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--source",
        default="sqlite+aiosqlite:///data/otc.db",
        help="URL исходной SQLite-базы",
    )
    parser.add_argument("--target", required=True, help="URL целевой базы")
    parser.add_argument(
        "--no-clean",
        action="store_true",
        help="Не очищать целевую базу перед копированием",
    )
    args = parser.parse_args()

    if not Path("data").exists() and args.source.startswith("sqlite"):
        print("Папка data не найдена — запускайте скрипт из корня проекта")
        raise SystemExit(1)

    asyncio.run(migrate(args.source, args.target, not args.no_clean))
    print("Готово.")


if __name__ == "__main__":
    main()
