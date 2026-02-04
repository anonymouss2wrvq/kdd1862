from unittest.mock import MagicMock

from mineru_html.base import MinerUHTMLGenerateInput, MinerUHTMLGenerateOutput
from mineru_html.constants import ITEM_ID_ATTR
from mineru_html.inference.base_backend import (InferenceBackend,
                                                ModelResponse, get_attribute)
from mineru_html.utils import build_dummy_response


class TestModelResponse:
    """Test cases for ModelResponse dataclass"""

    def test_model_response_with_all_fields(self):
        """Test ModelResponse with all fields"""
        response = ModelResponse(
            generated_text='Test response',
            generated_token_ids=[1, 2, 3],
            prompt='Test prompt',
            prompt_token_ids=[0, 1, 2]
        )

        assert response.generated_text == 'Test response'
        assert response.generated_token_ids == [1, 2, 3]
        assert response.prompt == 'Test prompt'
        assert response.prompt_token_ids == [0, 1, 2]

    def test_model_response_with_minimal_fields(self):
        """Test ModelResponse with only required field"""
        response = ModelResponse(generated_text='Test response')

        assert response.generated_text == 'Test response'
        assert response.generated_token_ids is None
        assert response.prompt is None
        assert response.prompt_token_ids is None

    def test_model_response_with_optional_fields(self):
        """Test ModelResponse with some optional fields"""
        response = ModelResponse(
            generated_text='Test response',
            generated_token_ids=[1, 2, 3]
        )

        assert response.generated_text == 'Test response'
        assert response.generated_token_ids == [1, 2, 3]
        assert response.prompt is None
        assert response.prompt_token_ids is None


class TestGetAttribute:
    """Test cases for get_attribute utility"""

    def test_get_attribute_existing(self):
        """Test get_attribute returns existing attribute"""
        class Dummy:
            def __init__(self):
                self.value = 123

        obj = Dummy()
        assert get_attribute(obj, 'value') == 123

    def test_get_attribute_missing(self):
        """Test get_attribute returns None for missing attribute"""
        obj = object()
        assert get_attribute(obj, 'missing') is None


class ConcreteInferenceBackend(InferenceBackend):
    """Concrete implementation of InferenceBackend for testing"""

    def __init__(self, max_context_window: int, tokenizer=None, response_format: str = 'compact'):
        super().__init__(max_context_window, response_format)
        self._tokenizer = tokenizer
        self._llm = None
        self.setup_llm_called = False
        self.generate_called = False
        self.generate_kwargs = None

    def setup_llm(self):
        self.setup_llm_called = True
        self._llm = MagicMock()

    def get_tokenizer(self):
        return self._tokenizer

    def generate(self, prompt_list: list[str], **kwargs) -> list[ModelResponse]:
        self.generate_called = True
        self.generate_kwargs = kwargs
        return [ModelResponse(generated_text=f'Response for {p}') for p in prompt_list]


class TestInferenceBackend:
    """Test cases for InferenceBackend abstract class"""

    def test_init(self):
        """Test InferenceBackend initialization"""
        backend = ConcreteInferenceBackend(max_context_window=1000, response_format='compact')
        assert backend.max_context_window == 1000

    def test_check_input_length_with_valid_input(self):
        """Test check_input_length with valid input"""
        mock_tokenizer = MagicMock()
        mock_tokenizer.encode.return_value = [1, 2, 3, 4, 5]  # 5 tokens, less than max

        backend = ConcreteInferenceBackend(max_context_window=1000, tokenizer=mock_tokenizer, response_format='compact')
        generate_input = MinerUHTMLGenerateInput(
            full_prompt=f'<div {ITEM_ID_ATTR}="1">Test</div>'
        )

        result = backend.check_input_length(generate_input)
        assert result[0] is True
        assert result[1] == [1]
        expected_prompt = generate_input.full_prompt + '\n\n' + build_dummy_response([1], 'compact')
        mock_tokenizer.encode.assert_called_once_with(expected_prompt)

    def test_check_input_length_with_invalid_input(self):
        """Test check_input_length with input exceeding max context window"""
        mock_tokenizer = MagicMock()
        # Create a token list longer than max_context_window
        mock_tokenizer.encode.return_value = list(range(2000))  # 2000 tokens

        backend = ConcreteInferenceBackend(max_context_window=1000, tokenizer=mock_tokenizer, response_format='compact')
        generate_input = MinerUHTMLGenerateInput(
            full_prompt=f'<div {ITEM_ID_ATTR}="1">Test</div>',
        )

        result = backend.check_input_length(generate_input)
        assert result[0] is False
        assert result[1] == [1]
        expected_prompt = generate_input.full_prompt + '\n\n' + build_dummy_response([1], 'compact')
        mock_tokenizer.encode.assert_called_once_with(expected_prompt)

    def test_check_input_length_with_no_item_ids(self):
        """Test check_input_length with prompt containing no item IDs"""
        mock_tokenizer = MagicMock()
        mock_tokenizer.encode.return_value = [1, 2, 3]

        backend = ConcreteInferenceBackend(max_context_window=1000, tokenizer=mock_tokenizer, response_format='v0')
        generate_input = MinerUHTMLGenerateInput(
            full_prompt='<div>No item IDs</div>',
        )

        result = backend.check_input_length(generate_input)
        assert result[0] is True
        assert result[1] == []
        expected_prompt = generate_input.full_prompt + '\n\n' + build_dummy_response([], 'v0')
        mock_tokenizer.encode.assert_called_once_with(expected_prompt)

    def test_check_input_length_with_multiple_item_ids(self):
        """Test check_input_length with multiple item IDs"""
        mock_tokenizer = MagicMock()
        mock_tokenizer.encode.return_value = [1, 2, 3, 4, 5]

        backend = ConcreteInferenceBackend(max_context_window=1000, tokenizer=mock_tokenizer, response_format='v0')
        generate_input = MinerUHTMLGenerateInput(
            full_prompt=f'<div {ITEM_ID_ATTR}="1">Test1</div><div {ITEM_ID_ATTR}="2">Test2</div>',
        )

        result = backend.check_input_length(generate_input)
        assert result[0] is True
        assert result[1] == [1, 2]
        expected_prompt = generate_input.full_prompt + '\n\n' + build_dummy_response([1, 2], 'v0')
        mock_tokenizer.encode.assert_called_once_with(expected_prompt)

    def test_process_with_valid_inputs(self):
        """Test process method with all valid inputs"""
        mock_tokenizer = MagicMock()
        mock_tokenizer.encode.return_value = [1, 2, 3]  # Short token list
        mock_tokenizer.apply_chat_template = None

        backend = ConcreteInferenceBackend(max_context_window=1000, tokenizer=mock_tokenizer, response_format='v0')
        generate_input_map = {
            1: MinerUHTMLGenerateInput(full_prompt='Prompt 1'),
            2: MinerUHTMLGenerateInput(full_prompt='Prompt 2'),
        }

        output_map, error_map = backend.process(generate_input_map)

        assert len(output_map) == 2
        assert len(error_map) == 0
        assert backend.setup_llm_called is True
        assert backend.generate_called is True
        assert backend.generate_kwargs == {'item_ids_list': [[], []]}
        assert 1 in output_map
        assert 2 in output_map
        assert isinstance(output_map[1], MinerUHTMLGenerateOutput)
        assert isinstance(output_map[2], MinerUHTMLGenerateOutput)

    def test_process_with_invalid_inputs(self):
        """Test process method with inputs exceeding max context window"""
        mock_tokenizer = MagicMock()
        mock_tokenizer.encode.return_value = list(range(2000))  # Too long
        mock_tokenizer.apply_chat_template = None

        backend = ConcreteInferenceBackend(max_context_window=1000, tokenizer=mock_tokenizer, response_format='compact')
        generate_input_map = {
            1: MinerUHTMLGenerateInput(full_prompt='Long prompt'),
            2: MinerUHTMLGenerateInput(full_prompt='Another long prompt'),
        }

        output_map, error_map = backend.process(generate_input_map)

        assert len(output_map) == 0
        assert len(error_map) == 2
        assert 1 in error_map
        assert 2 in error_map
        assert error_map[1].message == 'Input too long'
        assert error_map[1].case_id == 1
        assert error_map[2].message == 'Input too long'
        assert error_map[2].case_id == 2
        assert backend.generate_called is True
        assert backend.generate_kwargs == {'item_ids_list': []}

    def test_process_with_mixed_inputs(self):
        """Test process method with mix of valid and invalid inputs"""
        mock_tokenizer = MagicMock()
        mock_tokenizer.apply_chat_template = None

        def encode_side_effect(text):
            # Return long list for first prompt, short for second
            if 'Long' in text:
                return list(range(2000))
            return [1, 2, 3]

        mock_tokenizer.encode.side_effect = encode_side_effect

        backend = ConcreteInferenceBackend(max_context_window=1000, tokenizer=mock_tokenizer, response_format='compact')
        generate_input_map = {
            1: MinerUHTMLGenerateInput(full_prompt='Long prompt'),
            2: MinerUHTMLGenerateInput(full_prompt='Short prompt'),
        }

        output_map, error_map = backend.process(generate_input_map)

        assert len(output_map) == 1
        assert len(error_map) == 1
        assert 2 in output_map
        assert 1 in error_map
        assert error_map[1].message == 'Input too long'
        assert backend.generate_kwargs == {'item_ids_list': [[]]}

    def test_process_with_empty_input_map(self):
        """Test process method with empty input map"""
        mock_tokenizer = MagicMock()
        mock_tokenizer.apply_chat_template = None
        backend = ConcreteInferenceBackend(max_context_window=1000, tokenizer=mock_tokenizer, response_format='compact')

        output_map, error_map = backend.process({})

        assert len(output_map) == 0
        assert len(error_map) == 0

    def test_process_with_apply_chat_template(self):
        """Test process applies chat template when tokenizer supports it"""
        mock_tokenizer = MagicMock()
        mock_tokenizer.encode.return_value = [1, 2, 3]

        def apply_chat_template(msg, tokenize=False, enable_thinking=False):
            assert tokenize is False
            assert enable_thinking is False
            return f"<|im_start|>{msg[0]['role']}\n{msg[0]['content']}<|im_end|>\n"

        mock_tokenizer.apply_chat_template = MagicMock(side_effect=apply_chat_template)

        backend = ConcreteInferenceBackend(max_context_window=1000, tokenizer=mock_tokenizer, response_format='v0')
        generate_input_map = {
            'case_1': MinerUHTMLGenerateInput(full_prompt='Prompt 1'),
        }

        output_map, error_map = backend.process(generate_input_map)

        assert error_map == {}
        assert mock_tokenizer.apply_chat_template.call_count == 1
        assert generate_input_map['case_1'].full_prompt == '<|im_start|>user\nPrompt 1<|im_end|>\n'
        expected_prompt = '<|im_start|>user\nPrompt 1<|im_end|>\n' + '\n\n' + build_dummy_response([], 'v0')
        mock_tokenizer.encode.assert_called_once_with(expected_prompt)
        assert output_map['case_1'].response == 'Response for <|im_start|>user\nPrompt 1<|im_end|>\n'
