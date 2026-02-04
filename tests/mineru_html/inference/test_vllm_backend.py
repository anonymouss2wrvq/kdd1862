from unittest.mock import MagicMock, patch

from mineru_html.inference.base_backend import ModelResponse
from mineru_html.inference.vllm_backend import VLLMInferenceBackend


class TestVLLMInferenceBackend:
    """Test cases for VLLMInferenceBackend class"""

    @patch('mineru_html.inference.vllm_backend.AutoTokenizer')
    @patch('mineru_html.inference.vllm_backend.LLM')
    @patch('mineru_html.inference.vllm_backend.SamplingParams')
    def test_init_with_defaults(self, mock_sampling_params, mock_llm_class, mock_tokenizer_class):
        """Test VLLMInferenceBackend initialization with default parameters"""
        backend = VLLMInferenceBackend(model_path='test_model', max_context_window=1000, response_format='compact')

        assert backend.model_path == 'test_model'
        assert backend.max_context_window == 1000
        assert backend.response_format == 'compact'
        assert backend.tensor_parallel_size == 1
        assert backend.gpu_memory_utilization == 0.8
        assert backend._llm is None
        assert backend._tokenizer is None
        assert backend.sample_paras == {
            'top_k': 1,
            'top_p': 0.95,
            'temperature': 0,
            'max_tokens': 8 * 1024,
        }

    @patch('mineru_html.inference.vllm_backend.AutoTokenizer')
    @patch('mineru_html.inference.vllm_backend.LLM')
    @patch('mineru_html.inference.vllm_backend.SamplingParams')
    def test_init_with_custom_kwargs(self, mock_sampling_params, mock_llm_class, mock_tokenizer_class):
        """Test VLLMInferenceBackend initialization with custom parameters"""
        model_init_kwargs = {'tensor_parallel_size': 2, 'gpu_memory_utilization': 0.9, 'other_param': 'value'}
        model_gen_kwargs = {'top_k': 5, 'temperature': 0.5, 'other_gen_param': 'value'}

        backend = VLLMInferenceBackend(
            model_path='test_model',
            max_context_window=2000,
            response_format='v0',
            model_init_kwargs=model_init_kwargs,
            model_gen_kwargs=model_gen_kwargs
        )

        assert backend.max_context_window == 2000
        assert backend.response_format == 'v0'
        assert backend.tensor_parallel_size == 2
        assert backend.gpu_memory_utilization == 0.9
        assert backend.gen_config == {'other_gen_param': 'value'}
        assert backend.sample_paras == {
            'top_k': 5,
            'top_p': 0.95,
            'temperature': 0.5,
            'max_tokens': 8 * 1024,
        }
        # Check that popped values are not in gen_config
        assert 'top_k' not in backend.gen_config
        assert 'temperature' not in backend.gen_config

    @patch('mineru_html.inference.vllm_backend.AutoTokenizer')
    @patch('mineru_html.inference.vllm_backend.LLM')
    @patch('mineru_html.inference.vllm_backend.SamplingParams')
    def test_setup_llm(self, mock_sampling_params, mock_llm_class, mock_tokenizer_class):
        """Test setup_llm method"""
        mock_llm_instance = MagicMock()
        mock_llm_class.return_value = mock_llm_instance
        mock_sampling_params_instance = MagicMock()
        mock_sampling_params.return_value = mock_sampling_params_instance

        backend = VLLMInferenceBackend(model_path='test_model', max_context_window=1000, response_format='v0')
        backend.setup_llm()

        assert backend._llm == mock_llm_instance
        mock_llm_class.assert_called_once_with(
            model='test_model',
            tensor_parallel_size=1,
            gpu_memory_utilization=0.8,
            enforce_eager=True,
            **{}
        )

    @patch('mineru_html.inference.vllm_backend.AutoTokenizer')
    @patch('mineru_html.inference.vllm_backend.LLM')
    @patch('mineru_html.inference.vllm_backend.SamplingParams')
    def test_setup_llm_idempotent(self, mock_sampling_params, mock_llm_class, mock_tokenizer_class):
        """Test that setup_llm is idempotent"""
        mock_llm_instance = MagicMock()
        mock_llm_class.return_value = mock_llm_instance
        mock_sampling_params_instance = MagicMock()
        mock_sampling_params.return_value = mock_sampling_params_instance

        backend = VLLMInferenceBackend(model_path='test_model', max_context_window=1000, response_format='v0')
        backend.setup_llm()
        backend.setup_llm()  # Call again

        # Should only be called once
        assert mock_llm_class.call_count == 1

    @patch('mineru_html.inference.vllm_backend.AutoTokenizer')
    @patch('mineru_html.inference.vllm_backend.LLM')
    @patch('mineru_html.inference.vllm_backend.SamplingParams')
    def test_get_tokenizer(self, mock_sampling_params, mock_llm_class, mock_tokenizer_class):
        """Test get_tokenizer method"""
        mock_tokenizer_instance = MagicMock()
        mock_tokenizer_class.from_pretrained.return_value = mock_tokenizer_instance
        mock_sampling_params_instance = MagicMock()
        mock_sampling_params.return_value = mock_sampling_params_instance

        backend = VLLMInferenceBackend(model_path='test_model', max_context_window=1000, response_format='compact')
        tokenizer = backend.get_tokenizer()

        assert tokenizer == mock_tokenizer_instance
        mock_tokenizer_class.from_pretrained.assert_called_once_with('test_model')

    @patch('mineru_html.inference.vllm_backend.AutoTokenizer')
    @patch('mineru_html.inference.vllm_backend.LLM')
    @patch('mineru_html.inference.vllm_backend.SamplingParams')
    def test_get_tokenizer_idempotent(self, mock_sampling_params, mock_llm_class, mock_tokenizer_class):
        """Test that get_tokenizer is idempotent"""
        mock_tokenizer_instance = MagicMock()
        mock_tokenizer_class.from_pretrained.return_value = mock_tokenizer_instance
        mock_sampling_params_instance = MagicMock()
        mock_sampling_params.return_value = mock_sampling_params_instance

        backend = VLLMInferenceBackend(model_path='test_model', max_context_window=1000, response_format='compact')
        tokenizer1 = backend.get_tokenizer()
        tokenizer2 = backend.get_tokenizer()

        assert tokenizer1 == tokenizer2
        assert mock_tokenizer_class.from_pretrained.call_count == 1

    @patch('mineru_html.inference.vllm_backend.AutoTokenizer')
    @patch('mineru_html.inference.vllm_backend.LLM')
    @patch('mineru_html.inference.vllm_backend.SamplingParams')
    @patch('mineru_html.inference.vllm_backend.StructuredOutputsParams')
    @patch('mineru_html.inference.vllm_backend.get_all_item_ids')
    def test_generate(self, mock_get_all_item_ids, mock_structured_outputs_params, mock_sampling_params, mock_llm_class, mock_tokenizer_class):
        """Test generate method"""
        mock_sampling_params_instance_1 = MagicMock()
        mock_sampling_params_instance_2 = MagicMock()
        mock_sampling_params.side_effect = [mock_sampling_params_instance_1, mock_sampling_params_instance_2]

        # Mock LLM output
        mock_output1 = MagicMock()
        mock_output1.prompt = 'Prompt 1'
        mock_output1.prompt_token_ids = [1, 2, 3]
        mock_output1.outputs = [MagicMock()]
        mock_output1.outputs[0].text = 'Generated text 1'
        mock_output1.outputs[0].token_ids = [4, 5, 6]

        mock_output2 = MagicMock()
        mock_output2.prompt = 'Prompt 2'
        mock_output2.prompt_token_ids = [7, 8, 9]
        mock_output2.outputs = [MagicMock()]
        mock_output2.outputs[0].text = 'Generated text 2'
        mock_output2.outputs[0].token_ids = [10, 11, 12]

        mock_llm_instance = MagicMock()
        mock_llm_instance.generate.return_value = [mock_output1, mock_output2]
        mock_llm_class.return_value = mock_llm_instance
        mock_get_all_item_ids.side_effect = [[1, 2], [3]]

        backend = VLLMInferenceBackend(model_path='test_model', max_context_window=1000, response_format='compact')
        backend.setup_llm()

        prompt_list = ['Prompt 1', 'Prompt 2']
        results = backend.generate(prompt_list)

        assert len(results) == 2
        assert isinstance(results[0], ModelResponse)
        assert results[0].generated_text == 'Generated text 1'
        assert results[0].prompt == 'Prompt 1'
        assert results[0].prompt_token_ids == [1, 2, 3]
        assert results[0].generated_token_ids == [4, 5, 6]
        assert results[1].generated_text == 'Generated text 2'
        mock_get_all_item_ids.assert_any_call('Prompt 1')
        mock_get_all_item_ids.assert_any_call('Prompt 2')
        mock_structured_outputs_params.assert_any_call(regex='1(main|other)2(main|other)')
        mock_structured_outputs_params.assert_any_call(regex='3(main|other)')
        assert mock_sampling_params.call_count == 2
        mock_llm_instance.generate.assert_called_once()
