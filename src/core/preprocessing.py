
def preprocess_call(call: dict) -> dict:
    """
    Validate and clean a customer-agent conversation.
    Preserve the original meaning and message order.
    """

    if not isinstance(call, dict):
        raise ValueError("Call must be a dictionary")

    call_id = call.get("call_id")
    messages = call.get("messages")

    if not call_id:
        raise ValueError("Missing call_id")

    if not isinstance(messages, list) or not messages:
        raise ValueError("Call must contain messages")

    cleaned_messages = []

    for message in messages:
        if not isinstance(message, dict):
            raise ValueError("Each message must be a dictionary")

        speaker = message.get("speaker")
        text = message.get("text")

        if speaker not in ["customer", "agent"]:
            raise ValueError(f"Invalid speaker: {speaker}")

        if not isinstance(text, str) or not text.strip():
            raise ValueError("Message text cannot be empty")

        cleaned_messages.append({
            "speaker": speaker,
            "text": " ".join(text.split())
        })

    agent_text = " ".join(
        message["text"]
        for message in cleaned_messages
        if message["speaker"] == "agent"
    )

    return {
        "call_id": call_id,
        "agent_id": call.get("agent_id"),
        "messages": cleaned_messages,
        "agent_text": agent_text
    }
