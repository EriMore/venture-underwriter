import importlib.util
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "register_local_plugin.py"
SPEC = importlib.util.spec_from_file_location("register_local_plugin", SCRIPT)
registration = importlib.util.module_from_spec(SPEC)
assert SPEC.loader
SPEC.loader.exec_module(registration)


class RegistrationTests(unittest.TestCase):
    def test_preserves_unrelated_entries_and_is_idempotent(self):
        data = {"name": "personal", "interface": {"displayName": "Mine"}, "plugins": [{"name": "other"}]}
        registration.updated_marketplace(data)
        registration.updated_marketplace(data)
        self.assertEqual(data["interface"]["displayName"], "Mine")
        self.assertEqual([item["name"] for item in data["plugins"]], ["other", "venture-underwriter"])
        entry = data["plugins"][-1]
        self.assertEqual(entry["policy"]["installation"], "AVAILABLE")
        self.assertEqual(entry["policy"]["authentication"], "ON_INSTALL")

    def test_rejects_non_personal_marketplace(self):
        with self.assertRaises(ValueError):
            registration.updated_marketplace({"name": "team", "plugins": []})


if __name__ == "__main__":
    unittest.main()
