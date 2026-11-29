import json
import unittest
from io import BytesIO
from unittest.mock import patch

import app


class InferenceContractTest(unittest.TestCase):
    def test_chunked_request_body_is_read(self):
        class FakeHeaders:
            def get(self, name, default=None):
                return "chunked" if name == "Transfer-Encoding" else default

        class FakeHandler:
            headers = FakeHeaders()
            rfile = BytesIO(b"7\r\n{\"a\":1}\r\n0\r\n\r\n")

        self.assertEqual(app.read_request_body(FakeHandler()), b'{"a":1}')

    def test_synthetic_prediction_contract(self):
        result = app.predict({"candidateText": "Java Spring Boot REST testing", "jobText": "Java backend engineer"})
        self.assertIn(result["label"], {"high", "medium", "low"})
        self.assertEqual(set(result["probabilities"]), {"high", "low", "medium"})
        self.assertTrue(result["experimental"])
        self.assertTrue(result["humanReviewRequired"])

    def test_validation_rejects_empty_text(self):
        with self.assertRaises(ValueError):
            app.predict({"candidateText": " ", "jobText": "backend"})


if __name__ == "__main__":
    unittest.main()
