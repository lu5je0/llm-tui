import json
import os
from pathlib import Path
import tempfile
import time


def read_json(path):
    try:
        value = json.loads(path.read_text(encoding="utf-8-sig"))
    except FileNotFoundError:
        return {}
    if not isinstance(value, dict):
        raise ValueError(f"Expected a JSON object in {path}")
    return value


def write_json(path, value):
    path = path.resolve()
    try:
        mode = path.stat().st_mode & 0o777
    except FileNotFoundError:
        mode = 0o600
    with tempfile.NamedTemporaryFile(dir=path.parent, prefix=f".{path.name}.", delete=False,
                                     mode="w", encoding="utf-8") as output:
        temporary = Path(output.name)
        try:
            os.fchmod(output.fileno(), mode)
            json.dump(value, output, indent=2, ensure_ascii=False)
            output.write("\n")
            output.flush()
            os.replace(temporary, path)
        finally:
            temporary.unlink(missing_ok=True)


def update_catalog(agent_dir, catalog, default):
    settings_path = agent_dir / "settings.json"
    models_path = agent_dir / "models.json"
    # Pi's settings writer uses a mkdir-based lock with this same name.
    lock = settings_path.with_suffix(".json.lock")
    deadline = time.monotonic() + 3
    while True:
        try:
            lock.mkdir()
            break
        except FileExistsError:
            if time.monotonic() >= deadline:
                raise RuntimeError(f"Pi settings are locked: {settings_path}") from None
            time.sleep(0.05)

    try:
        settings = read_json(settings_path)
        registry = read_json(models_path)
        previous_providers = registry.get("providers", {})
        providers = previous_providers.copy()
        enabled = []
        for provider_id, models in catalog.items():
            previous = previous_providers.get(provider_id, {})
            if not models:
                if previous.get("models"):
                    providers[provider_id] = {**previous, "models": []}
                continue
            active = default if default and default[0] == provider_id else None
            base_url, _, key_file = models[active[1]] if active else next(iter(models.values()))
            provider = previous.copy() if previous else {
                "api": "openai-completions",
                "compat": {"thinkingFormat": "qwen-chat-template", "supportsReasoningEffort": False,
                           "supportsDeveloperRole": False, "supportsStore": False, "maxTokensField": "max_tokens"},
            }
            if active or not provider.get("baseUrl"):
                provider["baseUrl"] = base_url
            api_key = key_file.read_text().strip() if key_file and key_file.is_file() else ""
            if api_key:
                provider["apiKey"] = api_key
            provider.setdefault("apiKey", "local")
            previous_models = {entry["id"]: entry for entry in previous.get("models", [])}
            provider["models"] = [
                {**entry, **previous_models.get(model_id, {}), "contextWindow": entry["contextWindow"], "input": entry["input"]}
                for model_id, (_, entry, _) in models.items()
            ]
            providers[provider_id] = provider
            enabled.extend(f"{provider_id}/{model_id}" for model_id in models)

        if providers != previous_providers:
            write_json(models_path, {**registry, "providers": providers})

        updated_settings = {**settings, "enabledModels": enabled}
        if default:
            updated_settings.update(defaultProvider=default[0], defaultModel=default[1])
        if updated_settings != settings:
            write_json(settings_path, updated_settings)
        return len(enabled)
    finally:
        lock.rmdir()
