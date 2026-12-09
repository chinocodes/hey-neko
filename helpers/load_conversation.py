from helpers.supabase_request import _supabase_request


def load_conversation(discord_user_id: int) -> tuple[str, list]:
    rows = _supabase_request(
        "GET",
        "conversations",
        params={"select": "id", "discord_user_id": f"eq.{discord_user_id}", "limit": "1"},
    )
    if rows:
        conversation_id = rows[0]["id"]
        item_rows = _supabase_request(
            "GET",
            "conversation_items",
            params={
                "select": "item",
                "conversation_id": f"eq.{conversation_id}",
                "order": "position.asc",
            },
        )
        return conversation_id, [row["item"] for row in item_rows]

    rows = _supabase_request(
        "POST",
        "conversations",
        params={"select": "id"},
        body={"discord_user_id": str(discord_user_id)},
        prefer="return=representation",
    )
    return rows[0]["id"], []
