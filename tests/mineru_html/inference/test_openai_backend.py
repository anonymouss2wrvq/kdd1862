from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from mineru_html.inference.base_backend import ModelResponse
from mineru_html.inference.openai_backend import (DummyTokenizer,
                                                  OpenaiAPIInferenceBackend)


class TestDummyTokenizer:
    """Test cases for DummyTokenizer class"""

    def test_init(self):
        """Test DummyTokenizer initialization"""
        tokenizer = DummyTokenizer()
        assert tokenizer.chars_per_token == 4

    def test_encode_short_string(self):
        """Test encode with short string"""
        tokenizer = DummyTokenizer()
        result = tokenizer.encode('test')
        assert result == [0, 0]  # len('test') // 4 + 1 = 1 + 1 = 2

    def test_encode_empty_string(self):
        """Test encode with empty string"""
        tokenizer = DummyTokenizer()
        result = tokenizer.encode('')
        assert result == [0]  # len('') // 4 + 1 = 0 + 1 = 1

    def test_encode_long_string(self):
        """Test encode with long string"""
        tokenizer = DummyTokenizer()
        result = tokenizer.encode('a' * 20)
        assert result == [0] * 6  # len('a' * 20) // 4 + 1 = 5 + 1 = 6


class TestOpenaiAPIInferenceBackend:
    """Test cases for OpenaiAPIInferenceBackend class"""

    @patch('mineru_html.inference.openai_backend.AsyncOpenAI')
    def test_init_with_defaults(self, mock_async_openai_class):
        """Test OpenaiAPIInferenceBackend initialization with default parameters"""
        mock_async_openai_instance = MagicMock()
        mock_async_openai_class.return_value = mock_async_openai_instance

        backend = OpenaiAPIInferenceBackend(
            base_url='https://api.openai.com/v1',
            sk='test_key',
            max_context_window=1000,
            model='gpt-4'
        )

        assert backend.base_url == 'https://api.openai.com/v1'
        assert backend.sk == 'test_key'
        assert backend.model == 'gpt-4'
        assert backend.max_context_window == 1000
        assert backend.retry_times == 3
        assert backend._tokenizer is None
        assert backend.async_sdk == mock_async_openai_instance
        mock_async_openai_class.assert_called_once_with(
            base_url='https://api.openai.com/v1',
            api_key='test_key'
        )

    @patch('mineru_html.inference.openai_backend.AsyncOpenAI')
    def test_init_with_custom_retry_times(self, mock_async_openai_class):
        """Test OpenaiAPIInferenceBackend initialization with custom retry_times"""
        mock_async_openai_instance = MagicMock()
        mock_async_openai_class.return_value = mock_async_openai_instance

        backend = OpenaiAPIInferenceBackend(
            base_url='https://api.openai.com/v1',
            sk='test_key',
            max_context_window=2000,
            model='gpt-3.5-turbo',
            retry_times=5
        )

        assert backend.retry_times == 5
        assert backend.max_context_window == 2000
        assert backend.model == 'gpt-3.5-turbo'

    @patch('mineru_html.inference.openai_backend.AsyncOpenAI')
    def test_build_pay_load(self, mock_async_openai_class):
        """Test build_pay_load method"""
        mock_async_openai_instance = MagicMock()
        mock_async_openai_class.return_value = mock_async_openai_instance

        backend = OpenaiAPIInferenceBackend(
            base_url='https://api.openai.com/v1',
            sk='test_key',
            max_context_window=1000,
            model='gpt-4'
        )

        payload = backend.build_pay_load('Test prompt')

        assert payload['model'] == 'gpt-4'
        assert payload['messages'] == [{'role': 'user', 'content': 'Test prompt'}]
        assert payload['temperature'] == 0
        assert payload['max_tokens'] == 8192

    @patch('mineru_html.inference.openai_backend.AsyncOpenAI')
    def test_setup_llm(self, mock_async_openai_class):
        """Test setup_llm method (should do nothing)"""
        mock_async_openai_instance = MagicMock()
        mock_async_openai_class.return_value = mock_async_openai_instance

        backend = OpenaiAPIInferenceBackend(
            base_url='https://api.openai.com/v1',
            sk='test_key',
            max_context_window=1000,
            model='gpt-4'
        )

        # Should not raise any exception
        backend.setup_llm()

    @patch('mineru_html.inference.openai_backend.AsyncOpenAI')
    def test_get_tokenizer(self, mock_async_openai_class):
        """Test get_tokenizer method"""
        mock_async_openai_instance = MagicMock()
        mock_async_openai_class.return_value = mock_async_openai_instance

        backend = OpenaiAPIInferenceBackend(
            base_url='https://api.openai.com/v1',
            sk='test_key',
            max_context_window=1000,
            model='gpt-4'
        )

        tokenizer = backend.get_tokenizer()

        assert isinstance(tokenizer, DummyTokenizer)
        assert backend._tokenizer == tokenizer

    @patch('mineru_html.inference.openai_backend.AsyncOpenAI')
    def test_get_tokenizer_idempotent(self, mock_async_openai_class):
        """Test that get_tokenizer is idempotent"""
        mock_async_openai_instance = MagicMock()
        mock_async_openai_class.return_value = mock_async_openai_instance

        backend = OpenaiAPIInferenceBackend(
            base_url='https://api.openai.com/v1',
            sk='test_key',
            max_context_window=1000,
            model='gpt-4'
        )

        tokenizer1 = backend.get_tokenizer()
        tokenizer2 = backend.get_tokenizer()

        assert tokenizer1 == tokenizer2

    @pytest.mark.asyncio
    @patch('mineru_html.inference.openai_backend.AsyncOpenAI')
    async def test_call_api_async(self, mock_async_openai_class):
        """Test call_api_async method"""
        mock_async_openai_instance = MagicMock()
        mock_async_openai_class.return_value = mock_async_openai_instance

        # Mock the chat completion response
        mock_response = MagicMock()
        mock_choice = MagicMock()
        mock_message = MagicMock()
        mock_message.content = 'Generated response text'
        mock_choice.message = mock_message
        mock_response.choices = [mock_choice]
        mock_async_openai_instance.chat.completions.create = AsyncMock(return_value=mock_response)

        backend = OpenaiAPIInferenceBackend(
            base_url='https://api.openai.com/v1',
            sk='test_key',
            max_context_window=1000,
            model='gpt-4'
        )

        result = await backend.call_api_async('Test prompt')

        assert isinstance(result, ModelResponse)
        assert result.generated_text == 'Generated response text'
        mock_async_openai_instance.chat.completions.create.assert_called_once()
        call_args = mock_async_openai_instance.chat.completions.create.call_args
        assert call_args[1]['model'] == 'gpt-4'
        assert call_args[1]['messages'] == [{'role': 'user', 'content': 'Test prompt'}]

    @pytest.mark.asyncio
    @patch('mineru_html.inference.openai_backend.AsyncOpenAI')
    async def test_call_api_async_with_retry_success(self, mock_async_openai_class):
        """Test call_api_async_with_retry with successful first attempt"""
        mock_async_openai_instance = MagicMock()
        mock_async_openai_class.return_value = mock_async_openai_instance

        mock_response = MagicMock()
        mock_choice = MagicMock()
        mock_message = MagicMock()
        mock_message.content = 'Generated response text'
        mock_choice.message = mock_message
        mock_response.choices = [mock_choice]
        mock_async_openai_instance.chat.completions.create = AsyncMock(return_value=mock_response)

        backend = OpenaiAPIInferenceBackend(
            base_url='https://api.openai.com/v1',
            sk='test_key',
            max_context_window=1000,
            model='gpt-4',
            retry_times=3
        )

        result = await backend.call_api_async_with_retry('Test prompt')

        assert isinstance(result, ModelResponse)
        assert result.generated_text == 'Generated response text'
        # Should only be called once since first attempt succeeds
        assert mock_async_openai_instance.chat.completions.create.call_count == 1

    @pytest.mark.asyncio
    @patch('mineru_html.inference.openai_backend.AsyncOpenAI')
    @patch('asyncio.sleep')
    async def test_call_api_async_with_retry_failure_then_success(self, mock_sleep, mock_async_openai_class):
        """Test call_api_async_with_retry with failure then success"""
        mock_async_openai_instance = MagicMock()
        mock_async_openai_class.return_value = mock_async_openai_instance

        mock_sleep.return_value = None

        # First call raises exception, second call succeeds
        mock_response = MagicMock()
        mock_choice = MagicMock()
        mock_message = MagicMock()
        mock_message.content = 'Generated response text'
        mock_choice.message = mock_message
        mock_response.choices = [mock_choice]

        mock_async_openai_instance.chat.completions.create = AsyncMock(
            side_effect=[Exception('API Error'), mock_response]
        )

        backend = OpenaiAPIInferenceBackend(
            base_url='https://api.openai.com/v1',
            sk='test_key',
            max_context_window=1000,
            model='gpt-4',
            retry_times=3
        )

        result = await backend.call_api_async_with_retry('Test prompt')

        assert isinstance(result, ModelResponse)
        assert result.generated_text == 'Generated response text'
        # Should be called twice (once fails, once succeeds)
        assert mock_async_openai_instance.chat.completions.create.call_count == 2
        # Should sleep once after first failure
        assert mock_sleep.call_count == 1

    @pytest.mark.asyncio
    @patch('mineru_html.inference.openai_backend.AsyncOpenAI')
    @patch('asyncio.sleep')
    async def test_call_api_async_with_retry_all_failures(self, mock_sleep, mock_async_openai_class):
        """Test call_api_async_with_retry with all attempts failing"""
        mock_async_openai_instance = MagicMock()
        mock_async_openai_class.return_value = mock_async_openai_instance

        mock_sleep.return_value = None
        mock_async_openai_instance.chat.completions.create = AsyncMock(
            side_effect=Exception('API Error')
        )

        backend = OpenaiAPIInferenceBackend(
            base_url='https://api.openai.com/v1',
            sk='test_key',
            max_context_window=1000,
            model='gpt-4',
            retry_times=3
        )

        result = await backend.call_api_async_with_retry('Test prompt')

        assert isinstance(result, ModelResponse)
        assert result.generated_text == ''  # Should return empty response after all retries fail
        # Should be called 3 times (retry_times)
        assert mock_async_openai_instance.chat.completions.create.call_count == 3
        # Should sleep 3 times (after each failure)
        assert mock_sleep.call_count == 3

    @pytest.mark.asyncio
    @patch('mineru_html.inference.openai_backend.AsyncOpenAI')
    async def test_process_async(self, mock_async_openai_class):
        """Test process_async method"""
        mock_async_openai_instance = MagicMock()
        mock_async_openai_class.return_value = mock_async_openai_instance

        # Mock responses for multiple prompts
        mock_response1 = MagicMock()
        mock_choice1 = MagicMock()
        mock_message1 = MagicMock()
        mock_message1.content = 'Response 1'
        mock_choice1.message = mock_message1
        mock_response1.choices = [mock_choice1]

        mock_response2 = MagicMock()
        mock_choice2 = MagicMock()
        mock_message2 = MagicMock()
        mock_message2.content = 'Response 2'
        mock_choice2.message = mock_message2
        mock_response2.choices = [mock_choice2]

        mock_async_openai_instance.chat.completions.create = AsyncMock(
            side_effect=[mock_response1, mock_response2]
        )

        backend = OpenaiAPIInferenceBackend(
            base_url='https://api.openai.com/v1',
            sk='test_key',
            max_context_window=1000,
            model='gpt-4',
            retry_times=1  # No retries for simplicity
        )

        prompt_list = ['Prompt 1', 'Prompt 2']
        results = await backend.process_async(prompt_list)

        assert len(results) == 2
        assert isinstance(results[0], ModelResponse)
        assert results[0].generated_text == 'Response 1'
        assert isinstance(results[1], ModelResponse)
        assert results[1].generated_text == 'Response 2'

    @patch('mineru_html.inference.openai_backend.AsyncOpenAI')
    @patch('asyncio.run')
    @patch('asyncio.get_event_loop')
    def test_generate_with_no_event_loop(self, mock_get_event_loop, mock_asyncio_run, mock_async_openai_class):
        """Test generate method when no event loop exists (RuntimeError)"""
        mock_async_openai_instance = MagicMock()
        mock_async_openai_class.return_value = mock_async_openai_instance

        mock_response = MagicMock()
        mock_choice = MagicMock()
        mock_message = MagicMock()
        mock_message.content = 'Generated response text'
        mock_choice.message = mock_message
        mock_response.choices = [mock_choice]
        mock_async_openai_instance.chat.completions.create = AsyncMock(return_value=mock_response)

        # Mock get_event_loop to raise RuntimeError (no event loop)
        mock_get_event_loop.side_effect = RuntimeError('No event loop')
        mock_asyncio_run.return_value = [ModelResponse(generated_text='Generated response text')]

        backend = OpenaiAPIInferenceBackend(
            base_url='https://api.openai.com/v1',
            sk='test_key',
            max_context_window=1000,
            model='gpt-4',
            retry_times=1
        )

        prompt_list = ['Test prompt']
        results = backend.generate(prompt_list)

        assert len(results) == 1
        assert isinstance(results[0], ModelResponse)
        assert results[0].generated_text == 'Generated response text'
        # Should use asyncio.run when no event loop exists
        mock_asyncio_run.assert_called_once()

    @patch('mineru_html.inference.openai_backend.AsyncOpenAI')
    @patch('mineru_html.inference.openai_backend.nest_asyncio')
    @patch('asyncio.get_event_loop')
    def test_generate_with_running_event_loop(self, mock_get_event_loop, mock_nest_asyncio, mock_async_openai_class):
        """Test generate method when event loop is already running"""
        mock_async_openai_instance = MagicMock()
        mock_async_openai_class.return_value = mock_async_openai_instance

        mock_response = MagicMock()
        mock_choice = MagicMock()
        mock_message = MagicMock()
        mock_message.content = 'Generated response text'
        mock_choice.message = mock_message
        mock_response.choices = [mock_choice]
        mock_async_openai_instance.chat.completions.create = AsyncMock(return_value=mock_response)

        # Mock a running event loop
        mock_loop = MagicMock()
        mock_loop.is_running.return_value = True
        mock_loop.run_until_complete = MagicMock(return_value=[ModelResponse(generated_text='Generated response text')])
        mock_get_event_loop.return_value = mock_loop

        backend = OpenaiAPIInferenceBackend(
            base_url='https://api.openai.com/v1',
            sk='test_key',
            max_context_window=1000,
            model='gpt-4',
            retry_times=1
        )

        prompt_list = ['Test prompt']
        results = backend.generate(prompt_list)

        assert len(results) == 1
        assert isinstance(results[0], ModelResponse)
        assert results[0].generated_text == 'Generated response text'
        # Should apply nest_asyncio when loop is running
        mock_nest_asyncio.apply.assert_called_once()
        # Should use run_until_complete when loop is running
        mock_loop.run_until_complete.assert_called_once()
