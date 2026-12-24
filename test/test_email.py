from unittest import TestCase, mock
from alert_on_bad_air.functions.alerts.email import *


class BaseTests(TestCase):

    @mock.patch("smtplib.SMTP_SSL")
    def test_email(self, mock_smtp):
        email_alert("localhost", "sender_email@test.com", "receiver_email@test.com", "password", "bad air quality", 1025)
        message = '''Subject: Bad air quality

    This message is to alert you it looks like it there is bad air quality.
    '''
        mock_smtp.return_value.sendmail.assert_called_once_with("sender_email@test.com", "receiver_email@test.com",
                                                                message)
        mock_smtp.assert_called_once_with("localhost", 1025, context=mock.ANY)
        mock_smtp.return_value.login.assert_called_once_with("sender_email@test.com", "password")

    @mock.patch("smtplib.SMTP_SSL")
    def test_email_numeric_password_is_sent_as_string(self, mock_smtp):
        # parse_it turns an all-digits password into an int
        email_alert("localhost", "sender_email@test.com", "receiver_email@test.com", 123456, "bad air quality")
        mock_smtp.assert_called_once_with("localhost", 465, context=mock.ANY)
        mock_smtp.return_value.login.assert_called_once_with("sender_email@test.com", "123456")

    @mock.patch("smtplib.SMTP_SSL")
    def test_email_failed_login_sends_nothing(self, mock_smtp):
        mock_smtp.return_value.login.side_effect = smtplib.SMTPAuthenticationError(535, b"denied")
        with self.assertRaises(smtplib.SMTPAuthenticationError):
            email_alert("localhost", "sender_email@test.com", "receiver_email@test.com", "wrong", "bad air quality")
        mock_smtp.return_value.sendmail.assert_not_called()
