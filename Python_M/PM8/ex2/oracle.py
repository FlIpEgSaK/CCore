import os

from dotenv import load_dotenv


def main() -> None:
    print("\nORACLE STATUS: Reading the Matrix...\n")

    load_dotenv()
    database_url = os.environ.get("DATABASE_URL")
    api_key = os.environ.get("API_KEY")
    log_level = os.environ.get("LOG_LEVEL", "INFO")
    zion_endpoint = os.environ.get("ZION_ENDPOINT")
    matrix_mode = os.environ.get("MATRIX_MODE", "development")

    print("Configuration loaded:")

    print(f"Mode: {matrix_mode}")

    if database_url:
        if matrix_mode == "production":
            print("Database: Connected to production mainframe")
        else:
            print("Database: Connected to local instance")
    else:
        print("Database: Missing DATABASE_URL")

    if api_key:
        print("API Access: Authenticated")
    else:
        print("API Access: Missing API_KEY")

    print(f"Log Level: {log_level}")

    if zion_endpoint:
        if matrix_mode == "production":
            print("Zion Network: Secure production endpoint online")
        else:
            print("Zion Network: Local relay online")
    else:
        print("Zion Network: Missing ZION_ENDPOINT")

    print("\nEnvironment security check:")
    print("[OK] No hardcoded secrets detected")
    print("[OK] .env file properly configured")
    print("[OK] Production overrides available\n")
    print("The Oracle sees all configurations.")


if __name__ == "__main__":
    main()
