import pytest

from mineru_html.exceptions import (MinerUHTMLConfigError,
                                    MinerUHTMLDetectNoMainError,
                                    MinerUHTMLEnvError, MinerUHTMLError,
                                    MinerUHTMLFallbackError,
                                    MinerUHTMLInputTooLongError,
                                    MinerUHTMLLoadModelError,
                                    MinerUHTMLLogitsError,
                                    MinerUHTMLPostprocessError,
                                    MinerUHTMLPreprocessError,
                                    MinerUHTMLPromptError,
                                    MinerUHTMLResponseParseError,
                                    MinerUHTMLTypeError)


class TestMinerUHTMLError:
    """Test cases for MinerUHTMLError base class"""

    def test_init_with_message_only(self):
        """Test initialization with message only"""
        error = MinerUHTMLError('Test error message')
        assert error.message == 'Test error message'
        assert error.case_id is None
        assert str(error) == 'MinerUHTMLError(message=Test error message, case_id=None)'

    def test_init_with_message_and_case_id(self):
        """Test initialization with message and case_id"""
        error = MinerUHTMLError('Test error message', case_id='test_case_001')
        assert error.message == 'Test error message'
        assert error.case_id == 'test_case_001'
        assert str(error) == 'MinerUHTMLError(message=Test error message, case_id=test_case_001)'

    def test_set_case_id(self):
        """Test set_case_id method"""
        error = MinerUHTMLError('Test error message')
        assert error.case_id is None

        error.set_case_id('test_case_002')
        assert error.case_id == 'test_case_002'

        error.set_case_id(None)
        assert error.case_id is None

    def test_set_case_id_multiple_times(self):
        """Test setting case_id multiple times"""
        error = MinerUHTMLError('Test error message', case_id='initial_id')
        assert error.case_id == 'initial_id'

        error.set_case_id('updated_id')
        assert error.case_id == 'updated_id'

        error.set_case_id('final_id')
        assert error.case_id == 'final_id'

    def test_str_representation(self):
        """Test string representation"""
        error = MinerUHTMLError('Test error')
        assert 'MinerUHTMLError' in str(error)
        assert 'Test error' in str(error)
        assert 'case_id=None' in str(error)

    def test_str_representation_with_case_id(self):
        """Test string representation with case_id"""
        error = MinerUHTMLError('Test error', case_id='test_001')
        assert 'MinerUHTMLError' in str(error)
        assert 'Test error' in str(error)
        assert 'case_id=test_001' in str(error)

    def test_inheritance_from_exception(self):
        """Test that MinerUHTMLError inherits from Exception"""
        error = MinerUHTMLError('Test error')
        assert isinstance(error, Exception)

    def test_empty_message(self):
        """Test with empty message"""
        error = MinerUHTMLError('')
        assert error.message == ''
        assert str(error) == 'MinerUHTMLError(message=, case_id=None)'

    def test_long_message(self):
        """Test with long message"""
        long_message = 'A' * 1000
        error = MinerUHTMLError(long_message)
        assert error.message == long_message
        assert len(error.message) == 1000


class TestMinerUHTMLResponseParseError:
    """Test cases for MinerUHTMLResponseParseError"""

    def test_inheritance(self):
        """Test that it inherits from MinerUHTMLError"""
        error = MinerUHTMLResponseParseError('Parse error')
        assert isinstance(error, MinerUHTMLError)
        assert isinstance(error, Exception)

    def test_init_with_message(self):
        """Test initialization"""
        error = MinerUHTMLResponseParseError('Failed to parse JSON')
        assert error.message == 'Failed to parse JSON'
        assert error.case_id is None

    def test_init_with_case_id(self):
        """Test initialization with case_id"""
        error = MinerUHTMLResponseParseError('Parse error', case_id='case_001')
        assert error.case_id == 'case_001'

    def test_str_representation(self):
        """Test string representation"""
        error = MinerUHTMLResponseParseError('Parse error')
        assert 'MinerUHTMLResponseParseError' in str(error)
        assert 'Parse error' in str(error)


class TestMinerUHTMLLoadModelError:
    """Test cases for MinerUHTMLLoadModelError"""

    def test_inheritance(self):
        """Test that it inherits from MinerUHTMLError"""
        error = MinerUHTMLLoadModelError('Model load error')
        assert isinstance(error, MinerUHTMLError)

    def test_init_with_message(self):
        """Test initialization"""
        error = MinerUHTMLLoadModelError('Failed to load model')
        assert error.message == 'Failed to load model'


class TestMinerUHTMLEnvError:
    """Test cases for MinerUHTMLEnvError"""

    def test_inheritance(self):
        """Test that it inherits from MinerUHTMLError"""
        error = MinerUHTMLEnvError('Environment error')
        assert isinstance(error, MinerUHTMLError)

    def test_init_with_message(self):
        """Test initialization"""
        error = MinerUHTMLEnvError('Missing environment variable')
        assert error.message == 'Missing environment variable'


class TestMinerUHTMLConfigError:
    """Test cases for MinerUHTMLConfigError"""

    def test_inheritance(self):
        """Test that it inherits from MinerUHTMLError"""
        error = MinerUHTMLConfigError('Config error')
        assert isinstance(error, MinerUHTMLError)

    def test_init_with_message(self):
        """Test initialization"""
        error = MinerUHTMLConfigError('Invalid configuration')
        assert error.message == 'Invalid configuration'


class TestMinerUHTMLPreprocessError:
    """Test cases for MinerUHTMLPreprocessError"""

    def test_inheritance(self):
        """Test that it inherits from MinerUHTMLError"""
        error = MinerUHTMLPreprocessError('Preprocess error')
        assert isinstance(error, MinerUHTMLError)

    def test_init_with_message(self):
        """Test initialization"""
        error = MinerUHTMLPreprocessError('Preprocessing failed')
        assert error.message == 'Preprocessing failed'


class TestMinerUHTMLInputTooLongError:
    """Test cases for MinerUHTMLInputTooLongError"""

    def test_inheritance(self):
        """Test that it inherits from MinerUHTMLError"""
        error = MinerUHTMLInputTooLongError('Input too long')
        assert isinstance(error, MinerUHTMLError)

    def test_init_with_message(self):
        """Test initialization"""
        error = MinerUHTMLInputTooLongError('Input exceeds maximum length')
        assert error.message == 'Input exceeds maximum length'


class TestMinerUHTMLPostprocessError:
    """Test cases for MinerUHTMLPostprocessError"""

    def test_inheritance(self):
        """Test that it inherits from MinerUHTMLError"""
        error = MinerUHTMLPostprocessError('Postprocess error')
        assert isinstance(error, MinerUHTMLError)

    def test_init_with_message(self):
        """Test initialization"""
        error = MinerUHTMLPostprocessError('Postprocessing failed')
        assert error.message == 'Postprocessing failed'


class TestMinerUHTMLDetectNoMainError:
    """Test cases for MinerUHTMLDetectNoMainError"""

    def test_inheritance(self):
        """Test that it inherits from MinerUHTMLError"""
        error = MinerUHTMLDetectNoMainError('No main detected')
        assert isinstance(error, MinerUHTMLError)

    def test_init_with_message(self):
        """Test initialization"""
        error = MinerUHTMLDetectNoMainError('No main content found')
        assert error.message == 'No main content found'


class TestMinerUHTMLTypeError:
    """Test cases for MinerUHTMLTypeError"""

    def test_inheritance(self):
        """Test that it inherits from MinerUHTMLError"""
        error = MinerUHTMLTypeError('Type error')
        assert isinstance(error, MinerUHTMLError)

    def test_init_with_message(self):
        """Test initialization"""
        error = MinerUHTMLTypeError('Unsupported type')
        assert error.message == 'Unsupported type'


class TestMinerUHTMLLogitsError:
    """Test cases for MinerUHTMLLogitsError"""

    def test_inheritance(self):
        """Test that it inherits from MinerUHTMLError"""
        error = MinerUHTMLLogitsError('Logits error')
        assert isinstance(error, MinerUHTMLError)

    def test_init_with_message(self):
        """Test initialization"""
        error = MinerUHTMLLogitsError('Logits processing failed')
        assert error.message == 'Logits processing failed'


class TestMinerUHTMLPromptError:
    """Test cases for MinerUHTMLPromptError"""

    def test_inheritance(self):
        """Test that it inherits from MinerUHTMLError"""
        error = MinerUHTMLPromptError('Prompt error')
        assert isinstance(error, MinerUHTMLError)

    def test_init_with_message(self):
        """Test initialization"""
        error = MinerUHTMLPromptError('Prompt generation failed')
        assert error.message == 'Prompt generation failed'


class TestMinerUHTMLFallbackError:
    """Test cases for MinerUHTMLFallbackError"""

    def test_inheritance(self):
        """Test that it inherits from MinerUHTMLError"""
        error = MinerUHTMLFallbackError('Fallback error')
        assert isinstance(error, MinerUHTMLError)

    def test_init_with_message(self):
        """Test initialization"""
        error = MinerUHTMLFallbackError('Fallback handler failed')
        assert error.message == 'Fallback handler failed'


class TestAllExceptions:
    """Test cases for all exception classes together"""

    def test_all_exceptions_inherit_from_base(self):
        """Test that all exceptions inherit from MinerUHTMLError"""
        exception_classes = [
            MinerUHTMLResponseParseError,
            MinerUHTMLLoadModelError,
            MinerUHTMLEnvError,
            MinerUHTMLConfigError,
            MinerUHTMLPreprocessError,
            MinerUHTMLInputTooLongError,
            MinerUHTMLPostprocessError,
            MinerUHTMLDetectNoMainError,
            MinerUHTMLTypeError,
            MinerUHTMLLogitsError,
            MinerUHTMLPromptError,
            MinerUHTMLFallbackError,
        ]

        for exc_class in exception_classes:
            error = exc_class('Test error')
            assert isinstance(error, MinerUHTMLError)
            assert isinstance(error, Exception)

    def test_all_exceptions_support_case_id(self):
        """Test that all exceptions support case_id"""
        exception_classes = [
            MinerUHTMLResponseParseError,
            MinerUHTMLLoadModelError,
            MinerUHTMLEnvError,
            MinerUHTMLConfigError,
            MinerUHTMLPreprocessError,
            MinerUHTMLInputTooLongError,
            MinerUHTMLPostprocessError,
            MinerUHTMLDetectNoMainError,
            MinerUHTMLTypeError,
            MinerUHTMLLogitsError,
            MinerUHTMLPromptError,
            MinerUHTMLFallbackError,
        ]

        for exc_class in exception_classes:
            error = exc_class('Test error', case_id='test_id')
            assert error.case_id == 'test_id'
            error.set_case_id('updated_id')
            assert error.case_id == 'updated_id'

    def test_all_exceptions_have_str_representation(self):
        """Test that all exceptions have proper string representation"""
        exception_classes = [
            MinerUHTMLResponseParseError,
            MinerUHTMLLoadModelError,
            MinerUHTMLEnvError,
            MinerUHTMLConfigError,
            MinerUHTMLPreprocessError,
            MinerUHTMLInputTooLongError,
            MinerUHTMLPostprocessError,
            MinerUHTMLDetectNoMainError,
            MinerUHTMLTypeError,
            MinerUHTMLLogitsError,
            MinerUHTMLPromptError,
            MinerUHTMLFallbackError,
        ]

        for exc_class in exception_classes:
            error = exc_class('Test error', case_id='test_id')
            str_repr = str(error)
            assert exc_class.__name__ in str_repr
            assert 'Test error' in str_repr
            assert 'test_id' in str_repr

    def test_exception_raising_and_catching(self):
        """Test that exceptions can be raised and caught"""
        with pytest.raises(MinerUHTMLResponseParseError) as exc_info:
            raise MinerUHTMLResponseParseError('Parse error', case_id='test_001')

        assert exc_info.value.message == 'Parse error'
        assert exc_info.value.case_id == 'test_001'

    def test_exception_catching_by_base_class(self):
        """Test that exceptions can be caught by base class"""
        with pytest.raises(MinerUHTMLError):
            raise MinerUHTMLResponseParseError('Parse error')

        with pytest.raises(MinerUHTMLError):
            raise MinerUHTMLTypeError('Type error')

        with pytest.raises(MinerUHTMLError):
            raise MinerUHTMLPromptError('Prompt error')

    def test_exception_chaining(self):
        """Test exception chaining with from clause"""
        original_error = ValueError('Original error')
        try:
            raise MinerUHTMLResponseParseError('Parse error') from original_error
        except MinerUHTMLResponseParseError as e:
            assert e.__cause__ == original_error
            assert isinstance(e.__cause__, ValueError)
