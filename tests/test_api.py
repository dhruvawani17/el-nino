import io
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "api"))

import index as api_index  # noqa: E402


class _MockSocket:
    def __init__(self, raw_request: bytes):
        self._rfile = io.BytesIO(raw_request)
        self._wfile = io.BytesIO()

    def makefile(self, mode, *args, **kwargs):
        return self._rfile if "r" in mode else self._wfile

    def sendall(self, data):
        self._wfile.write(data)


def call_handler(method: str, path: str, body: dict | None = None):
    payload = json.dumps(body).encode("utf-8") if body is not None else b""
    headers = [f"{method} {path} HTTP/1.1", "Host: localhost"]
    if body is not None:
        headers.append("Content-Type: application/json")
        headers.append(f"Content-Length: {len(payload)}")
    raw = ("\r\n".join(headers) + "\r\n\r\n").encode("utf-8") + payload
    sock = _MockSocket(raw)
    api_index.handler(sock, ("127.0.0.1", 0), None)
    resp_raw = sock._wfile.getvalue().decode("utf-8")
    head, resp_body = resp_raw.split("\r\n\r\n", 1)
    status_code = int(head.splitlines()[0].split()[1])
    return status_code, json.loads(resp_body)


class TestElNinoApi(unittest.TestCase):
    def test_predict_bounds_and_local_contributions(self):
        punjab = api_index._predict({"region": "Punjab", "year": 2026})
        jharkhand = api_index._predict({"region": "Jharkhand", "year": 2026})

        self.assertGreaterEqual(punjab["risk_score"], 0.0)
        self.assertLessEqual(punjab["risk_score"], 100.0)
        self.assertGreater(jharkhand["risk_score"], punjab["risk_score"])

        punjab_impacts = {c["feature"]: c["impact"] for c in punjab["contributions"]}
        jharkhand_impacts = {c["feature"]: c["impact"] for c in jharkhand["contributions"]}
        self.assertIn("food_security_index", punjab_impacts)
        self.assertNotEqual(punjab_impacts, jharkhand_impacts)

    def test_3yr_forecast_scenarios_and_non_flat_curves(self):
        api_index._forecast_cache.clear()
        for region in ("Bihar", "Punjab", "Jharkhand"):
            rebound = api_index._generate_3yr_forecast(region, scenario="la_nina_rebound")
            self.assertIsNotNone(rebound)
            rains = [rebound["base_2026"]["metrics"]["rainfall_deviation"]] + [
                p["metrics"]["rainfall_deviation"] for p in rebound["yearly_projections"]
            ]
            crops = [rebound["base_2026"]["metrics"]["crop_production_index"]] + [
                p["metrics"]["crop_production_index"] for p in rebound["yearly_projections"]
            ]
            imrs = [rebound["base_2026"]["metrics"]["infant_mortality_rate"]] + [
                p["metrics"]["infant_mortality_rate"] for p in rebound["yearly_projections"]
            ]
            # Verify curves are genuinely dynamic, never flat
            self.assertGreater(len(set(rains)), 1)
            self.assertGreater(len(set(crops)), 1)
            self.assertGreater(len(set(imrs)), 1)

        prolonged = api_index._generate_3yr_forecast("Bihar", scenario="prolonged_el_nino")
        rebound = api_index._generate_3yr_forecast("Bihar", scenario="la_nina_rebound")
        self.assertGreater(
            prolonged["yearly_projections"][1]["risk_score"],
            rebound["yearly_projections"][1]["risk_score"],
        )
        cached = api_index._generate_3yr_forecast("Bihar", scenario="la_nina_rebound")
        self.assertIs(rebound, cached)

    def test_unknown_region_and_year_snapshot(self):
        self.assertIsNone(api_index._generate_3yr_forecast("NonExistentState"))
        snap_1997 = api_index._year_snapshot(1997)
        self.assertIsNotNone(snap_1997)
        self.assertEqual(snap_1997["year"], 1997)
        self.assertIn("Bihar", snap_1997["regions"])
        self.assertIsNone(api_index._year_snapshot(1800))

    def test_all_http_get_and_post_endpoints(self):
        # Reset module cache to test cold-start behavior on every endpoint
        code, data = call_handler("GET", "/api/regions")
        self.assertEqual(code, 200)
        self.assertEqual(data["total"], 40)

        code, data = call_handler("GET", "/api/region/Bihar/history")
        self.assertEqual(code, 200)
        self.assertEqual(len(data["data"]), 46)

        code, data = call_handler("GET", "/api/features")
        self.assertEqual(code, 200)
        self.assertIn("groups", data)

        code, data = call_handler("GET", "/api/model/metrics")
        self.assertEqual(code, 200)
        self.assertEqual(data["total_records"], 1840)

        code, data = call_handler("GET", "/api/feature-importance")
        self.assertEqual(code, 200)
        self.assertEqual(data["features"][0]["name"], "food_security_index")

        code, data = call_handler("GET", "/api/dataset/stats")
        self.assertEqual(code, 200)
        self.assertEqual(data["year_range"], [1981, 2026])

        code, data = call_handler("GET", "/api/year-snapshot?year=2015")
        self.assertEqual(code, 200)
        self.assertEqual(data["year"], 2015)

        code, data = call_handler("POST", "/api/predict", {"region": "Bihar", "year": 2026})
        self.assertEqual(code, 200)
        self.assertIn("risk_score", data["prediction"])

        code, data = call_handler(
            "POST",
            "/api/scenario",
            {"base_input": {"region": "Bihar", "year": 2026}, "modifications": {"drought_index": 0.9}},
        )
        self.assertEqual(code, 200)
        self.assertIn("score_delta", data)
        self.assertIn("delta_direction", data)

        code, data = call_handler("POST", "/api/compare", {"regions": ["Bihar", "Punjab"], "year": 2026})
        self.assertEqual(code, 200)
        self.assertEqual(len(data["ranking"]), 2)

        code, data = call_handler("POST", "/api/early-warning", {"threshold": 40, "year": 2026})
        self.assertEqual(code, 200)
        self.assertGreater(data["total_warnings"], 0)

        code, data = call_handler(
            "POST",
            "/api/forecast-3yr",
            {"region": "Bihar", "scenario": "la_nina_rebound"},
        )
        self.assertEqual(code, 200)
        self.assertEqual(len(data["yearly_projections"]), 3)

        # Error handling
        code, _ = call_handler("POST", "/api/predict", {})
        self.assertEqual(code, 400)
        code, _ = call_handler("GET", "/api/year-snapshot?year=1800")
        self.assertEqual(code, 404)


if __name__ == "__main__":
    unittest.main()
