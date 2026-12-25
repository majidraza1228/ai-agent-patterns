"""Reusable test helpers: mock Anthropic response builders."""
from unittest.mock import MagicMock


def text_response(text: str):
    block = MagicMock()
    block.type = "text"
    block.text = text
    response = MagicMock()
    response.content = [block]
    response.stop_reason = "end_turn"
    return response


def tool_response(name: str, input_data: dict, tool_id: str = "toolu_01"):
    block = MagicMock()
    block.type = "tool_use"
    block.name = name
    block.id = tool_id
    block.input = input_data
    response = MagicMock()
    response.content = [block]
    response.stop_reason = "tool_use"
    return response


def mock_client(*responses):
    """Return a MagicMock client whose messages.create returns responses in order."""
    client = MagicMock()
    client.messages.create.side_effect = list(responses)
    return client
