"""Unit tests for app.py"""

import pytest
from unittest.mock import patch, MagicMock


class SessionStateMock(dict):
    """Mock that behaves like Streamlit session_state (dict + attribute access)."""

    def __getattr__(self, key):
        try:
            return self[key]
        except KeyError:
            raise AttributeError(key)

    def __setattr__(self, key, value):
        self[key] = value

    def __delattr__(self, key):
        try:
            del self[key]
        except KeyError:
            raise AttributeError(key)


class TestSetupPage:
    """Tests for the setup_page function."""

    @patch("app.st")
    def test_setup_page_sets_page_config(self, mock_st):
        """Test that setup_page calls set_page_config with correct arguments."""
        mock_st.session_state = SessionStateMock(name="TestUser")
        from app import setup_page
        setup_page()
        mock_st.set_page_config.assert_called_once_with(
            page_title="\t\u26a1 Voice Chatbot",
            layout="centered",
        )

    @patch("app.st")
    def test_setup_page_sets_header(self, mock_st):
        """Test that setup_page sets the main header."""
        mock_st.session_state = SessionStateMock(name="TestUser")
        from app import setup_page
        setup_page()
        mock_st.header.assert_called_once_with("Juma Chatbot!")

    @patch("app.st")
    def test_setup_page_sets_sidebar_header(self, mock_st):
        """Test that setup_page sets sidebar header with the user name."""
        mock_st.session_state = SessionStateMock(name="Alice")
        from app import setup_page
        setup_page()
        mock_st.sidebar.header.assert_called_once()
        args = mock_st.sidebar.header.call_args
        assert "Alice" in args[0][0]

    @patch("app.st")
    def test_setup_page_hides_main_menu(self, mock_st):
        """Test that setup_page injects CSS to hide the main menu."""
        mock_st.session_state = SessionStateMock(name="TestUser")
        from app import setup_page
        setup_page()
        mock_st.markdown.assert_called_once()
        css_arg = mock_st.markdown.call_args[0][0]
        assert "#MainMenu" in css_arg
        assert "visibility: hidden" in css_arg
        mock_st.markdown.assert_called_once_with(css_arg, unsafe_allow_html=True)


class TestGetChoice:
    """Tests for the get_choice function."""

    @patch("app.st")
    def test_get_choice_returns_radio_value(self, mock_st):
        """Test that get_choice returns the value from the sidebar radio."""
        mock_st.sidebar.radio.return_value = "Converse with Gemini 2.0"
        from app import get_choice
        result = get_choice()
        assert result == "Converse with Gemini 2.0"

    @patch("app.st")
    def test_get_choice_radio_has_correct_options(self, mock_st):
        """Test that get_choice provides the correct radio options."""
        mock_st.sidebar.radio.return_value = "Chat with a PDF"
        from app import get_choice
        get_choice()
        mock_st.sidebar.radio.assert_called_once()
        args = mock_st.sidebar.radio.call_args
        options = args[0][1]
        assert "Converse with Gemini 2.0" in options
        assert "Chat with a PDF" in options

    @patch("app.st")
    def test_get_choice_radio_label(self, mock_st):
        """Test that get_choice uses the correct label for the radio widget."""
        mock_st.sidebar.radio.return_value = "Converse with Gemini 2.0"
        from app import get_choice
        get_choice()
        args = mock_st.sidebar.radio.call_args
        assert args[0][0] == "Choose:"


class TestGetClear:
    """Tests for the get_clear function."""

    @patch("app.st")
    def test_get_clear_returns_button_value(self, mock_st):
        """Test that get_clear returns the value from the sidebar button."""
        mock_st.sidebar.button.return_value = True
        from app import get_clear
        result = get_clear()
        assert result is True

    @patch("app.st")
    def test_get_clear_button_not_pressed(self, mock_st):
        """Test that get_clear returns False when button is not pressed."""
        mock_st.sidebar.button.return_value = False
        from app import get_clear
        result = get_clear()
        assert result is False

    @patch("app.st")
    def test_get_clear_button_label(self, mock_st):
        """Test that get_clear creates a button with correct label and key."""
        mock_st.sidebar.button.return_value = False
        from app import get_clear
        get_clear()
        mock_st.sidebar.button.assert_called_once_with(
            "Start new session", key="clear"
        )


class TestMainConverse:
    """Tests for the main function - Converse with Gemini 2.0 branch."""

    @patch("app.genai")
    @patch("app.get_clear")
    @patch("app.get_choice")
    @patch("app.st")
    def test_main_converse_sets_subheader(self, mock_st, mock_get_choice, mock_get_clear, mock_genai):
        """Test that choosing Converse with Gemini 2.0 shows the correct subheader."""
        mock_get_choice.return_value = "Converse with Gemini 2.0"
        mock_get_clear.return_value = False
        mock_st.session_state = SessionStateMock(message=" ")
        mock_st.chat_input.return_value = None
        authenticator = MagicMock()
        mock_genai.Client.return_value = MagicMock()
        from app import main
        main(authenticator)
        mock_st.subheader.assert_called_with("Ask JumaAI")

    @patch("app.genai")
    @patch("app.get_clear")
    @patch("app.get_choice")
    @patch("app.st")
    def test_main_converse_clear_resets_message(self, mock_st, mock_get_choice, mock_get_clear, mock_genai):
        """Test that clicking clear resets message in session state."""
        mock_get_choice.return_value = "Converse with Gemini 2.0"
        mock_get_clear.return_value = True
        session_state = SessionStateMock(message="old message")
        mock_st.session_state = session_state
        mock_st.chat_input.return_value = None
        authenticator = MagicMock()
        mock_genai.Client.return_value = MagicMock()
        from app import main
        main(authenticator)
        # After clear, message is deleted then re-initialized to " "
        assert session_state.get("message") == " "

    @patch("app.genai")
    @patch("app.get_clear")
    @patch("app.get_choice")
    @patch("app.st")
    def test_main_converse_initializes_message(self, mock_st, mock_get_choice, mock_get_clear, mock_genai):
        """Test that message is initialized if not in session state."""
        mock_get_choice.return_value = "Converse with Gemini 2.0"
        mock_get_clear.return_value = False
        session_state = SessionStateMock()
        mock_st.session_state = session_state
        mock_st.chat_input.return_value = None
        authenticator = MagicMock()
        mock_genai.Client.return_value = MagicMock()
        from app import main
        main(authenticator)
        assert session_state.get("message") == " "

    @patch("app.genai")
    @patch("app.get_clear")
    @patch("app.get_choice")
    @patch("app.st")
    def test_main_converse_logout_called(self, mock_st, mock_get_choice, mock_get_clear, mock_genai):
        """Test that authenticator.logout is called in Converse mode."""
        mock_get_choice.return_value = "Converse with Gemini 2.0"
        mock_get_clear.return_value = False
        mock_st.session_state = SessionStateMock(message=" ")
        mock_st.chat_input.return_value = None
        authenticator = MagicMock()
        mock_genai.Client.return_value = MagicMock()
        from app import main
        main(authenticator)
        authenticator.logout.assert_called_once_with("Logout", "sidebar")


class TestMainChatWithPDF:
    """Tests for the main function - Chat with a PDF branch."""

    @patch("app.genai")
    @patch("app.get_clear")
    @patch("app.get_choice")
    @patch("app.st")
    def test_main_pdf_sets_subheader(self, mock_st, mock_get_choice, mock_get_clear, mock_genai):
        """Test that choosing Chat with a PDF shows the correct subheader."""
        mock_get_choice.return_value = "Chat with a PDF"
        mock_get_clear.return_value = False
        mock_st.session_state = SessionStateMock(message=" ")
        mock_st.file_uploader.return_value = None
        authenticator = MagicMock()
        mock_genai.Client.return_value = MagicMock()
        from app import main
        main(authenticator)
        mock_st.subheader.assert_called_with("Chat with your PDF file")

    @patch("app.genai")
    @patch("app.get_clear")
    @patch("app.get_choice")
    @patch("app.st")
    def test_main_pdf_clear_resets_message(self, mock_st, mock_get_choice, mock_get_clear, mock_genai):
        """Test that clicking clear resets message in PDF mode."""
        mock_get_choice.return_value = "Chat with a PDF"
        mock_get_clear.return_value = True
        session_state = SessionStateMock(message="old pdf message")
        mock_st.session_state = session_state
        mock_st.file_uploader.return_value = None
        authenticator = MagicMock()
        mock_genai.Client.return_value = MagicMock()
        from app import main
        main(authenticator)
        # After clear, message is deleted then re-initialized to " "
        assert session_state.get("message") == " "

    @patch("app.genai")
    @patch("app.get_clear")
    @patch("app.get_choice")
    @patch("app.st")
    def test_main_pdf_file_uploader_accepts_pdf(self, mock_st, mock_get_choice, mock_get_clear, mock_genai):
        """Test that the file uploader in PDF mode only accepts PDF files."""
        mock_get_choice.return_value = "Chat with a PDF"
        mock_get_clear.return_value = False
        mock_st.session_state = SessionStateMock(message=" ")
        mock_st.file_uploader.return_value = None
        authenticator = MagicMock()
        mock_genai.Client.return_value = MagicMock()
        from app import main
        main(authenticator)
        mock_st.file_uploader.assert_called_once()
        call_args = mock_st.file_uploader.call_args
        if call_args[1].get("type"):
            assert call_args[1]["type"] == ["pdf"]
        else:
            assert ["pdf"] in list(call_args[0])


class TestMainChatWithManyPDFs:
    """Tests for the main function - Chat with many PDFs branch."""

    @patch("app.types")
    @patch("app.PdfWriter")
    @patch("app.genai")
    @patch("app.get_clear")
    @patch("app.get_choice")
    @patch("app.st")
    def test_main_many_pdfs_clear_resets_message(self, mock_st, mock_get_choice, mock_get_clear, mock_genai, mock_pdf_writer, mock_types):
        """Test that clicking clear resets message in multi-PDF mode."""
        mock_get_choice.return_value = "Chat with many PDFs"
        mock_get_clear.return_value = True
        session_state = SessionStateMock(message="old multi-pdf message")
        mock_st.session_state = session_state
        mock_st.file_uploader.return_value = None
        authenticator = MagicMock()
        mock_genai.Client.return_value = MagicMock()
        from app import main
        main(authenticator)
        # After clear, message is deleted then re-initialized to " "
        assert session_state.get("message") == " "


class TestMainChatWithImage:
    """Tests for the main function - Chat with an image branch."""

    @patch("app.genai")
    @patch("app.get_clear")
    @patch("app.get_choice")
    @patch("app.st")
    def test_main_image_clear_resets_message(self, mock_st, mock_get_choice, mock_get_clear, mock_genai):
        """Test that clicking clear resets message in image mode."""
        mock_get_choice.return_value = "Chat with an image"
        mock_get_clear.return_value = True
        session_state = SessionStateMock(message="old image message")
        mock_st.session_state = session_state
        mock_st.file_uploader.return_value = None
        authenticator = MagicMock()
        mock_genai.Client.return_value = MagicMock()
        from app import main
        main(authenticator)
        # After clear, message is deleted then re-initialized to " "
        assert session_state.get("message") == " "

    @patch("app.genai")
    @patch("app.get_clear")
    @patch("app.get_choice")
    @patch("app.st")
    def test_main_image_file_uploader_accepts_correct_types(self, mock_st, mock_get_choice, mock_get_clear, mock_genai):
        """Test that the image file uploader accepts PNG and JPG files."""
        mock_get_choice.return_value = "Chat with an image"
        mock_get_clear.return_value = False
        mock_st.session_state = SessionStateMock(message=" ")
        mock_st.file_uploader.return_value = None
        authenticator = MagicMock()
        mock_genai.Client.return_value = MagicMock()
        from app import main
        main(authenticator)
        mock_st.file_uploader.assert_called_once()
        call_args = mock_st.file_uploader.call_args
        accepted_types = call_args[1].get("type") or call_args[0][1]
        assert "png" in accepted_types
        assert "jpg" in accepted_types


class TestMainChatWithAudio:
    """Tests for the main function - Chat with audio branch."""

    @patch("app.genai")
    @patch("app.get_clear")
    @patch("app.get_choice")
    @patch("app.st")
    def test_main_audio_sets_subheader(self, mock_st, mock_get_choice, mock_get_clear, mock_genai):
        """Test that choosing Chat with audio shows the correct subheader."""
        mock_get_choice.return_value = "Chat with audio"
        mock_get_clear.return_value = False
        mock_st.session_state = SessionStateMock(message=" ")
        mock_st.file_uploader.return_value = None
        authenticator = MagicMock()
        mock_genai.Client.return_value = MagicMock()
        from app import main
        main(authenticator)
        mock_st.subheader.assert_called_with("Chat with your audio file")

    @patch("app.genai")
    @patch("app.get_clear")
    @patch("app.get_choice")
    @patch("app.st")
    def test_main_audio_file_uploader_accepts_correct_types(self, mock_st, mock_get_choice, mock_get_clear, mock_genai):
        """Test that the audio file uploader accepts mp3 and wav files."""
        mock_get_choice.return_value = "Chat with audio"
        mock_get_clear.return_value = False
        mock_st.session_state = SessionStateMock(message=" ")
        mock_st.file_uploader.return_value = None
        authenticator = MagicMock()
        mock_genai.Client.return_value = MagicMock()
        from app import main
        main(authenticator)
        mock_st.file_uploader.assert_called_once()
        call_args = mock_st.file_uploader.call_args
        accepted_types = call_args[1].get("type") or call_args[0][1]
        assert "mp3" in accepted_types
        assert "wav" in accepted_types


class TestMainChatWithVideo:
    """Tests for the main function - Chat with video branch."""

    @patch("app.genai")
    @patch("app.get_clear")
    @patch("app.get_choice")
    @patch("app.st")
    def test_main_video_sets_subheader(self, mock_st, mock_get_choice, mock_get_clear, mock_genai):
        """Test that choosing Chat with video shows the correct subheader."""
        mock_get_choice.return_value = "Chat with video"
        mock_get_clear.return_value = False
        mock_st.session_state = SessionStateMock(message=" ")
        mock_st.file_uploader.return_value = None
        authenticator = MagicMock()
        mock_genai.Client.return_value = MagicMock()
        from app import main
        main(authenticator)
        mock_st.subheader.assert_called_with("Chat with your video file")

    @patch("app.genai")
    @patch("app.get_clear")
    @patch("app.get_choice")
    @patch("app.st")
    def test_main_video_file_uploader_accepts_correct_types(self, mock_st, mock_get_choice, mock_get_clear, mock_genai):
        """Test that the video file uploader accepts mp4 and mov files."""
        mock_get_choice.return_value = "Chat with video"
        mock_get_clear.return_value = False
        mock_st.session_state = SessionStateMock(message=" ")
        mock_st.file_uploader.return_value = None
        authenticator = MagicMock()
        mock_genai.Client.return_value = MagicMock()
        from app import main
        main(authenticator)
        mock_st.file_uploader.assert_called_once()
        call_args = mock_st.file_uploader.call_args
        accepted_types = call_args[1].get("type") or call_args[0][1]
        assert "mp4" in accepted_types
        assert "mov" in accepted_types

    @patch("app.genai")
    @patch("app.get_clear")
    @patch("app.get_choice")
    @patch("app.st")
    @patch("app.types")
    def test_main_video_clear_resets_message(self, mock_types, mock_st, mock_get_choice, mock_get_clear, mock_genai):
        """Test that clicking clear resets message in video mode."""
        mock_get_choice.return_value = "Chat with video"
        mock_get_clear.return_value = True
        session_state = SessionStateMock(message="old video message")
        mock_st.session_state = session_state
        mock_st.file_uploader.return_value = None
        authenticator = MagicMock()
        mock_genai.Client.return_value = MagicMock()
        from app import main
        main(authenticator)
        # After clear, message is deleted then re-initialized to " "
        assert session_state.get("message") == " "
