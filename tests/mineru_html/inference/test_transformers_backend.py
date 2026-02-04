from unittest.mock import MagicMock, patch

from mineru_html.inference.base_backend import ModelResponse
from mineru_html.inference.transformers_backend import \
    TransformersInferenceBackend


class TestTransformersInferenceBackend:
    """Test cases for TransformersInferenceBackend class"""

    @patch('mineru_html.inference.transformers_backend.pipeline')
    @patch('mineru_html.inference.transformers_backend.AutoModelForCausalLM')
    def test_init_with_defaults(self, mock_model_class, mock_pipeline):
        """Test TransformersInferenceBackend initialization with default parameters"""
        mock_tokenizer = MagicMock()
        mock_tokenizer.pad_token_id = None
        mock_tokenizer.eos_token_id = 2

        backend = TransformersInferenceBackend(
            model_path='test_model',
            max_context_window=1000,
            tokenizer=mock_tokenizer
        )

        assert backend.model_path == 'test_model'
        assert backend.max_context_window == 1000
        assert backend.device_map == 'auto'
        assert backend.dtype == 'auto'
        assert backend.tokenizer == mock_tokenizer
        assert backend._llm is None
        assert backend.gen_config['pad_token_id'] == 2  # Should use eos_token_id
        assert backend.gen_config['eos_token_id'] == 2

    @patch('mineru_html.inference.transformers_backend.pipeline')
    @patch('mineru_html.inference.transformers_backend.AutoModelForCausalLM')
    def test_init_with_custom_kwargs(self, mock_model_class, mock_pipeline):
        """Test TransformersInferenceBackend initialization with custom parameters"""
        mock_tokenizer = MagicMock()
        mock_tokenizer.pad_token_id = 1
        mock_tokenizer.eos_token_id = 2

        model_init_kwargs = {'device_map': 'cpu', 'dtype': 'float32', 'other_param': 'value'}
        model_gen_kwargs = {'top_k': 5, 'temperature': 0.5, 'other_gen_param': 'value'}

        backend = TransformersInferenceBackend(
            model_path='test_model',
            max_context_window=2000,
            tokenizer=mock_tokenizer,
            model_init_kwargs=model_init_kwargs,
            model_gen_kwargs=model_gen_kwargs
        )

        assert backend.max_context_window == 2000
        assert backend.device_map == 'cpu'
        assert backend.dtype == 'float32'
        assert backend.gen_config['other_gen_param'] == 'value'
        assert backend.gen_config['pad_token_id'] == 1  # Should use pad_token_id
        # Check that popped values are not in gen_config
        assert 'top_k' in backend.gen_config  # top_k is kept in gen_config
        assert 'temperature' in backend.gen_config  # temperature is kept in gen_config

    @patch('mineru_html.inference.transformers_backend.pipeline')
    @patch('mineru_html.inference.transformers_backend.AutoModelForCausalLM')
    def test_setup_llm(self, mock_model_class, mock_pipeline):
        """Test setup_llm method"""
        mock_tokenizer = MagicMock()
        mock_model_instance = MagicMock()
        mock_model_class.from_pretrained.return_value = mock_model_instance
        mock_pipeline_instance = MagicMock()
        mock_pipeline.return_value = mock_pipeline_instance

        backend = TransformersInferenceBackend(
            model_path='test_model',
            max_context_window=1000,
            tokenizer=mock_tokenizer
        )
        backend.setup_llm()

        assert backend._llm == mock_pipeline_instance
        mock_model_class.from_pretrained.assert_called_once_with(
            'test_model',
            trust_remote_code=True,
            device_map='auto',
            dtype='auto',
            **{}
        )
        mock_pipeline.assert_called_once_with(
            'text-generation',
            model=mock_model_instance,
            tokenizer=mock_tokenizer,
            device_map='auto'
        )

    @patch('mineru_html.inference.transformers_backend.pipeline')
    @patch('mineru_html.inference.transformers_backend.AutoModelForCausalLM')
    def test_setup_llm_idempotent(self, mock_model_class, mock_pipeline):
        """Test that setup_llm is idempotent"""
        mock_tokenizer = MagicMock()
        mock_model_instance = MagicMock()
        mock_model_class.from_pretrained.return_value = mock_model_instance
        mock_pipeline_instance = MagicMock()
        mock_pipeline.return_value = mock_pipeline_instance

        backend = TransformersInferenceBackend(
            model_path='test_model',
            max_context_window=1000,
            tokenizer=mock_tokenizer
        )
        backend.setup_llm()
        backend.setup_llm()  # Call again

        # Should only be called once
        assert mock_model_class.from_pretrained.call_count == 1
        assert mock_pipeline.call_count == 1

    @patch('mineru_html.inference.transformers_backend.pipeline')
    @patch('mineru_html.inference.transformers_backend.AutoModelForCausalLM')
    def test_get_tokenizer(self, mock_model_class, mock_pipeline):
        """Test get_tokenizer method"""
        mock_tokenizer = MagicMock()

        backend = TransformersInferenceBackend(
            model_path='test_model',
            max_context_window=1000,
            tokenizer=mock_tokenizer
        )
        tokenizer = backend.get_tokenizer()

        assert tokenizer == mock_tokenizer

    @patch('mineru_html.inference.transformers_backend.pipeline')
    @patch('mineru_html.inference.transformers_backend.AutoModelForCausalLM')
    def test_generate(self, mock_model_class, mock_pipeline):
        """Test generate method"""
        mock_tokenizer = MagicMock()
        mock_pipeline_instance = MagicMock()
        mock_pipeline.return_value = mock_pipeline_instance

        # Mock pipeline output
        mock_pipeline_instance.return_value = [
            [{'generated_text': 'Generated text 1'}],
            [{'generated_text': 'Generated text 2'}]
        ]

        backend = TransformersInferenceBackend(
            model_path='test_model',
            max_context_window=1000,
            tokenizer=mock_tokenizer
        )
        backend.setup_llm()

        prompt_list = ['Prompt 1', 'Prompt 2']
        results = backend.generate(prompt_list)

        assert len(results) == 2
        assert isinstance(results[0], ModelResponse)
        assert results[0].generated_text == 'Generated text 1'
        assert results[1].generated_text == 'Generated text 2'
        mock_pipeline_instance.assert_called_once()

    @patch('mineru_html.inference.transformers_backend.pipeline')
    @patch('mineru_html.inference.transformers_backend.AutoModelForCausalLM')
    def test_generate_with_single_prompt(self, mock_model_class, mock_pipeline):
        """Test generate method with single prompt"""
        mock_tokenizer = MagicMock()
        mock_pipeline_instance = MagicMock()
        mock_pipeline.return_value = mock_pipeline_instance

        mock_pipeline_instance.return_value = [
            [{'generated_text': 'Generated text'}]
        ]

        backend = TransformersInferenceBackend(
            model_path='test_model',
            max_context_window=1000,
            tokenizer=mock_tokenizer
        )
        backend.setup_llm()

        prompt_list = ['Single prompt']
        results = backend.generate(prompt_list)

        assert len(results) == 1
        assert results[0].generated_text == 'Generated text'
