import json
import pytest

from unittest.mock import Mock
from ai import ask_golubika
from config import MAX_TOOL_ROUNDS


def test_simple_response():
    client = Mock()
    response = Mock()
    response.output = []
    response.output_text = "Coo! Hello, human!"
    client.responses.create.return_value = response
    messages = [
        {"role": "user", "content": "Hello!"}
    ]
    profile = {
        "name": "Lisa",
        "interests": [],
        "profile_settings": {
            "auto_remember_interests": False
        }
    }

    answer = ask_golubika(client, messages, profile)

    assert answer == "Coo! Hello, human!"
    client.responses.create.assert_called_once()
    kwargs = client.responses.create.call_args.kwargs
    assert kwargs["model"] == "gpt-4.1-mini"
    assert kwargs["parallel_tool_calls"] is False
    assert "Lisa" in kwargs["instructions"]
    assert kwargs["input"] == messages

def test_tool_call():
    client = Mock()
    tool_call = Mock()
    tool_call.type = "function_call"
    tool_call.name = "feed_golubika"
    tool_call.arguments = json.dumps({"seeds": 10})
    tool_call.call_id = "call_123"
    tool_call.model_dump.return_value = {
        "type": "function_call",
        "name": "feed_golubika",
        "arguments": '{"seeds": 10}',
        "call_id": "call_123"
    }
    first_response = Mock()
    first_response.output = [tool_call]
    second_response = Mock()
    second_response.output = []
    second_response.output_text = "Coo! Thank you!"
    client.responses.create.side_effect = [
        first_response,
        second_response
    ]
    messages = [{"role": "user", "content": "Here are 10 seeds!"}]
    profile = {
        "name": "Lisa",
        "interests": [],
        "profile_settings": {
            "auto_remember_interests": False
        }
    }

    answer = ask_golubika(client, messages, profile)

    assert answer == "Coo! Thank you!"
    assert client.responses.create.call_count == 2
    assert messages[-1] == {
        "type": "function_call_output",
        "call_id": "call_123",
        "output": "Delicious! I am a happy pigeon!"
    }

def test_tool_round_limit():
    client = Mock()
    tool_call = Mock()
    tool_call.type = "function_call"
    tool_call.name = "feed_golubika"
    tool_call.arguments = json.dumps({"seeds": 10})
    tool_call.call_id = "call_123"
    tool_call.model_dump.return_value = {
        "type": "function_call",
        "name": "feed_golubika",
        "arguments": '{"seeds": 10}',
        "call_id": "call_123"
    }
    response = Mock()
    response.output = [tool_call]
    client.responses.create.return_value = response
    messages = [{"role": "user", "content": "Here are 10 seeds!"}]
    profile = {
        "name": "Lisa",
        "interests": [],
        "profile_settings": {
            "auto_remember_interests": False
        }
    }

    with pytest.raises(RuntimeError, match="exceeded the maximum number of model calls"):
        ask_golubika(client, messages, profile)
    assert client.responses.create.call_count == MAX_TOOL_ROUNDS
