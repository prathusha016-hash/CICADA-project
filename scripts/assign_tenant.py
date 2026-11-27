
import json
import os
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError
from urllib.parse import quote

from dotenv import load_dotenv

# Load credentials from backend/.env
env_path = Path(__file__).resolve().parents[1] / "backend" / ".env"
load_dotenv(env_path, override=False)

supabase_url = os.getenv("SUPABASE_URL", "").rstrip("/")
service_key = os.getenv("SUPABASE_SERVICE_ROLE_KEY", "")

if not supabase_url or not service_key:
    print("ERROR: SUPABASE_URL or SUPABASE_SERVICE_ROLE_KEY is missing in backend/.env")
    raise SystemExit(1)

user_id = input("Enter your Supabase Auth User ID: ").strip()

if not user_id:
    print("ERROR: User ID cannot be empty.")
    raise SystemExit(1)

endpoint = f"{supabase_url}/auth/v1/admin/users/{quote(user_id, safe='')}"

headers = {
    "apikey": service_key,
    "Authorization": f"Bearer {service_key}",
    "Content-Type": "application/json",
}

try:
    # Fetch the user's existing metadata
    get_request = Request(endpoint, headers=headers, method="GET")

    with urlopen(get_request) as response:
        user_data = json.loads(response.read().decode("utf-8"))

    if "user" in user_data:
        user_data = user_data["user"]

    # Preserve existing app_metadata
    app_metadata = user_data.get("app_metadata") or {}
    app_metadata["tenant_id"] = "tenant-edu-dept"

    # Update app_metadata
    payload = json.dumps({"app_metadata": app_metadata}).encode("utf-8")

    update_request = Request(
        endpoint,
        data=payload,
        headers=headers,
        method="PUT",
    )

    with urlopen(update_request) as response:
        updated_data = json.loads(response.read().decode("utf-8"))

    if "user" in updated_data:
        updated_data = updated_data["user"]

    updated_metadata = updated_data.get("app_metadata") or {}

    if updated_metadata.get("tenant_id") == "tenant-edu-dept":
        print("SUCCESS: Tenant assigned to your Supabase user.")
        print("Tenant ID:", updated_metadata["tenant_id"])
    else:
        print("The update response did not confirm the tenant assignment.")
        print("Please share the error or response, without sharing any keys.")

except HTTPError as error:
    print("Supabase returned an HTTP error:", error.code)
    print(error.read().decode("utf-8"))

except URLError as error:
    print("Could not connect to Supabase:", error.reason)

except Exception as error:
    print("Error:", error)
