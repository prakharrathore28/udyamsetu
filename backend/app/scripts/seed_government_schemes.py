from app.database.connection import SessionLocal
from app.services.government_schemes import seed_government_schemes


def main() -> None:
    with SessionLocal() as db:
        count = seed_government_schemes(db)
    print(f"Loaded or refreshed {count} government scheme references.")


if __name__ == "__main__":
    main()
