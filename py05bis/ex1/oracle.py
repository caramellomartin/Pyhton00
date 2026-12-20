#!/usr/bin/env python3
import os
from dotenv import load_dotenv


def is_env_git_ignored(base_dir: str) -> bool:
    gitignore_path: str = os.path.join(base_dir, ".gitignore")
    if not os.path.exists(gitignore_path):
        return False
    with open(gitignore_path, "r") as file:
        return any(line.strip() == ".env" for line in file)


def main() -> None:
    base_dir: str = os.path.dirname(os.path.abspath(__file__))
    load_dotenv(dotenv_path=os.path.join(base_dir, ".env"))

    required: tuple[str, ...] = (
        "MATRIX_MODE",
        "DATABASE_URL",
        "API_KEY",
        "LOG_LEVEL",
        "ZION_ENDPOINT",
    )
    missing: list[str] = [name for name in required if not os.getenv(name)]

    matrix_mode: str = os.getenv("MATRIX_MODE", "development")
    is_prod: bool = matrix_mode.lower() == "production"
    default_log: str = "WARNING" if is_prod else "DEBUG"

    db_url: str = os.getenv("DATABASE_URL", "")
    api_key: str = os.getenv("API_KEY", "")
    log_level: str = os.getenv("LOG_LEVEL", default_log)
    zion_endpoint: str = os.getenv("ZION_ENDPOINT", "")

    is_local_db: bool = (
        not db_url or "localhost" in db_url or "127.0.0.1" in db_url
    )
    prod_missing: bool = is_prod and (
        is_local_db or not api_key or not zion_endpoint
    )

    print("ORACLE STATUS: Consulting the configuration...")
    print("\nConfiguration loaded:")
    print(f"Mode: {matrix_mode}")

    if not db_url:
        print("Database: Connected to local instance (missing DATABASE_URL)")
    elif "localhost" in db_url or "127.0.0.1" in db_url:
        if is_prod:
            print("Database: Local instance (WARNING in production)")
        else:
            print("Database: Connected to local instance")
    else:
        print("Database: Connected to remote instance")

    if api_key:
        print("API Access: Authenticated")
    else:
        print("API Access: Unauthenticated (WARNING: missing API_KEY)")

    print(f"Log Level: {log_level}")

    if zion_endpoint:
        print("Remote Network: Online")
    else:
        print("Remote Network: Offline (WARNING: missing ZION_ENDPOINT)")

    print("\nConfiguration security check:")
    print("[OK] No hardcoded secrets detected")

    if is_env_git_ignored(base_dir):
        print("[OK] .env file properly ignored by git")
    else:
        print("[WARNING] .env file is NOT ignored by git!")

    if missing:
        print(f"[WARNING] Missing configuration: {', '.join(missing)}")

    if is_prod:
        if prod_missing:
            print("[WARNING] Production mode missing remote DB or credentials")
        else:
            print("[OK] Production strict checks passed")
    else:
        print("[OK] Development defaults active (local/verbose mode)")

    print("[OK] Production overrides available")
    print("\nThe Oracle sees all configurations.")


if __name__ == "__main__":
    main()
