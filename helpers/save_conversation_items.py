from datetime import datetime, timezone

from helpers.supabase_request import _supabase_request


def save_conversation_items(conversation_id: str, history: list, start_position: int) -> None:
    new_items = history[start_position:]
    if not new_items:
        return

    rows = [
        {
            "conversation_id": conversation_id,
            "position": start_position + offset,
            "item": item,
        }
        for offset, item in enumerate(new_items)
    ]
    _supabase_request("POST", "conversation_items", body=rows, prefer="return=minimal")
    _supabase_request(
        "PATCH",
        "conversations",
        params={"id": f"eq.{conversation_id}"},
        body={"updated_at": datetime.now(timezone.utc).isoformat()},
        prefer="return=minimal",
    )
