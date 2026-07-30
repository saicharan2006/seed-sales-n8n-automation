import json
import os
from typing import Dict, Any

class ConfigLoader:
    _instance = None
    _config: Dict[str, Any] = {}

    def __new__(cls, config_path: str = None):
        if cls._instance is None:
            cls._instance = super(ConfigLoader, cls).__new__(cls)
            if config_path is None:
                base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
                config_path = os.path.join(base_dir, "config", "config.json")
            cls._instance._load_env_file()
            cls._instance.load_config(config_path)
        return cls._instance

    def _load_env_file(self):
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        env_paths = [os.path.join(base_dir, ".env"), os.path.join(base_dir, ".env.example")]
        
        for env_path in env_paths:
            if os.path.exists(env_path):
                try:
                    with open(env_path, "r", encoding="utf-8") as f:
                        for line in f:
                            line = line.strip()
                            if line and not line.startswith("#") and "=" in line:
                                k, v = line.split("=", 1)
                                k = k.strip()
                                v = v.strip().strip("'\"")
                                if k and not os.environ.get(k):
                                    os.environ[k] = v
                except Exception:
                    pass

    def load_config(self, config_path: str):
        if not os.path.exists(config_path):
            raise FileNotFoundError(f"Configuration file not found at: {config_path}")
        with open(config_path, "r", encoding="utf-8") as f:
            self._config = json.load(f)

    @property
    def active_environment(self) -> str:
        env_val = os.getenv("SEEDSALES_ENV") or self._config.get("active_environment", "demo")
        return env_val.lower()

    def get_base_url(self) -> str:
        env = self.active_environment
        env_map = self._config.get("environments", {})
        if env in env_map:
            return env_map[env]
        return self._config.get("url", "http://localhost:8080")

    def set_environment(self, env: str):
        if env:
            os.environ["SEEDSALES_ENV"] = env
            self._config["active_environment"] = env
            env_map = self._config.get("environments", {})
            if env in env_map:
                self._config["url"] = env_map[env]

    def get(self, *keys, default=None) -> Any:
        if not keys:
            return default

        # Handle env var credential overlays
        if keys[0] == "login":
            sub_key = keys[1] if len(keys) > 1 else ""
            if sub_key in ["username", "mobile_number"]:
                env_user = os.getenv("SEEDSALES_USERNAME") or os.getenv("SEEDSALES_MOBILE")
                if env_user:
                    return env_user
            elif sub_key == "password":
                env_pass = os.getenv("SEEDSALES_PASSWORD")
                if env_pass:
                    return env_pass

        # Handle root level config lookup
        val = self._config
        for k in keys:
            if isinstance(val, dict) and k in val:
                val = val[k]
            else:
                return default
        return val

    @property
    def config(self) -> Dict[str, Any]:
        return self._config
