import pytest

import storage

from settings import set_auto_memory, get_memory_status

@pytest.mark.parametrize(
    ("enabled", "original_status", "updated_status"),
    [(True, "OFF", "ON"), (False, "ON", "OFF")],
    ids=["enable", "disable"],
)
def test_set_auto_memory(tmp_path, monkeypatch, enabled, original_status, updated_status):
    monkeypatch.setattr(
        storage,
        "PROFILE_PATH",
        tmp_path / "profile.json"
    )
    profile = {
        "name": "Lisa",
        "interests": [],
        "profile_settings": {
            "auto_remember_interests": not enabled
        }
    }

    updated_profile = set_auto_memory(profile, enabled)

    assert get_memory_status(updated_profile) == f"Automatic memory is {updated_status}."
    assert get_memory_status(profile) == f"Automatic memory is {original_status}."
    assert storage.load_profile() == updated_profile

def test_set_auto_memory_preserves_profile_on_save_failure(tmp_path, monkeypatch):
    monkeypatch.setattr(storage, "PROFILE_PATH", tmp_path / "profile.json")
    profile = {"profile_settings": {"auto_remember_interests": False}}
    storage.save_profile(profile)

    def fail_replace(source, destination):
        raise OSError("disk write failed")

    monkeypatch.setattr(storage.os, "replace", fail_replace)

    with pytest.raises(OSError, match="disk write failed"):
        set_auto_memory(profile, True)

    assert get_memory_status(profile) == "Automatic memory is OFF."
    assert storage.load_profile() == profile


def test_default_memory_status(tmp_path, monkeypatch):
    profile_path = tmp_path / "profile.json"
    monkeypatch.setattr(storage, "PROFILE_PATH", profile_path)
    profile = {"name": "Lisa", "interests": []}

    assert get_memory_status(profile) == "Automatic memory is OFF."
    assert not profile_path.exists()
