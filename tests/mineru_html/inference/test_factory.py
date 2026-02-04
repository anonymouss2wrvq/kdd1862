import builtins
from unittest.mock import MagicMock, patch

import pytest

from mineru_html.inference.base_backend import InferenceBackend
from mineru_html.inference.factory import (create_openai_backend,
                                           create_transformers_backend,
                                           create_vllm_backend)


class TestCreateVLLMBackend:
    """Test cases for create_vllm_backend function"""

    @patch('mineru_html.inference.vllm_backend.VLLMInferenceBackend')
    def test_create_vllm_backend_with_defaults(self, mock_vllm_backend_class):
        """Test create_vllm_backend with default parameters"""
        mock_backend_instance = MagicMock()
        mock_vllm_backend_class.return_value = mock_backend_instance

        backend = create_vllm_backend(model_path='test_model', response_format='v0')

        assert backend == mock_backend_instance
        mock_vllm_backend_class.assert_called_once_with(
            model_path='test_model',
            response_format='v0',
            max_context_window=32 * 1024,
            model_init_kwargs={},
            model_gen_kwargs={}
        )

    @patch('mineru_html.inference.vllm_backend.VLLMInferenceBackend')
    def test_create_vllm_backend_with_custom_params(self, mock_vllm_backend_class):
        """Test create_vllm_backend with custom parameters"""
        mock_backend_instance = MagicMock()
        mock_vllm_backend_class.return_value = mock_backend_instance

        model_init_kwargs = {'tensor_parallel_size': 2}
        model_gen_kwargs = {'temperature': 0.5}

        backend = create_vllm_backend(
            model_path='test_model',
            response_format='compact',
            max_context_window=16 * 1024,
            model_init_kwargs=model_init_kwargs,
            model_gen_kwargs=model_gen_kwargs
        )

        assert backend == mock_backend_instance
        mock_vllm_backend_class.assert_called_once_with(
            model_path='test_model',
            response_format='compact',
            max_context_window=16 * 1024,
            model_init_kwargs=model_init_kwargs,
            model_gen_kwargs=model_gen_kwargs
        )

    @patch('mineru_html.inference.vllm_backend.VLLMInferenceBackend')
    def test_create_vllm_backend_with_none_kwargs(self, mock_vllm_backend_class):
        """Test create_vllm_backend with None kwargs (should be converted to empty dict)"""
        mock_backend_instance = MagicMock()
        mock_vllm_backend_class.return_value = mock_backend_instance

        backend = create_vllm_backend(
            model_path='test_model',
            response_format='compact',
            model_init_kwargs=None,
            model_gen_kwargs=None
        )

        assert backend == mock_backend_instance
        mock_vllm_backend_class.assert_called_once_with(
            model_path='test_model',
            response_format='compact',
            max_context_window=32 * 1024,
            model_init_kwargs={},
            model_gen_kwargs={}
        )

    @patch('mineru_html.inference.vllm_backend.VLLMInferenceBackend')
    def test_create_vllm_backend_returns_inference_backend(self, mock_vllm_backend_class):
        """Test that create_vllm_backend returns InferenceBackend instance"""
        mock_backend_instance = MagicMock(spec=InferenceBackend)
        mock_vllm_backend_class.return_value = mock_backend_instance

        backend = create_vllm_backend(model_path='test_model', response_format='v0')

        assert isinstance(backend, InferenceBackend)

    def test_create_vllm_backend_import_error(self):
        """Test create_vllm_backend raises ImportError when dependency missing"""
        original_import = builtins.__import__

        def import_side_effect(name, *args, **kwargs):
            if name == 'mineru_html.inference.vllm_backend':
                raise ImportError('missing vllm')
            return original_import(name, *args, **kwargs)

        with patch('builtins.__import__', side_effect=import_side_effect):
            with pytest.raises(ImportError, match='vllm'):
                create_vllm_backend(model_path='test_model', response_format='v0')


class TestCreateTransformersBackend:
    """Test cases for create_transformers_backend function"""

    @patch('transformers.AutoTokenizer')
    @patch('mineru_html.inference.transformers_backend.TransformersInferenceBackend')
    def test_create_transformers_backend_with_defaults(self, mock_transformers_backend_class, mock_tokenizer_class):
        """Test create_transformers_backend with default parameters"""
        mock_backend_instance = MagicMock()
        mock_transformers_backend_class.return_value = mock_backend_instance
        mock_tokenizer_instance = MagicMock()
        mock_tokenizer_class.from_pretrained.return_value = mock_tokenizer_instance

        backend = create_transformers_backend(model_path='test_model')

        assert backend == mock_backend_instance
        mock_tokenizer_class.from_pretrained.assert_called_once_with('test_model')
        mock_transformers_backend_class.assert_called_once_with(
            model_path='test_model',
            max_context_window=32 * 1024,
            tokenizer=mock_tokenizer_instance,
            model_init_kwargs={},
            model_gen_kwargs={}
        )

    @patch('mineru_html.inference.transformers_backend.TransformersInferenceBackend')
    def test_create_transformers_backend_with_custom_tokenizer(self, mock_transformers_backend_class):
        """Test create_transformers_backend with custom tokenizer"""
        mock_backend_instance = MagicMock()
        mock_transformers_backend_class.return_value = mock_backend_instance
        mock_tokenizer = MagicMock()

        backend = create_transformers_backend(
            model_path='test_model',
            tokenizer=mock_tokenizer
        )

        assert backend == mock_backend_instance
        mock_transformers_backend_class.assert_called_once_with(
            model_path='test_model',
            max_context_window=32 * 1024,
            tokenizer=mock_tokenizer,
            model_init_kwargs={},
            model_gen_kwargs={}
        )

    @patch('transformers.AutoTokenizer')
    @patch('mineru_html.inference.transformers_backend.TransformersInferenceBackend')
    def test_create_transformers_backend_with_custom_params(self, mock_transformers_backend_class, mock_tokenizer_class):
        """Test create_transformers_backend with custom parameters"""
        mock_backend_instance = MagicMock()
        mock_transformers_backend_class.return_value = mock_backend_instance
        mock_tokenizer_instance = MagicMock()
        mock_tokenizer_class.from_pretrained.return_value = mock_tokenizer_instance

        model_init_kwargs = {'device_map': 'cpu'}
        model_gen_kwargs = {'temperature': 0.5}

        backend = create_transformers_backend(
            model_path='test_model',
            max_context_window=16 * 1024,
            model_init_kwargs=model_init_kwargs,
            model_gen_kwargs=model_gen_kwargs
        )

        assert backend == mock_backend_instance
        mock_transformers_backend_class.assert_called_once_with(
            model_path='test_model',
            max_context_window=16 * 1024,
            tokenizer=mock_tokenizer_instance,
            model_init_kwargs=model_init_kwargs,
            model_gen_kwargs=model_gen_kwargs
        )

    @patch('transformers.AutoTokenizer')
    @patch('mineru_html.inference.transformers_backend.TransformersInferenceBackend')
    def test_create_transformers_backend_with_none_kwargs(self, mock_transformers_backend_class, mock_tokenizer_class):
        """Test create_transformers_backend with None kwargs"""
        mock_backend_instance = MagicMock()
        mock_transformers_backend_class.return_value = mock_backend_instance
        mock_tokenizer_instance = MagicMock()
        mock_tokenizer_class.from_pretrained.return_value = mock_tokenizer_instance

        backend = create_transformers_backend(
            model_path='test_model',
            model_init_kwargs=None,
            model_gen_kwargs=None
        )

        assert backend == mock_backend_instance
        mock_transformers_backend_class.assert_called_once_with(
            model_path='test_model',
            max_context_window=32 * 1024,
            tokenizer=mock_tokenizer_instance,
            model_init_kwargs={},
            model_gen_kwargs={}
        )

    @patch('mineru_html.inference.transformers_backend.TransformersInferenceBackend')
    def test_create_transformers_backend_returns_inference_backend(self, mock_transformers_backend_class):
        """Test that create_transformers_backend returns InferenceBackend instance"""
        mock_backend_instance = MagicMock(spec=InferenceBackend)
        mock_transformers_backend_class.return_value = mock_backend_instance
        mock_tokenizer = MagicMock()

        backend = create_transformers_backend(
            model_path='test_model',
            tokenizer=mock_tokenizer
        )

        assert isinstance(backend, InferenceBackend)

    def test_create_transformers_backend_import_error(self):
        """Test create_transformers_backend raises ImportError when dependency missing"""
        original_import = builtins.__import__

        def import_side_effect(name, *args, **kwargs):
            if name == 'mineru_html.inference.transformers_backend':
                raise ImportError('missing transformers')
            return original_import(name, *args, **kwargs)

        with patch('builtins.__import__', side_effect=import_side_effect):
            with pytest.raises(ImportError, match='transformers'):
                create_transformers_backend(model_path='test_model')


class TestCreateOpenAIBackend:
    """Test cases for create_openai_backend function"""

    @patch('mineru_html.inference.openai_backend.OpenaiAPIInferenceBackend')
    def test_create_openai_backend_with_defaults(self, mock_openai_backend_class):
        """Test create_openai_backend with default parameters"""
        mock_backend_instance = MagicMock()
        mock_openai_backend_class.return_value = mock_backend_instance

        backend = create_openai_backend(
            base_url='https://api.openai.com/v1',
            sk='test_key',
            model='gpt-4'
        )

        assert backend == mock_backend_instance
        mock_openai_backend_class.assert_called_once_with(
            base_url='https://api.openai.com/v1',
            sk='test_key',
            max_context_window=128 * 1024,
            model='gpt-4',
            retry_times=3
        )

    @patch('mineru_html.inference.openai_backend.OpenaiAPIInferenceBackend')
    def test_create_openai_backend_with_custom_params(self, mock_openai_backend_class):
        """Test create_openai_backend with custom parameters"""
        mock_backend_instance = MagicMock()
        mock_openai_backend_class.return_value = mock_backend_instance

        backend = create_openai_backend(
            base_url='https://api.custom.com/v1',
            sk='custom_key',
            model='gpt-3.5-turbo',
            max_context_window=64 * 1024,
            retry_times=5
        )

        assert backend == mock_backend_instance
        mock_openai_backend_class.assert_called_once_with(
            base_url='https://api.custom.com/v1',
            sk='custom_key',
            max_context_window=64 * 1024,
            model='gpt-3.5-turbo',
            retry_times=5
        )

    @patch('mineru_html.inference.openai_backend.OpenaiAPIInferenceBackend')
    def test_create_openai_backend_returns_inference_backend(self, mock_openai_backend_class):
        """Test that create_openai_backend returns InferenceBackend instance"""
        mock_backend_instance = MagicMock(spec=InferenceBackend)
        mock_openai_backend_class.return_value = mock_backend_instance

        backend = create_openai_backend(
            base_url='https://api.openai.com/v1',
            sk='test_key',
            model='gpt-4'
        )

        assert isinstance(backend, InferenceBackend)

    def test_create_openai_backend_import_error(self):
        """Test create_openai_backend raises ImportError when dependency missing"""
        original_import = builtins.__import__

        def import_side_effect(name, *args, **kwargs):
            if name == 'mineru_html.inference.openai_backend':
                raise ImportError('missing openai')
            return original_import(name, *args, **kwargs)

        with patch('builtins.__import__', side_effect=import_side_effect):
            with pytest.raises(ImportError, match='openai'):
                create_openai_backend(
                    base_url='https://api.openai.com/v1',
                    sk='test_key',
                    model='gpt-4'
                )
