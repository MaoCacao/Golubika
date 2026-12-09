from copy import deepcopy

from storage import save_profile

def set_auto_memory(profile: dict, enabled: bool) -> dict:
    updated_profile = deepcopy(profile)
    settings = updated_profile.setdefault(
        "profile_settings", {}
    )
    settings["auto_remember_interests"] = enabled

    # Save first, update active state afterward
    save_profile(updated_profile)
    return updated_profile

def get_memory_status(profile: dict) -> str:
    settings = profile.get("profile_settings", {})
    enabled = settings.get(
        "auto_remember_interests", False
    )

    return f"Automatic memory is {'ON' if enabled else 'OFF'}."
