
import storage


def test_save_and_load_profile(tmp_path, monkeypatch):
    test_file = tmp_path / "profile.json"
    monkeypatch.setattr(
        storage,
        "PROFILE_PATH",
        test_file
    )
    profile = {
        "name": "Test Pigeon",
        "interests": ["painting"],
        "preferences": {}
    }

    storage.save_profile(profile)

    loaded_profile = storage.load_profile()
    assert loaded_profile == profile
