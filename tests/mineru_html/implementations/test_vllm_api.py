# tests/mineru_html/implementations/test_vllm_api.py
from unittest.mock import MagicMock, patch

from mineru_html.api import MinerUHTMLConfig
from mineru_html.implementations.vllm_api import MinerUHTML


class TestMinerUHTML:
    """Test cases for MinerUHTML class (VLLM implementation)"""

    @patch('mineru_html.api.get_fallback_handler')
    @patch('mineru_html.implementations.vllm_api.create_vllm_backend')
    def test_init_with_default_config(self, mock_create_backend, mock_get_fallback_handler):
        """Test MinerUHTML initialization with default config"""
        mock_backend = MagicMock()
        mock_create_backend.return_value = mock_backend
        mock_fallback_handler = MagicMock()
        mock_get_fallback_handler.return_value = mock_fallback_handler

        mineru = MinerUHTML(
            model_path='test_model_path'
        )

        # Verify create_vllm_backend was called correctly
        mock_create_backend.assert_called_once_with(
            model_path='test_model_path',
            response_format='compact',
            max_context_window=32 * 1024,
            model_init_kwargs={
                'tensor_parallel_size': 1,
                'gpu_memory_utilization': 0.8,
            }
        )

        # Verify instance creation was successful
        assert mineru.llm == mock_backend
        assert isinstance(mineru.config, MinerUHTMLConfig)
        assert mineru.config.use_fall_back == 'trafilatura'
        assert mineru.config.early_load is True
        assert mineru.config.prompt_version == 'compact'

    @patch('mineru_html.api.get_fallback_handler')
    @patch('mineru_html.implementations.vllm_api.create_vllm_backend')
    def test_init_with_custom_config(self, mock_create_backend, mock_get_fallback_handler):
        """Test MinerUHTML initialization with custom config"""
        mock_backend = MagicMock()
        mock_create_backend.return_value = mock_backend
        mock_fallback_handler = MagicMock()
        mock_get_fallback_handler.return_value = mock_fallback_handler

        custom_config = MinerUHTMLConfig(
            use_fall_back='bypass',
            early_load=False,
            prompt_version='v0'
        )

        mineru = MinerUHTML(
            model_path='test_model_path',
            config=custom_config
        )

        # Verify create_vllm_backend was called correctly
        mock_create_backend.assert_called_once_with(
            model_path='test_model_path',
            response_format='v0',
            max_context_window=32 * 1024,
            model_init_kwargs={
                'tensor_parallel_size': 1,
                'gpu_memory_utilization': 0.8,
            }
        )

        # Verify custom config was used correctly
        assert mineru.llm == mock_backend
        assert mineru.config == custom_config
        assert mineru.config.use_fall_back == 'bypass'
        assert mineru.config.early_load is False
        assert mineru.config.prompt_version == 'v0'

    @patch('mineru_html.api.get_fallback_handler')
    @patch('mineru_html.implementations.vllm_api.create_vllm_backend')
    def test_init_creates_backend_with_correct_max_context_window(self, mock_create_backend, mock_get_fallback_handler):
        """Test that create_vllm_backend is called with correct max_context_window"""
        mock_backend = MagicMock()
        mock_create_backend.return_value = mock_backend
        mock_fallback_handler = MagicMock()
        mock_get_fallback_handler.return_value = mock_fallback_handler

        MinerUHTML(
            model_path='test_model_path'
        )

        # Verify max_context_window is 32 * 1024
        call_kwargs = mock_create_backend.call_args[1]
        assert call_kwargs['max_context_window'] == 32 * 1024
        assert call_kwargs['response_format'] == 'compact'

    @patch('mineru_html.api.get_fallback_handler')
    @patch('mineru_html.implementations.vllm_api.create_vllm_backend')
    def test_init_creates_backend_with_default_model_init_kwargs(self, mock_create_backend, mock_get_fallback_handler):
        """Test that create_vllm_backend is called with default model_init_kwargs"""
        mock_backend = MagicMock()
        mock_create_backend.return_value = mock_backend
        mock_fallback_handler = MagicMock()
        mock_get_fallback_handler.return_value = mock_fallback_handler

        MinerUHTML(
            model_path='test_model_path'
        )

        # Verify model_init_kwargs contains default values
        call_kwargs = mock_create_backend.call_args[1]
        model_init_kwargs = call_kwargs['model_init_kwargs']
        assert call_kwargs['response_format'] == 'compact'
        assert model_init_kwargs['tensor_parallel_size'] == 1
        assert model_init_kwargs['gpu_memory_utilization'] == 0.8
