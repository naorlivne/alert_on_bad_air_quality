from unittest import TestCase

import requests
import requests_mock

from alert_on_bad_air.functions.air_quality.aqi import air_quality_index

FEED_URL = "http://api.waqi.info/feed/tel-aviv/?token=my_token"


class AirQualityIndexTests(TestCase):

    def test_returns_aqi_of_requested_city(self):
        with requests_mock.Mocker() as request_mocker:
            request_mocker.get(FEED_URL, json={"status": "ok", "data": {"aqi": 42}})
            self.assertEqual(air_quality_index("my_token", "tel-aviv"), 42)
            self.assertEqual(request_mocker.call_count, 1)

    def test_api_error_is_not_reported_as_air_quality(self):
        # on errors the API returns a message in "data" instead of a dict, this must never look like a valid reading
        with requests_mock.Mocker() as request_mocker:
            request_mocker.get(FEED_URL, json={"status": "error", "data": "Invalid key"})
            with self.assertRaises(TypeError):
                air_quality_index("my_token", "tel-aviv")

    def test_non_json_response_raises(self):
        with requests_mock.Mocker() as request_mocker:
            request_mocker.get(FEED_URL, status_code=502, text="Bad Gateway")
            with self.assertRaises(ValueError):
                air_quality_index("my_token", "tel-aviv")

    def test_connection_error_is_propagated(self):
        with requests_mock.Mocker() as request_mocker:
            request_mocker.get(FEED_URL, exc=requests.exceptions.ConnectionError)
            with self.assertRaises(requests.exceptions.ConnectionError):
                air_quality_index("my_token", "tel-aviv")
