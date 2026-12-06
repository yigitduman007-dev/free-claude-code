"""Normalize Claude Code system turns into the Messages system prompt."""

from collections.abc import Mapping

from free_claude_code.core.json_types import JsonObject, JsonValue


def normalize_inline_system_turns(body: JsonObject) -> JsonObject:
    """Move system-role turns into the top-level system prompt without losing text."""
    messages = body.get("messages")
    if not isinstance(messages, list):
        return body

    inline = [
        message
        for message in messages
        if isinstance(message, Mapping) and message.get("role") == "system"
    ]
    if not inline:
        return body

    existing_system = body.get("system")
    if existing_system is not None and not isinstance(existing_system, (str, list)):
        return body

    system: list[JsonValue] = []
    if isinstance(existing_system, str):
        system.append({"type": "text", "text": existing_system})
    elif isinstance(existing_system, list):
        system.extend(existing_system)

    remaining: list[JsonValue] = []
    for message in messages:
        if isinstance(message, Mapping) and message.get("role") == "system":
            content = message.get("content")
            if isinstance(content, str):
                system.append({"type": "text", "text": content})
            elif isinstance(content, list):
                system.extend(content)
            else:
                # Leave malformed turns for the normal request validator to reject.
                return body
            # Message-level metadata such as clear_at manages client history, not
            # provider content; the system text remains active for this request.
            continue
        remaining.append(message)

    normalized = dict(body)
    normalized["messages"] = remaining
    normalized["system"] = system
    return normalized
