import importlib.util
import unittest

spec = importlib.util.spec_from_file_location(
    "status", "custom_components/hass_dyson/humidifier_status.py"
)
status = importlib.util.module_from_spec(spec)
spec.loader.exec_module(status)


class StatusTests(unittest.TestCase):
    def test_auto_target(self):
        self.assertEqual(status.target_key({"haut": "ON", "rect": "0045"}), "rect")
        self.assertEqual(
            status.target_key({"haut": ["OFF", "ON"], "rect": "0045"}), "rect"
        )
        self.assertEqual(status.target_key({}), "humt")

    def test_faults(self):
        self.assertIsNone(status.active_errors({}))
        self.assertEqual(
            status.active_errors({"product-errors": {"prot": "FAIL", "x": "OK"}}),
            {"product-errors": {"prot": "FAIL"}},
        )
        self.assertEqual(status.active_errors({"product-errors": {}}), {})

    def test_action(self):
        self.assertEqual(status.action({"hume": "HUMD", "msta": "HUMD"}), "humidifying")
        self.assertEqual(status.action({"hume": "HUMD", "msta": "OFF"}), "idle")
        self.assertEqual(
            status.action({"fpwr": "OFF", "hume": "HUMD", "msta": "HUMD"}), "off"
        )
        self.assertIsNone(status.action({"hume": "HUMD"}))


if __name__ == "__main__":
    unittest.main()


class CleaningTests(unittest.TestCase):
    def test_cleaning(self):
        self.assertIsNone(status.cleaning({"psta": "CLNG"}))
        self.assertTrue(status.cleaning({"clcr": "CLAC"}))
        self.assertFalse(status.cleaning({"clcr": "CLCM"}))
        self.assertFalse(status.cleaning({"psta": "OFF", "clcr": "CLNO"}))
        self.assertIsNone(status.cleaning({}))
        self.assertIsNone(status.cleaning({"psta": "NEW"}))
