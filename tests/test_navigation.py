"""Unit tests for navigation.py"""

import pytest
from unittest.mock import patch, MagicMock


class TestGetPage:
    """Tests for the get_page function."""

    @patch("navigation.st")
    def test_get_page_returns_default_login(self, mock_st):
        """Test that get_page returns login when no query param is set."""
        mock_st.experimental_get_query_params.return_value = {}
        from navigation import get_page
        result = get_page()
        assert result == "login"

    @patch("navigation.st")
    def test_get_page_returns_chat(self, mock_st):
        """Test that get_page returns chat when page=chat is in query params."""
        mock_st.experimental_get_query_params.return_value = {"page": ["chat"]}
        from navigation import get_page
        result = get_page()
        assert result == "chat"

    @patch("navigation.st")
    def test_get_page_returns_first_value(self, mock_st):
        """Test that get_page returns the first value from the page param list."""
        mock_st.experimental_get_query_params.return_value = {
            "page": ["chat", "login"]
        }
        from navigation import get_page
        result = get_page()
        assert result == "chat"


class TestSetPage:
    """Tests for the set_page function."""

    @patch("navigation.st")
    def test_set_page_sets_query_params(self, mock_st):
        """Test that set_page calls experimental_set_query_params with the page."""
        from navigation import set_page
        set_page("chat")
        mock_st.experimental_set_query_params.assert_called_once_with(page="chat")

    @patch("navigation.st")
    def test_set_page_login(self, mock_st):
        """Test that set_page can set the page to login."""
        from navigation import set_page
        set_page("login")
        mock_st.experimental_set_query_params.assert_called_once_with(page="login")


class TestRenderNavbar:
    """Tests for the render_navbar function."""

    @patch("navigation.st")
    def test_render_navbar_calls_markdown(self, mock_st):
        """Test that render_navbar calls st.markdown with HTML content."""
        from navigation import render_navbar
        render_navbar("chat")
        mock_st.markdown.assert_called_once()
        args = mock_st.markdown.call_args
        assert args[1].get("unsafe_allow_html") is True

    @patch("navigation.st")
    def test_render_navbar_chat_active(self, mock_st):
        """Test that render_navbar marks chat as active when active=chat."""
        from navigation import render_navbar
        render_navbar("chat")
        html_content = mock_st.markdown.call_args[0][0]
        assert "Chat" in html_content
        assert "Logout" in html_content

    @patch("navigation.st")
    def test_render_navbar_contains_navigation_links(self, mock_st):
        """Test that render_navbar includes navigation links."""
        from navigation import render_navbar
        render_navbar("chat")
        html_content = mock_st.markdown.call_args[0][0]
        assert "?page=chat" in html_content
        assert "?page=login" in html_content

    @patch("navigation.st")
    def test_render_navbar_has_css_styles(self, mock_st):
        """Test that render_navbar includes necessary CSS styles."""
        from navigation import render_navbar
        render_navbar("chat")
        html_content = mock_st.markdown.call_args[0][0]
        assert ".navbar" in html_content
        assert ".nav-item" in html_content
        assert ".active" in html_content


class TestMainRouter:
    """Tests for the main router function."""

    @patch("navigation.login")
    @patch("navigation.app")
    @patch("navigation.render_navbar")
    @patch("navigation.set_page")
    @patch("navigation.get_page")
    @patch("navigation.st")
    def test_main_unauthenticated_redirects_to_login(
        self, mock_st, mock_get_page, mock_set_page, mock_render_navbar, mock_app, mock_login
    ):
        """Test that unauthenticated users on non-login pages are redirected."""
        mock_st.session_state = MagicMock()
        mock_st.session_state.authenticated = False
        mock_get_page.return_value = "chat"
        from navigation import main
        main()
        mock_set_page.assert_called_once_with("login")
        mock_st.experimental_rerun.assert_called_once()

    @patch("navigation.login")
    @patch("navigation.app")
    @patch("navigation.render_navbar")
    @patch("navigation.set_page")
    @patch("navigation.get_page")
    @patch("navigation.st")
    def test_main_authenticated_chat_renders_navbar(
        self, mock_st, mock_get_page, mock_set_page, mock_render_navbar, mock_app, mock_login
    ):
        """Test that authenticated users on chat page see the navbar."""
        mock_st.session_state = MagicMock()
        mock_st.session_state.authenticated = True
        mock_get_page.return_value = "chat"
        from navigation import main
        main()
        mock_render_navbar.assert_called_once_with("chat")

    @patch("navigation.login")
    @patch("navigation.app")
    @patch("navigation.render_navbar")
    @patch("navigation.set_page")
    @patch("navigation.get_page")
    @patch("navigation.st")
    def test_main_login_page_no_navbar(
        self, mock_st, mock_get_page, mock_set_page, mock_render_navbar, mock_app, mock_login
    ):
        """Test that the login page does not render the navbar."""
        mock_st.session_state = MagicMock()
        mock_st.session_state.authenticated = True
        mock_get_page.return_value = "login"
        from navigation import main
        main()
        mock_render_navbar.assert_not_called()

    @patch("navigation.login")
    @patch("navigation.app")
    @patch("navigation.render_navbar")
    @patch("navigation.set_page")
    @patch("navigation.get_page")
    @patch("navigation.st")
    def test_main_routes_to_chat(
        self, mock_st, mock_get_page, mock_set_page, mock_render_navbar, mock_app, mock_login
    ):
        """Test that page=chat routes to app.main()."""
        mock_st.session_state = MagicMock()
        mock_st.session_state.authenticated = True
        mock_get_page.return_value = "chat"
        from navigation import main
        main()
        mock_app.main.assert_called_once()

    @patch("navigation.login")
    @patch("navigation.app")
    @patch("navigation.render_navbar")
    @patch("navigation.set_page")
    @patch("navigation.get_page")
    @patch("navigation.st")
    def test_main_login_page_calls_login(
        self, mock_st, mock_get_page, mock_set_page, mock_render_navbar, mock_app, mock_login
    ):
        """Test that page=login calls the login module."""
        mock_st.session_state = MagicMock()
        mock_st.session_state.authenticated = False
        mock_get_page.return_value = "login"
        from navigation import main
        main()
        mock_login.assert_called_once()
