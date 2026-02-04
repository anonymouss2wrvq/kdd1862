# tests/mineru_html/implementations/test_openai_api.py
from unittest.mock import MagicMock, patch

from mineru_html.api import MinerUHTMLConfig
from mineru_html.implementations.openai_api import MinerUHTML_OpenAI


class TestMinerUHTML_OpenAI:
    """Test cases for MinerUHTML_OpenAI class"""

    @patch('mineru_html.api.get_fallback_handler')
    @patch('mineru_html.implementations.openai_api.create_openai_backend')
    def test_init_with_default_config(self, mock_create_backend, mock_get_fallback_handler):
        """Test MinerUHTML_OpenAI initialization with default config"""
        mock_backend = MagicMock()
        mock_create_backend.return_value = mock_backend
        mock_fallback_handler = MagicMock()
        mock_get_fallback_handler.return_value = mock_fallback_handler

        mineru = MinerUHTML_OpenAI(
            base_url='https://api.openai.com/v1',
            sk='test_key',
            model='gpt-4'
        )

        # Verify create_openai_backend was called correctly
        mock_create_backend.assert_called_once_with(
            base_url='https://api.openai.com/v1',
            sk='test_key',
            model='gpt-4',
            max_context_window=128 * 1024,
            retry_times=3
        )

        # Verify instance creation was successful
        assert mineru.llm == mock_backend
        assert isinstance(mineru.config, MinerUHTMLConfig)
        assert mineru.config.use_fall_back == 'trafilatura'
        assert mineru.config.early_load is True
        assert mineru.config.prompt_version == 'compact'

    @patch('mineru_html.api.get_fallback_handler')
    @patch('mineru_html.implementations.openai_api.create_openai_backend')
    def test_init_with_custom_config(self, mock_create_backend, mock_get_fallback_handler):
        """Test MinerUHTML_OpenAI initialization with custom config"""
        mock_backend = MagicMock()
        mock_create_backend.return_value = mock_backend
        mock_fallback_handler = MagicMock()
        mock_get_fallback_handler.return_value = mock_fallback_handler

        custom_config = MinerUHTMLConfig(
            use_fall_back='bypass',
            early_load=False,
            prompt_version='v2'
        )

        mineru = MinerUHTML_OpenAI(
            base_url='https://api.custom.com/v1',
            sk='custom_key',
            model='gpt-3.5-turbo',
            config=custom_config,
            retry_times=5
        )

        # Verify create_openai_backend was called correctly
        mock_create_backend.assert_called_once_with(
            base_url='https://api.custom.com/v1',
            sk='custom_key',
            model='gpt-3.5-turbo',
            max_context_window=128 * 1024,
            retry_times=5
        )

        # Verify custom config was used correctly
        assert mineru.llm == mock_backend
        assert mineru.config == custom_config
        assert mineru.config.use_fall_back == 'bypass'
        assert mineru.config.early_load is False
        assert mineru.config.prompt_version == 'v2'

    @patch('mineru_html.api.get_fallback_handler')
    @patch('mineru_html.implementations.openai_api.create_openai_backend')
    def test_init_with_custom_retry_times(self, mock_create_backend, mock_get_fallback_handler):
        """Test MinerUHTML_OpenAI initialization with custom retry_times"""
        mock_backend = MagicMock()
        mock_create_backend.return_value = mock_backend
        mock_fallback_handler = MagicMock()
        mock_get_fallback_handler.return_value = mock_fallback_handler

        mineru = MinerUHTML_OpenAI(
            base_url='https://api.openai.com/v1',
            sk='test_key',
            model='gpt-4',
            retry_times=10
        )

        # Verify retry_times was passed correctly
        mock_create_backend.assert_called_once_with(
            base_url='https://api.openai.com/v1',
            sk='test_key',
            model='gpt-4',
            max_context_window=128 * 1024,
            retry_times=10
        )

        # Verify instance creation was successful
        assert mineru.llm == mock_backend

    @patch('mineru_html.api.get_fallback_handler')
    @patch('mineru_html.implementations.openai_api.create_openai_backend')
    def test_init_creates_backend_with_correct_max_context_window(self, mock_create_backend, mock_get_fallback_handler):
        """Test that create_openai_backend is called with correct max_context_window"""
        mock_backend = MagicMock()
        mock_create_backend.return_value = mock_backend
        mock_fallback_handler = MagicMock()
        mock_get_fallback_handler.return_value = mock_fallback_handler

        MinerUHTML_OpenAI(
            base_url='https://api.openai.com/v1',
            sk='test_key',
            model='gpt-4'
        )

        # Verify max_context_window is 128 * 1024
        call_kwargs = mock_create_backend.call_args[1]
        assert call_kwargs['max_context_window'] == 128 * 1024
