import os
import unittest
from types import SimpleNamespace
from unittest.mock import patch

from ai import groq_client


class GroqClientTests(unittest.TestCase):
    def test_reads_api_key_from_streamlit_secrets_when_environment_is_empty(self):
        secrets = {"GROQ_API_KEY": "test-key"}
        streamlit = SimpleNamespace(secrets=secrets)

        with patch.dict(os.environ, {}, clear=True), patch.object(
            groq_client, "st", streamlit
        ):
            self.assertEqual(groq_client._get_setting("GROQ_API_KEY"), "test-key")

    def test_environment_value_takes_precedence_over_streamlit_secrets(self):
        streamlit = SimpleNamespace(secrets={"GROQ_API_KEY": "secret-key"})

        with patch.dict(os.environ, {"GROQ_API_KEY": "environment-key"}), patch.object(
            groq_client, "st", streamlit
        ):
            self.assertEqual(groq_client._get_setting("GROQ_API_KEY"), "environment-key")

    def test_missing_local_secrets_file_returns_none(self):
        class StreamlitWithoutSecrets:
            @property
            def secrets(self):
                raise groq_client.StreamlitSecretNotFoundError(
                    "Streamlit secrets file is unavailable."
                )

        with patch.dict(os.environ, {}, clear=True), patch.object(
            groq_client, "st", StreamlitWithoutSecrets()
        ):
            self.assertIsNone(groq_client._get_setting("GROQ_API_KEY"))


if __name__ == "__main__":
    unittest.main()
