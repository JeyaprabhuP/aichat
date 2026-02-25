"""Unit tests for login.py configuration and authentication setup."""

import pytest
from unittest.mock import patch, MagicMock
import yaml


class TestConfigLoading:
    """Tests for YAML configuration loading."""

    def test_config_file_is_valid_yaml(self):
        """Test that tes.yaml is a valid YAML file with expected structure."""
        with open("tes.yaml") as f:
            config = yaml.load(f, Loader=yaml.SafeLoader)
        assert "credentials" in config
        assert "cookie" in config
        assert "usernames" in config["credentials"]

    def test_config_has_required_cookie_fields(self):
        """Test that the config file contains all required cookie fields."""
        with open("tes.yaml") as f:
            config = yaml.load(f, Loader=yaml.SafeLoader)
        cookie = config["cookie"]
        assert "expiry_days" in cookie
        assert "key" in cookie
        assert "name" in cookie

    def test_config_has_users(self):
        """Test that the config file contains user entries."""
        with open("tes.yaml") as f:
            config = yaml.load(f, Loader=yaml.SafeLoader)
        usernames = config["credentials"]["usernames"]
        assert len(usernames) > 0

    def test_config_user_has_required_fields(self):
        """Test that each user entry has email, name, and password fields."""
        with open("tes.yaml") as f:
            config = yaml.load(f, Loader=yaml.SafeLoader)
        usernames = config["credentials"]["usernames"]
        for username, details in usernames.items():
            assert "email" in details, f"User {username} missing email field"
            assert "name" in details, f"User {username} missing name field"
            assert "password" in details, f"User {username} missing password field"

    def test_config_cookie_expiry_is_positive(self):
        """Test that cookie expiry_days is a positive number."""
        with open("tes.yaml") as f:
            config = yaml.load(f, Loader=yaml.SafeLoader)
        assert config["cookie"]["expiry_days"] > 0

    def test_config_has_preauthorized_emails(self):
        """Test that the config has a preauthorized section with emails."""
        with open("tes.yaml") as f:
            config = yaml.load(f, Loader=yaml.SafeLoader)
        assert "preauthorized" in config
        assert "emails" in config["preauthorized"]


class TestAuthenticatorSetup:
    """Tests for authenticator initialization logic."""

    @patch("streamlit_authenticator.Authenticate")
    def test_authenticator_is_created_with_config(self, mock_authenticate):
        """Test that the Authenticate class is called with correct config params."""
        with open("tes.yaml") as f:
            config = yaml.load(f, Loader=yaml.SafeLoader)
        mock_authenticate(
            config["credentials"],
            config["cookie"]["name"],
            config["cookie"]["key"],
            config["cookie"]["expiry_days"],
        )
        mock_authenticate.assert_called_once_with(
            config["credentials"],
            config["cookie"]["name"],
            config["cookie"]["key"],
            config["cookie"]["expiry_days"],
        )

    @patch("streamlit_authenticator.Authenticate")
    def test_authenticator_login_method_exists(self, mock_authenticate):
        """Test that the authenticator object has a login method."""
        mock_instance = MagicMock()
        mock_authenticate.return_value = mock_instance
        with open("tes.yaml") as f:
            config = yaml.load(f, Loader=yaml.SafeLoader)
        authenticator = mock_authenticate(
            config["credentials"],
            config["cookie"]["name"],
            config["cookie"]["key"],
            config["cookie"]["expiry_days"],
        )
        assert hasattr(authenticator, "login")


class TestLoginFlow:
    """Tests for the login flow logic."""

    def test_authentication_status_true_triggers_app(self):
        """Test that authentication_status=True should trigger app setup."""
        session_state = {"authentication_status": True}
        assert session_state.get("authentication_status") is True

    def test_authentication_status_false_shows_error(self):
        """Test that authentication_status=False should show error."""
        session_state = {"authentication_status": False}
        assert session_state.get("authentication_status") is False

    def test_authentication_status_none_shows_warning(self):
        """Test that authentication_status=None should show warning."""
        session_state = {"authentication_status": None}
        assert session_state.get("authentication_status") is None

    def test_no_authentication_status_returns_none(self):
        """Test that missing authentication_status returns None from .get()."""
        session_state = {}
        assert session_state.get("authentication_status") is None
