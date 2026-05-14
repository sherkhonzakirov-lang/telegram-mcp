import os
import httpx
from fastmcp import FastMCP

BOT_TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
API_BASE = f"https://api.telegram.org/bot{BOT_TOKEN}"

mcp = FastMCP(
    name="telegram",
    instructions=(
        "Tools for the Telegram Bot API. "
        "chat_id can be a username (@channelusername) or a numeric ID (-1001234567890). "
        "Use send_message for text, get_updates to read incoming messages. "
        "For anything not covered by a dedicated tool, use call_telegram_api."
    ),
)


async def _call(method: str, **params) -> dict | list:
    async with httpx.AsyncClient(timeout=30) as client:
        r = await client.post(
            f"{API_BASE}/{method}",
            json={k: v for k, v in params.items() if v is not None},
        )
        r.raise_for_status()
        data = r.json()
    if not data.get("ok"):
        raise RuntimeError(
            f"Telegram API error ({data.get('error_code')}): {data.get('description')}"
        )
    return data["result"]


@mcp.tool(annotations={"readOnlyHint": True})
async def get_me() -> dict:
    """Get basic info about the bot — id, username, name. Use this to verify the connection works."""
    return await _call("getMe")


@mcp.tool(annotations={"readOnlyHint": True})
async def get_updates(offset: int | None = None, limit: int = 20) -> list:
    """
    Fetch the latest incoming messages and events.
    Pass offset=last_update_id+1 to acknowledge and get newer updates.
    """
    return await _call("getUpdates", offset=offset, limit=limit, timeout=0)


@mcp.tool(annotations={"readOnlyHint": True})
async def get_chat(chat_id: str) -> dict:
    """Get info about a chat, group, or channel — title, type, member count, description."""
    return await _call("getChat", chat_id=chat_id)


@mcp.tool(annotations={"readOnlyHint": True})
async def get_chat_member(chat_id: str, user_id: int) -> dict:
    """Get info about a specific member of a chat — status, permissions, join date."""
    return await _call("getChatMember", chat_id=chat_id, user_id=user_id)


@mcp.tool(annotations={"readOnlyHint": False, "destructiveHint": False})
async def send_message(
    chat_id: str,
    text: str,
    parse_mode: str = "HTML",
    reply_to_message_id: int | None = None,
) -> dict:
    """
    Send a text message to a chat or channel.
    parse_mode: 'HTML' or 'MarkdownV2'. Supports bold, italic, links, code blocks.
    """
    return await _call(
        "sendMessage",
        chat_id=chat_id,
        text=text,
        parse_mode=parse_mode,
        reply_to_message_id=reply_to_message_id,
    )


@mcp.tool(annotations={"readOnlyHint": False, "destructiveHint": False})
async def send_photo(
    chat_id: str,
    photo: str,
    caption: str | None = None,
    parse_mode: str = "HTML",
) -> dict:
    """
    Send a photo to a chat.
    photo: a Telegram file_id from a previous upload, or a public HTTPS URL.
    """
    return await _call(
        "sendPhoto",
        chat_id=chat_id,
        photo=photo,
        caption=caption,
        parse_mode=parse_mode,
    )


@mcp.tool(annotations={"readOnlyHint": False, "destructiveHint": False})
async def forward_message(
    chat_id: str,
    from_chat_id: str,
    message_id: int,
) -> dict:
    """Forward a message from one chat to another."""
    return await _call(
        "forwardMessage",
        chat_id=chat_id,
        from_chat_id=from_chat_id,
        message_id=message_id,
    )


@mcp.tool(annotations={"readOnlyHint": False, "destructiveHint": False})
async def edit_message(
    chat_id: str,
    message_id: int,
    text: str,
    parse_mode: str = "HTML",
) -> dict:
    """Edit the text of a previously sent message."""
    return await _call(
        "editMessageText",
        chat_id=chat_id,
        message_id=message_id,
        text=text,
        parse_mode=parse_mode,
    )


@mcp.tool(annotations={"readOnlyHint": False, "destructiveHint": True})
async def delete_message(chat_id: str, message_id: int) -> bool:
    """Permanently delete a message. Cannot be undone."""
    return await _call("deleteMessage", chat_id=chat_id, message_id=message_id)


@mcp.tool(annotations={"readOnlyHint": False, "destructiveHint": False})
async def pin_message(
    chat_id: str,
    message_id: int,
    disable_notification: bool = False,
) -> bool:
    """Pin a message in a chat. The bot must be an admin with pin_messages permission."""
    return await _call(
        "pinChatMessage",
        chat_id=chat_id,
        message_id=message_id,
        disable_notification=disable_notification,
    )


@mcp.tool(annotations={"readOnlyHint": False})
async def call_telegram_api(method: str, params: dict | None = None) -> dict | list:
    """
    Call any Telegram Bot API method directly.
    method: API method name, e.g. 'sendVoice', 'getChatAdministrators', 'createChatInviteLink'.
    params: JSON object of parameters — see https://core.telegram.org/bots/api for the full reference.
    """
    return await _call(method, **(params or {}))


if __name__ == "__main__":
    mcp.run(
        transport="http",
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 8000)),
    )
