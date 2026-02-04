# tests/mineru_html/implementations/test_transformers_api.py
from unittest.mock import MagicMock, patch

from transformers import AutoTokenizer

from mineru_html.api import MinerUHTMLConfig
from mineru_html.implementations.transformers_api import \
    MinerUHTML_Transformers


class TestMinerUHTML_Transformers:
    """Test cases for MinerUHTML_Transformers class"""

    @patch('mineru_html.api.get_fallback_handler')
    @patch('mineru_html.implementations.transformers_api.create_transformers_backend')
    def test_init_with_default_config(self, mock_create_backend, mock_get_fallback_handler):
        """Test MinerUHTML_Transformers initialization with default config"""
        mock_backend = MagicMock()
        mock_create_backend.return_value = mock_backend
        mock_fallback_handler = MagicMock()
        mock_get_fallback_handler.return_value = mock_fallback_handler

        mineru = MinerUHTML_Transformers(
            model_path='test_model_path'
        )

        # Verify create_transformers_backend was called correctly
        mock_create_backend.assert_called_once_with(
            model_path='test_model_path',
            max_context_window=32 * 1024,
            tokenizer=None,
            model_init_kwargs={'device_map': 'auto', 'dtype': 'auto'},
            model_gen_kwargs=None
        )

        # Verify instance creation was successful
        assert mineru.llm == mock_backend
        assert isinstance(mineru.config, MinerUHTMLConfig)
        assert mineru.config.use_fall_back == 'trafilatura'
        assert mineru.config.early_load is True
        assert mineru.config.prompt_version == 'compact'

    @patch('mineru_html.api.get_fallback_handler')
    @patch('mineru_html.implementations.transformers_api.create_transformers_backend')
    def test_init_with_custom_config(self, mock_create_backend, mock_get_fallback_handler):
        """Test MinerUHTML_Transformers initialization with custom config"""
        mock_backend = MagicMock()
        mock_create_backend.return_value = mock_backend
        mock_fallback_handler = MagicMock()
        mock_get_fallback_handler.return_value = mock_fallback_handler

        custom_config = MinerUHTMLConfig(
            use_fall_back='bypass',
            early_load=False,
            prompt_version='v0'
        )

        mineru = MinerUHTML_Transformers(
            model_path='test_model_path',
            config=custom_config
        )

        # Verify create_transformers_backend was called correctly
        mock_create_backend.assert_called_once_with(
            model_path='test_model_path',
            max_context_window=32 * 1024,
            tokenizer=None,
            model_init_kwargs={'device_map': 'auto', 'dtype': 'auto'},
            model_gen_kwargs=None
        )

        # Verify custom config was used correctly
        assert mineru.llm == mock_backend
        assert mineru.config == custom_config
        assert mineru.config.use_fall_back == 'bypass'
        assert mineru.config.early_load is False
        assert mineru.config.prompt_version == 'v0'

    @patch('mineru_html.api.get_fallback_handler')
    @patch('mineru_html.implementations.transformers_api.create_transformers_backend')
    def test_init_with_custom_tokenizer(self, mock_create_backend, mock_get_fallback_handler):
        """Test MinerUHTML_Transformers initialization with custom tokenizer"""
        mock_backend = MagicMock()
        mock_create_backend.return_value = mock_backend
        mock_fallback_handler = MagicMock()
        mock_get_fallback_handler.return_value = mock_fallback_handler
        mock_tokenizer = MagicMock(spec=AutoTokenizer)

        mineru = MinerUHTML_Transformers(
            model_path='test_model_path',
            tokenizer=mock_tokenizer
        )

        # Verify tokenizer was passed correctly
        mock_create_backend.assert_called_once_with(
            model_path='test_model_path',
            max_context_window=32 * 1024,
            tokenizer=mock_tokenizer,
            model_init_kwargs={'device_map': 'auto', 'dtype': 'auto'},
            model_gen_kwargs=None
        )

        # Verify instance creation was successful
        assert mineru.llm == mock_backend

    @patch('mineru_html.api.get_fallback_handler')
    @patch('mineru_html.implementations.transformers_api.create_transformers_backend')
    def test_init_with_custom_model_init_kwargs(self, mock_create_backend, mock_get_fallback_handler):
        """Test MinerUHTML_Transformers initialization with custom model_init_kwargs"""
        mock_backend = MagicMock()
        mock_create_backend.return_value = mock_backend
        mock_fallback_handler = MagicMock()
        mock_get_fallback_handler.return_value = mock_fallback_handler

        custom_model_init_kwargs = {
            'device_map': 'cuda:0',
            'dtype': 'float16',
            'trust_remote_code': True
        }

        mineru = MinerUHTML_Transformers(
            model_path='test_model_path',
            model_init_kwargs=custom_model_init_kwargs
        )

        # Verify model_init_kwargs was passed correctly
        mock_create_backend.assert_called_once_with(
            model_path='test_model_path',
            max_context_window=32 * 1024,
            tokenizer=None,
            model_init_kwargs=custom_model_init_kwargs,
            model_gen_kwargs=None
        )

        # Verify instance creation was successful
        assert mineru.llm == mock_backend

    @patch('mineru_html.api.get_fallback_handler')
    @patch('mineru_html.implementations.transformers_api.create_transformers_backend')
    def test_init_with_custom_model_gen_kwargs(self, mock_create_backend, mock_get_fallback_handler):
        """Test MinerUHTML_Transformers initialization with custom model_gen_kwargs"""
        mock_backend = MagicMock()
        mock_create_backend.return_value = mock_backend
        mock_fallback_handler = MagicMock()
        mock_get_fallback_handler.return_value = mock_fallback_handler

        custom_model_gen_kwargs = {
            'top_k': 5,
            'top_p': 0.9,
            'temperature': 0.7,
            'max_new_tokens': 4096
        }

        mineru = MinerUHTML_Transformers(
            model_path='test_model_path',
            model_gen_kwargs=custom_model_gen_kwargs
        )

        # Verify model_gen_kwargs was passed correctly
        mock_create_backend.assert_called_once_with(
            model_path='test_model_path',
            max_context_window=32 * 1024,
            tokenizer=None,
            model_init_kwargs={'device_map': 'auto', 'dtype': 'auto'},
            model_gen_kwargs=custom_model_gen_kwargs
        )

        # Verify instance creation was successful
        assert mineru.llm == mock_backend

    @patch('mineru_html.api.get_fallback_handler')
    @patch('mineru_html.implementations.transformers_api.create_transformers_backend')
    def test_init_with_all_custom_params(self, mock_create_backend, mock_get_fallback_handler):
        """Test MinerUHTML_Transformers initialization with all custom parameters"""
        mock_backend = MagicMock()
        mock_create_backend.return_value = mock_backend
        mock_fallback_handler = MagicMock()
        mock_get_fallback_handler.return_value = mock_fallback_handler
        mock_tokenizer = MagicMock(spec=AutoTokenizer)

        custom_config = MinerUHTMLConfig(
            use_fall_back='bypass',
            early_load=False,
            prompt_version='v0'
        )

        custom_model_init_kwargs = {
            'device_map': 'cuda:0',
            'dtype': 'float16'
        }

        custom_model_gen_kwargs = {
            'top_k': 5,
            'temperature': 0.7
        }

        mineru = MinerUHTML_Transformers(
            model_path='test_model_path',
            config=custom_config,
            tokenizer=mock_tokenizer,
            model_init_kwargs=custom_model_init_kwargs,
            model_gen_kwargs=custom_model_gen_kwargs
        )

        # Verify all parameters were passed correctly
        mock_create_backend.assert_called_once_with(
            model_path='test_model_path',
            max_context_window=32 * 1024,
            tokenizer=mock_tokenizer,
            model_init_kwargs=custom_model_init_kwargs,
            model_gen_kwargs=custom_model_gen_kwargs
        )

        # Verify instance creation was successful
        assert mineru.llm == mock_backend
        assert mineru.config == custom_config

    @patch('mineru_html.api.get_fallback_handler')
    @patch('mineru_html.implementations.transformers_api.create_transformers_backend')
    def test_init_creates_backend_with_correct_max_context_window(self, mock_create_backend, mock_get_fallback_handler):
        """Test that create_transformers_backend is called with correct max_context_window"""
        mock_backend = MagicMock()
        mock_create_backend.return_value = mock_backend
        mock_fallback_handler = MagicMock()
        mock_get_fallback_handler.return_value = mock_fallback_handler

        MinerUHTML_Transformers(
            model_path='test_model_path'
        )

        # Verify max_context_window is 32 * 1024
        call_kwargs = mock_create_backend.call_args[1]
        assert call_kwargs['max_context_window'] == 32 * 1024
