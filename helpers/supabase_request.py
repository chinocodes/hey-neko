import json
import os
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from dotenv import load_dotenv


load_dotenv()


def _supabase_request(method: str, path: str, *, params=None, body=None, prefer=None):
    """Make an authenticated request to the Supabase REST API."""
    supabase_url = os.environ["SUPABASE_URL"].rstrip("/")
    service_role_key = os.environ["SUPABASE_SERVICE_ROLE_KEY"]
    url = f"{supabase_url}/rest/v1/{path}"
    if params:
        url += "?" + urlencode(params)

    headers = {
        "apikey": service_role_key,
        "Content-Type": "application/json",
    }
    
    if not service_role_key.startswith("sb_secret_"):
        headers["Authorization"] = f"Bearer {service_role_key}"
    if prefer:
        headers["Prefer"] = prefer
    data = json.dumps(body).encode("utf-8") if body is not None else None
    request = Request(url, data=data, headers=headers, method=method)
    try:
        with urlopen(request, timeout=20) as response:
            response_body = response.read()
    except (HTTPError, URLError) as exc:
        detail = exc.read().decode("utf-8", errors="replace") if isinstance(exc, HTTPError) else str(exc)
        raise RuntimeError(f"Supabase request failed ({method} {path}): {detail}") from exc
    return json.loads(response_body) if response_body else None
