import os
import runpy
from unittest import TestCase, mock

from alert_on_bad_air.alert_on_bad_air_quality_runner import init

RUNNER = "alert_on_bad_air.alert_on_bad_air_quality_runner"
ENTRYPOINT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "alert_on_bad_air_quality.py")

CONFIG = {
    "AQICN_API_KEY": "my_token",
    "CITY": "tel-aviv",
    "SMTP_SERVER": "smtp.test.com",
    "SENDER_EMAIL": "sender@test.com",
    "RECEIVER_EMAIL": "receiver@test.com",
    "EMAIL_PASSWORD": "password",
    "EMAIL_PORT": "465",
    "TELEGRAM_TOKEN": "123:now_with_colon",
    "CHAT_ID": "123",
}


class RunnerTests(TestCase):

    def run_init(self, air_quality, **extra_config):
        with mock.patch.dict(os.environ, {**CONFIG, **extra_config}, clear=True), \
                mock.patch(RUNNER + ".air_quality_index", return_value=air_quality) as self.air_quality_index, \
                mock.patch(RUNNER + ".Telegram") as self.telegram, \
                mock.patch(RUNNER + ".email_alert") as self.email_alert:
            init()

    def assert_alerted(self):
        self.telegram.assert_called_once_with("123:now_with_colon")
        self.telegram.return_value.send_alert.assert_called_once_with(123, "bad air quality")
        self.email_alert.assert_called_once_with("smtp.test.com", "sender@test.com", "receiver@test.com", "password",
                                                 "bad air quality", 465)

    def assert_not_alerted(self):
        self.telegram.return_value.send_alert.assert_not_called()
        self.email_alert.assert_not_called()

    def test_bad_air_quality_alerts_everywhere(self):
        self.run_init(151)
        self.air_quality_index.assert_called_once_with("my_token", "tel-aviv")
        self.assert_alerted()

    def test_good_air_quality_does_not_alert(self):
        self.run_init(20)
        self.assert_not_alerted()

    def test_air_quality_at_the_alert_level_does_not_alert(self):
        self.run_init(150)
        self.assert_not_alerted()

    def test_custom_alert_level(self):
        self.run_init(60, AQ_ALERT_LEVEL="50")
        self.assert_alerted()
        self.run_init(160, AQ_ALERT_LEVEL="200")
        self.assert_not_alerted()

    def test_every_required_variable_is_required(self):
        for missing in CONFIG:
            config = {key: value for key, value in CONFIG.items() if key != missing}
            with self.subTest(missing=missing), mock.patch.dict(os.environ, config, clear=True), \
                    mock.patch(RUNNER + ".air_quality_index") as air_quality_index:
                with self.assertRaises(ValueError):
                    init()
                air_quality_index.assert_not_called()


class EntrypointTests(TestCase):

    def test_script_runs_init(self):
        with mock.patch(RUNNER + ".init") as mock_init:
            runpy.run_path(ENTRYPOINT, run_name="__main__")
        mock_init.assert_called_once_with()

    def test_import_does_not_run_init(self):
        with mock.patch(RUNNER + ".init") as mock_init:
            runpy.run_path(ENTRYPOINT, run_name="alert_on_bad_air_quality")
        mock_init.assert_not_called()
