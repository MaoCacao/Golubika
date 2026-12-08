
import storage
from tools import execute_tool, remember_interest


def test_remember_interest(tmp_path, monkeypatch):
    monkeypatch.setattr(
        storage,
        "PROFILE_PATH",
        tmp_path / "profile.json"
    )
    profile = {
        "name": "Lisa",
        "interests": [],
        "preferences": {}
    }

    result = remember_interest(profile, "photography")

    assert result == "Remembered: photography"
    assert profile["interests"] == ["photography"]
    saved_profile = storage.load_profile()
    assert saved_profile["interests"] == ["photography"]

def test_remember_duplicated_interests(tmp_path, monkeypatch):
    monkeypatch.setattr(
        storage,
        "PROFILE_PATH",
        tmp_path / "profile.json"
    )
    profile = {
        "name": "Lisa",
        "interests": [],
        "preferences": {}
    }

    result = remember_interest(profile, "drawing")
    assert result == "Remembered: drawing"
    result = remember_interest(profile, "DRAWING")

    assert profile["interests"] == ["drawing"]
    saved_profile = storage.load_profile()
    assert saved_profile["interests"] == ["drawing"]

def test_remember_empty_interest(tmp_path, monkeypatch):
    profile_path = tmp_path / "profile.json"
    monkeypatch.setattr(storage, "PROFILE_PATH", profile_path)
    profile = {
        "name": "Lisa",
        "interests": [],
        "preferences": {}
    }

    result = remember_interest(profile, " ")

    assert result == "Cannot remember an empty interest."
    assert profile["interests"] == []
    assert not profile_path.exists()

def test_auto_memory_disabled(tmp_path, monkeypatch):
    profile_path = tmp_path / "profile.json"
    monkeypatch.setattr(storage, "PROFILE_PATH", profile_path)
    monkeypatch.setattr("builtins.input", lambda _: "no")
    profile = {
        "name": "Lisa",
        "interests": [],
        "preferences": {},
        "profile_settings": {"auto_remember_interests": False},
    }

    result = execute_tool("remember_interest", {"interest": "reading"}, profile)

    assert result == "Memory not saved. User declined."
    assert profile["interests"] == []
    assert not profile_path.exists()

def test_auto_memory_enabled_unexpected_input(tmp_path, monkeypatch):
    profile_path = tmp_path / "profile.json"
    monkeypatch.setattr(storage, "PROFILE_PATH", profile_path)
    profile = {
        "name": "Lisa",
        "interests": [],
        "preferences": {},
        "profile_settings": {
            "auto_remember_interests": True
        }
    }

    def unexpected_input(_):
        raise AssertionError("Confirmation should not be requested")

    monkeypatch.setattr("builtins.input", unexpected_input)

    result = execute_tool(
        "remember_interest",
        {"interest": "painting"},
        profile
    )

    assert result == "Remembered: painting"
    assert profile["interests"] == ["painting"]
    assert storage.load_profile()["interests"] == ["painting"]
