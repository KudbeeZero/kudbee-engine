"""Shared config access for the Kudbee engine (profiles-aware).

Reads (and safely writes) kudbee.toml. Python 3.11+ has tomllib for reading;
we hand-write on save (no external toml-writer dep) to keep the $0-ish spirit.

Schema: a top-level `active_profile`, a `[profiles.NAME]` table per named brain
(each with model/system/temperature/max_new_tokens/top_p/do_sample), and `[ui]`.
"""
import os
import threading

try:
    import tomllib  # py3.11+
except ModuleNotFoundError:  # pragma: no cover
    tomllib = None

DIR = os.path.dirname(os.path.abspath(__file__))
CONFIG_PATH = os.path.join(DIR, "kudbee.toml")

_DEFAULT_PROFILE = {
    "label": "Lyrics",
    "model": "Qwen/Qwen2.5-14B-Instruct",
    "system": (
        "You write original song lyrics only. Never quote or closely paraphrase "
        "an existing, famous, or living artist's lines — write something new "
        "every time."
    ),
    "temperature": 0.9,
    "max_new_tokens": 400,
    "top_p": 1.0,
    "do_sample": True,
}

_DEFAULTS = {
    "active_profile": "lyrics",
    "server": {
        "local_base": "http://localhost:8000",
        "public_base": "https://8000-01kwn2vv1y4btxw77ybvmvzne4.cloudspaces.litng.ai",
    },
    "profiles": {"lyrics": dict(_DEFAULT_PROFILE)},
    "ui": {
        "accent": "cyan",
        "thinking_phrases": [
            "Kudbee Thinking", "Kudbee Coding", "Kudbee Vibing",
            "Kudbee Cooking", "Kudbee Riffing", "Kudbee Composing",
            "Kudbee Freestyling", "Kudbee Brainstorming", "Kudbee Dreaming",
            "Kudbee Wordsmithing",
        ],
    },
}

_LOCK = threading.Lock()


def _merge(base, over):
    out = {k: (dict(v) if isinstance(v, dict) else v) for k, v in base.items()}
    for k, v in (over or {}).items():
        if isinstance(v, dict) and isinstance(out.get(k), dict):
            out[k] = _merge(out[k], v)
        else:
            out[k] = v
    return out


def load():
    """Return the full config dict, defaults filled in for missing keys."""
    data = {}
    if tomllib and os.path.exists(CONFIG_PATH):
        try:
            with open(CONFIG_PATH, "rb") as f:
                data = tomllib.load(f)
        except Exception:
            data = {}
    cfg = _merge(_DEFAULTS, data)
    # Ensure every profile has all fields filled from the default profile.
    for name, prof in list(cfg.get("profiles", {}).items()):
        cfg["profiles"][name] = _merge(_DEFAULT_PROFILE, prof)
    return cfg


def profile_names():
    return list(load()["profiles"].keys())


def active_profile_name():
    cfg = load()
    name = cfg.get("active_profile")
    if name not in cfg["profiles"]:
        # fall back to first defined profile
        name = next(iter(cfg["profiles"]), "lyrics")
    return name


def get_profile(name=None):
    """Return one profile dict (active profile if name is None)."""
    cfg = load()
    if name is None:
        name = active_profile_name()
    prof = cfg["profiles"].get(name)
    if prof is None:
        raise KeyError(f"unknown profile: {name!r} (have {list(cfg['profiles'])})")
    return prof


def gen_kwargs(name=None):
    """transformers .generate() kwargs for a profile."""
    p = get_profile(name)
    return dict(
        temperature=float(p["temperature"]),
        max_new_tokens=int(p["max_new_tokens"]),
        top_p=float(p["top_p"]),
        do_sample=bool(p["do_sample"]),
    )


def system_prompt(name=None):
    return get_profile(name)["system"]


def model_id(name=None):
    return get_profile(name)["model"]


def base_url(public=False):
    """The single source of truth for endpoint base URLs."""
    s = load()["server"]
    return s["public_base"] if public else s["local_base"]


def _toml_value(v):
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, (int, float)):
        return repr(v)
    if isinstance(v, list):
        items = ",\n    ".join(_toml_value(x) for x in v)
        return "[\n    " + items + ",\n]" if v else "[]"
    s = str(v).replace("\\", "\\\\").replace('"', '\\"')
    return f'"{s}"'


def save(cfg):
    """Write config back to kudbee.toml (atomic). Preserves a stable layout."""
    lines = [
        "# Kudbee engine — live settings + model profiles.",
        "# Edited by the Kudbee Control Center (or by hand).",
        "",
        f"active_profile = {_toml_value(cfg.get('active_profile', 'lyrics'))}",
        "",
    ]
    if "server" in cfg:
        lines.append("[server]")
        for k, v in cfg["server"].items():
            lines.append(f"{k} = {_toml_value(v)}")
        lines.append("")
    for name, prof in cfg.get("profiles", {}).items():
        lines.append(f"[profiles.{name}]")
        # keep a readable field order
        order = ["label", "model", "system", "temperature",
                 "max_new_tokens", "top_p", "do_sample"]
        for k in order:
            if k in prof:
                lines.append(f"{k} = {_toml_value(prof[k])}")
        for k, v in prof.items():
            if k not in order:
                lines.append(f"{k} = {_toml_value(v)}")
        lines.append("")
    if "ui" in cfg:
        lines.append("[ui]")
        for k, v in cfg["ui"].items():
            lines.append(f"{k} = {_toml_value(v)}")
        lines.append("")
    text = "\n".join(lines)
    with _LOCK:
        tmp = CONFIG_PATH + ".tmp"
        with open(tmp, "w") as f:
            f.write(text)
        os.replace(tmp, CONFIG_PATH)
    return text


def set_active_profile(name):
    cfg = load()
    if name not in cfg["profiles"]:
        raise KeyError(f"unknown profile: {name!r}")
    cfg["active_profile"] = name
    save(cfg)
    return cfg


def set_profile_value(profile, key, value):
    """Update one field of one profile and persist."""
    cfg = load()
    if profile not in cfg["profiles"]:
        raise KeyError(f"unknown profile: {profile!r}")
    cfg["profiles"][profile][key] = value
    save(cfg)
    return cfg
