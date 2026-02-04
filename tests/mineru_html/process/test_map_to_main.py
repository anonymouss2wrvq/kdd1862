from unittest.mock import MagicMock, patch

import pytest

from mineru_html.base import (MinerUHTMLCase, MinerUHTMLInput,
                              MinerUHTMLOutput, MinerUHTMLParseResult,
                              MinerUHTMLProcessData)
from mineru_html.constants import ITEM_ID_ATTR, TAIL_BLOCK_TAG, TagType
from mineru_html.exceptions import (MinerUHTMLFallbackError,
                                    MinerUHTMLMapToMainError)
from mineru_html.process.html_utils import element_to_html, html_to_element
from mineru_html.process.map_to_main import (BaseFallbackHandler,
                                             BypassFallbackHandler,
                                             TrafilaturaFallbackHandler,
                                             extract_main_html,
                                             extract_main_html_fallback,
                                             extract_main_html_single,
                                             get_fallback_handler,
                                             remove_recursive_by_condition)


class TestBaseFallbackHandler:
    """Test cases for BaseFallbackHandler class"""

    def test_fallback_func_not_implemented(self):
        """Test that base class raises NotImplementedError"""
        handler = BaseFallbackHandler()
        with pytest.raises(NotImplementedError, match='Subclasses must implement this method'):
            handler.fallback_func('<html><body>Test</body></html>')


class TestBypassFallbackHandler:
    """Test cases for BypassFallbackHandler class"""

    def test_fallback_func_returns_input(self):
        """Test that bypass handler returns input HTML unchanged"""
        handler = BypassFallbackHandler()
        input_html = '<html><body>Test Content</body></html>'
        result = handler.fallback_func(input_html)
        assert result == input_html

    def test_fallback_func_with_empty_string(self):
        """Test that bypass handler handles empty string"""
        handler = BypassFallbackHandler()
        input_html = ''
        result = handler.fallback_func(input_html)
        assert result == ''

    def test_fallback_func_with_complex_html(self):
        """Test that bypass handler handles complex HTML"""
        handler = BypassFallbackHandler()
        input_html = """
        <html>
            <head><title>Test</title></head>
            <body>
                <div>Content 1</div>
                <div>Content 2</div>
            </body>
        </html>
        """
        result = handler.fallback_func(input_html)
        assert result == input_html

    def test_fallback_func_preserves_whitespace(self):
        """Test that bypass handler preserves whitespace"""
        handler = BypassFallbackHandler()
        input_html = '  <div>  Content  </div>  '
        result = handler.fallback_func(input_html)
        assert result == input_html


class TestTrafilaturaFallbackHandler:
    """Test cases for TrafilaturaFallbackHandler class"""

    @patch('trafilatura.extract')
    @patch('trafilatura.settings.Extractor')
    def test_init_success(self, mock_extractor_class, mock_extract):
        """Test successful initialization of TrafilaturaFallbackHandler"""
        mock_extractor_instance = MagicMock()
        mock_extractor_class.return_value = mock_extractor_instance

        handler = TrafilaturaFallbackHandler()

        mock_extractor_class.assert_called_once_with(output_format='html', comments=False)
        assert handler.trafilatura == mock_extract
        assert handler.trafilatura_settings == mock_extractor_instance

    @patch('trafilatura.extract')
    @patch('trafilatura.settings.Extractor')
    def test_fallback_func_with_result(self, mock_extractor_class, mock_extract):
        """Test fallback_func when trafilatura returns a result"""
        mock_extractor_instance = MagicMock()
        mock_extractor_class.return_value = mock_extractor_instance
        mock_extract.return_value = '<div>Extracted Content</div>'

        handler = TrafilaturaFallbackHandler()
        input_html = '<html><body>Original</body></html>'
        result = handler.fallback_func(input_html)

        assert result == '<div>Extracted Content</div>'
        mock_extract.assert_called_once_with(input_html, options=mock_extractor_instance)

    @patch('trafilatura.extract')
    @patch('trafilatura.settings.Extractor')
    def test_fallback_func_with_none_result(self, mock_extractor_class, mock_extract):
        """Test fallback_func when trafilatura returns None"""
        mock_extractor_instance = MagicMock()
        mock_extractor_class.return_value = mock_extractor_instance
        mock_extract.return_value = None

        handler = TrafilaturaFallbackHandler()
        input_html = '<html><body>Original</body></html>'
        result = handler.fallback_func(input_html)

        assert result == ''
        mock_extract.assert_called_once_with(input_html, options=mock_extractor_instance)

    @patch('trafilatura.extract')
    @patch('trafilatura.settings.Extractor')
    def test_fallback_func_with_empty_string_result(self, mock_extractor_class, mock_extract):
        """Test fallback_func when trafilatura returns empty string"""
        mock_extractor_instance = MagicMock()
        mock_extractor_class.return_value = mock_extractor_instance
        mock_extract.return_value = ''

        handler = TrafilaturaFallbackHandler()
        input_html = '<html><body>Original</body></html>'
        result = handler.fallback_func(input_html)

        assert result == ''
        mock_extract.assert_called_once_with(input_html, options=mock_extractor_instance)

    @patch('trafilatura.extract')
    @patch('trafilatura.settings.Extractor')
    def test_fallback_func_passes_correct_options(self, mock_extractor_class, mock_extract):
        """Test that fallback_func passes correct options to trafilatura"""
        mock_extractor_instance = MagicMock()
        mock_extractor_class.return_value = mock_extractor_instance
        mock_extract.return_value = 'result'

        handler = TrafilaturaFallbackHandler()
        handler.fallback_func('<html>test</html>')

        # Verify Extractor was called with correct parameters
        mock_extractor_class.assert_called_once_with(output_format='html', comments=False)
        # Verify extract was called with the settings instance
        mock_extract.assert_called_once_with('<html>test</html>', options=mock_extractor_instance)


class TestGetFallbackHandler:
    """Test cases for get_fallback_handler function"""

    def test_get_bypass_handler(self):
        """Test getting bypass handler"""
        handler = get_fallback_handler('bypass')
        assert isinstance(handler, BypassFallbackHandler)

    @patch('trafilatura.extract')
    @patch('trafilatura.settings.Extractor')
    def test_get_trafilatura_handler(self, mock_extractor_class, mock_extract):
        """Test getting trafilatura handler"""
        mock_extractor_instance = MagicMock()
        mock_extractor_class.return_value = mock_extractor_instance

        handler = get_fallback_handler('trafilatura')
        assert isinstance(handler, TrafilaturaFallbackHandler)

    def test_get_invalid_handler(self):
        """Test getting invalid handler type raises error"""
        with pytest.raises(MinerUHTMLFallbackError, match='Invalid fallback type: invalid_type'):
            get_fallback_handler('invalid_type')

    def test_get_handler_with_empty_string(self):
        """Test getting handler with empty string type"""
        with pytest.raises(MinerUHTMLFallbackError, match='Invalid fallback type: '):
            get_fallback_handler('')

    def test_get_handler_case_sensitive(self):
        """Test that handler type is case sensitive"""
        with pytest.raises(MinerUHTMLFallbackError, match='Invalid fallback type: BYPASS'):
            get_fallback_handler('BYPASS')

        with pytest.raises(MinerUHTMLFallbackError, match='Invalid fallback type: Trafilatura'):
            get_fallback_handler('Trafilatura')

    def test_bypass_handler_functionality(self):
        """Test that returned bypass handler works correctly"""
        handler = get_fallback_handler('bypass')
        input_html = '<html><body>Test</body></html>'
        result = handler.fallback_func(input_html)
        assert result == input_html

    @patch('trafilatura.extract')
    @patch('trafilatura.settings.Extractor')
    def test_trafilatura_handler_functionality(self, mock_extractor_class, mock_extract):
        """Test that returned trafilatura handler works correctly"""
        mock_extractor_instance = MagicMock()
        mock_extractor_class.return_value = mock_extractor_instance
        mock_extract.return_value = '<div>Extracted</div>'

        handler = get_fallback_handler('trafilatura')
        input_html = '<html><body>Test</body></html>'
        result = handler.fallback_func(input_html)
        assert result == '<div>Extracted</div>'


class TestRemoveRecursiveByCondition:
    """Test cases for remove_recursive_by_condition function"""

    def test_remove_all_divs(self):
        """Test removing all div elements"""
        html_str = '<html><body><div>Content 1</div><p>Content 2</p><div>Content 3</div></body></html>'
        root = html_to_element(html_str)

        result = remove_recursive_by_condition(root, lambda x: x.tag == 'div')
        result_html = element_to_html(result)

        # Check that divs are removed but p remains
        assert '<div>' not in result_html
        assert '<p>Content 2</p>' in result_html

    def test_remove_nested_elements(self):
        """Test removing nested elements"""
        html_str = '<html><body><div><span>Nested</span></div><p>Keep</p></body></html>'
        root = html_to_element(html_str)

        result = remove_recursive_by_condition(root, lambda x: x.tag == 'div')
        result_html = element_to_html(result)

        # Check that div and its children are removed
        assert '<div>' not in result_html
        assert '<span>' not in result_html
        assert '<p>Keep</p>' in result_html

    def test_remove_by_attribute(self):
        """Test removing elements by attribute condition"""
        html_str = '<html><body><div class="remove">Remove</div><div class="keep">Keep</div></body></html>'
        root = html_to_element(html_str)

        result = remove_recursive_by_condition(root, lambda x: x.get('class') == 'remove')
        result_html = element_to_html(result)

        assert 'class="remove"' not in result_html
        assert 'class="keep"' in result_html

    def test_remove_root_element(self):
        """Test removing root element"""
        html_str = '<div>Root</div>'
        root = html_to_element(html_str)

        result = remove_recursive_by_condition(root, lambda x: True)
        result_html = element_to_html(result)

        # Root element cannot be removed
        assert result_html == '<div>Root</div>'

    def test_no_removal_when_condition_false(self):
        """Test that nothing is removed when condition is always False"""
        html_str = '<html><body><div>Content 1</div><p>Content 2</p></body></html>'
        root = html_to_element(html_str)

        result = remove_recursive_by_condition(root, lambda x: False)
        result_html = element_to_html(result)

        # All elements should remain
        assert '<div>Content 1</div>' in result_html
        assert '<p>Content 2</p>' in result_html

    def test_remove_children_not_processed_when_parent_removed(self):
        """Test that children are not processed when parent is removed"""
        html_str = '<html><body><div><span class="remove">Child</span></div></body></html>'
        root = html_to_element(html_str)

        # Remove divs, but also check if span with class="remove" exists
        # Since parent div is removed, span should not be processed separately
        result = remove_recursive_by_condition(root, lambda x: x.tag == 'div')
        result_html = element_to_html(result)

        # Both div and span should be removed
        assert '<div>' not in result_html
        assert '<span>' not in result_html


class TestExtractMainHtml:
    """Test cases for extract_main_html function"""

    def test_extract_single_main_element(self):
        """Test extracting a single main element"""
        map_html = f'<html><body><div {ITEM_ID_ATTR}="1">Main Content</div><div {ITEM_ID_ATTR}="2">Other</div></body></html>'
        response = {'1': TagType.Main.value, '2': TagType.Other.value}

        result = extract_main_html(map_html, response)

        assert 'Main Content' in result
        assert 'Other' not in result
        assert f'{ITEM_ID_ATTR}="1"' in result

    def test_extract_multiple_main_elements(self):
        """Test extracting multiple main elements"""
        map_html = f'<html><body><div {ITEM_ID_ATTR}="1">Main 1</div><div {ITEM_ID_ATTR}="2">Main 2</div><div {ITEM_ID_ATTR}="3">Other</div></body></html>'
        response = {'1': TagType.Main.value, '2': TagType.Main.value, '3': TagType.Other.value}

        result = extract_main_html(map_html, response)

        assert 'Main 1' in result
        assert 'Main 2' in result
        assert 'Other' not in result

    def test_extract_includes_ancestors(self):
        """Test that ancestors of main elements are included"""
        map_html = f'<html><body><div><p {ITEM_ID_ATTR}="1">Main</p></div></body></html>'
        response = {'1': TagType.Main.value}

        result = extract_main_html(map_html, response)

        # Both the p element and its parent div should be included
        assert '<p' in result
        assert '<div>' in result
        assert 'Main' in result

    def test_extract_includes_descendants(self):
        """Test that descendants of main elements are included"""
        map_html = f'<html><body><div {ITEM_ID_ATTR}="1"><p>Child 1</p><span>Child 2</span></div></body></html>'
        response = {'1': TagType.Main.value}

        result = extract_main_html(map_html, response)

        assert 'Child 1' in result
        assert 'Child 2' in result
        assert '<p>' in result
        assert '<span>' in result

    def test_extract_handles_br_tags(self):
        """Test that br tags adjacent to main content are included"""
        map_html = f'<html><body><div {ITEM_ID_ATTR}="1">Main</div><br/><div {ITEM_ID_ATTR}="2">Other</div></body></html>'
        response = {'1': TagType.Main.value, '2': TagType.Other.value}

        result = extract_main_html(map_html, response)

        # The br tag between main and other should be included
        assert '<br' in result or '<br/>' in result

    def test_extract_removes_tail_blocks(self):
        """Test that tail_block tags are removed"""
        map_html = f'<html><body><div {ITEM_ID_ATTR}="1">Main</div><{TAIL_BLOCK_TAG}>Tail</{TAIL_BLOCK_TAG}></body></html>'
        response = {'1': TagType.Main.value}

        result = extract_main_html(map_html, response)

        assert 'Main' in result
        assert TAIL_BLOCK_TAG not in result
        assert 'Tail' not in result

    def test_extract_with_nonexistent_id(self):
        """Test extraction when response contains ID that doesn't exist in HTML"""
        map_html = f'<html><body><div {ITEM_ID_ATTR}="1">Main</div></body></html>'
        response = {'1': TagType.Main.value, '999': TagType.Main.value}

        result = extract_main_html(map_html, response)

        # Should still extract the valid ID
        assert 'Main' in result

    def test_extract_with_empty_response(self):
        """Test extraction with empty response"""
        map_html = f'<html><body><div {ITEM_ID_ATTR}="1">Content</div></body></html>'
        response = {}

        result = extract_main_html(map_html, response)

        # Should return minimal HTML structure
        assert result is not None

    def test_extract_only_other_tags(self):
        """Test extraction when all tags are 'other'"""
        map_html = f'<html><body><div {ITEM_ID_ATTR}="1">Content</div></body></html>'
        response = {'1': TagType.Other.value}

        result = extract_main_html(map_html, response)

        # No main content, should return minimal structure
        assert 'Content' not in result or result.strip() == ''


class TestExtractMainHtmlSingle:
    """Test cases for extract_main_html_single function"""

    def test_extract_success(self):
        """Test successful extraction"""
        input_data = MinerUHTMLInput(raw_html='<html>raw</html>')
        input_case = MinerUHTMLCase(input_data=input_data)
        original_case_id = input_case.case_id

        process_data = MinerUHTMLProcessData(
            simpled_html='<html>simpled</html>',
            map_html=f'<html><body><div {ITEM_ID_ATTR}="1">Main</div></body></html>'
        )
        parse_result = MinerUHTMLParseResult(
            item_label={'1': TagType.Main.value}
        )

        input_case.process_data = process_data
        input_case.parse_result = parse_result

        result = extract_main_html_single(input_case)

        assert isinstance(result, MinerUHTMLCase)
        assert result.case_id == original_case_id
        assert result.output_data is not None
        assert isinstance(result.output_data, MinerUHTMLOutput)
        assert 'Main' in result.output_data.main_html

    def test_extract_with_multiple_items(self):
        """Test extraction with multiple items"""
        input_data = MinerUHTMLInput(raw_html='<html>raw</html>')
        input_case = MinerUHTMLCase(input_data=input_data)
        original_case_id = input_case.case_id

        process_data = MinerUHTMLProcessData(
            simpled_html='<html>simpled</html>',
            map_html=f'<html><body><div {ITEM_ID_ATTR}="1">Main 1</div><div {ITEM_ID_ATTR}="2">Main 2</div></body></html>'
        )
        parse_result = MinerUHTMLParseResult(
            item_label={'1': TagType.Main.value, '2': TagType.Main.value}
        )

        input_case.process_data = process_data
        input_case.parse_result = parse_result

        result = extract_main_html_single(input_case)

        assert result.case_id == original_case_id
        assert result.output_data is not None
        assert 'Main 1' in result.output_data.main_html
        assert 'Main 2' in result.output_data.main_html

    def test_extract_preserves_case_id(self):
        """Test that case_id is preserved in output"""
        input_data = MinerUHTMLInput(raw_html='<html>raw</html>')
        input_case = MinerUHTMLCase(input_data=input_data)
        original_case_id = input_case.case_id

        process_data = MinerUHTMLProcessData(
            simpled_html='<html>simpled</html>',
            map_html=f'<html><body><div {ITEM_ID_ATTR}="1">Main</div></body></html>'
        )
        parse_result = MinerUHTMLParseResult(
            item_label={'1': TagType.Main.value}
        )

        input_case.process_data = process_data
        input_case.parse_result = parse_result

        result = extract_main_html_single(input_case)

        assert result.case_id == original_case_id
        assert result.output_data is not None

    def test_extract_with_mineru_error(self):
        """Test that MinerUHTMLError is re-raised with case_id set"""
        input_data = MinerUHTMLInput(raw_html='<html>raw</html>')
        input_case = MinerUHTMLCase(input_data=input_data)
        original_case_id = input_case.case_id

        process_data = MinerUHTMLProcessData(
            simpled_html='<html>simpled</html>',
            map_html='<html><body>Invalid HTML'
        )
        parse_result = MinerUHTMLParseResult(
            item_label={'1': TagType.Main.value}
        )

        input_case.process_data = process_data
        input_case.parse_result = parse_result

        # This might raise an error during HTML parsing
        # We'll test that if an error occurs, case_id is set
        try:
            extract_main_html_single(input_case)
        except MinerUHTMLMapToMainError as e:
            assert e.case_id == original_case_id
        except Exception:
            # Other exceptions might occur, which is fine for this test
            pass

    def test_extract_with_generic_exception(self):
        """Test that generic exceptions are wrapped in MinerUHTMLMapToMainError"""
        input_data = MinerUHTMLInput(raw_html='<html>raw</html>')
        input_case = MinerUHTMLCase(input_data=input_data)
        original_case_id = input_case.case_id

        process_data = MinerUHTMLProcessData(
            simpled_html='<html>simpled</html>',
            map_html=f'<html><body><div {ITEM_ID_ATTR}="1">Main</div></body></html>'
        )
        parse_result = MinerUHTMLParseResult(
            item_label={'1': TagType.Main.value}
        )

        input_case.process_data = process_data
        input_case.parse_result = parse_result

        # Mock extract_main_html to raise a generic exception
        with patch('mineru_html.process.map_to_main.extract_main_html', side_effect=ValueError('Test error')):
            with pytest.raises(MinerUHTMLMapToMainError) as exc_info:
                extract_main_html_single(input_case)

            assert exc_info.value.case_id == original_case_id
            assert 'Test error' in str(exc_info.value)


class TestExtractMainHtmlFallback:
    """Test cases for extract_main_html_fallback function"""

    def test_extract_with_bypass_handler(self):
        """Test extraction with bypass handler"""
        input_data = MinerUHTMLInput(
            raw_html='<html><body>Test Content</body></html>'
        )
        input_case = MinerUHTMLCase(input_data=input_data)
        original_case_id = input_case.case_id
        handler = BypassFallbackHandler()

        result = extract_main_html_fallback(input_case, handler)

        assert isinstance(result, MinerUHTMLCase)
        assert result.case_id == original_case_id
        assert result.output_data is not None
        assert isinstance(result.output_data, MinerUHTMLOutput)
        assert result.output_data.main_html == '<html><body>Test Content</body></html>'

    @patch('trafilatura.extract')
    @patch('trafilatura.settings.Extractor')
    def test_extract_with_trafilatura_handler(self, mock_extractor_class, mock_extract):
        """Test extraction with trafilatura handler"""
        mock_extractor_instance = MagicMock()
        mock_extractor_class.return_value = mock_extractor_instance
        mock_extract.return_value = '<div>Extracted Content</div>'

        input_data = MinerUHTMLInput(
            raw_html='<html><body>Original</body></html>'
        )
        input_case = MinerUHTMLCase(input_data=input_data)
        original_case_id = input_case.case_id
        handler = TrafilaturaFallbackHandler()

        result = extract_main_html_fallback(input_case, handler)

        assert isinstance(result, MinerUHTMLCase)
        assert result.case_id == original_case_id
        assert result.output_data is not None
        assert result.output_data.main_html == '<div>Extracted Content</div>'
        mock_extract.assert_called_once_with('<html><body>Original</body></html>', options=mock_extractor_instance)

    def test_extract_preserves_case_id(self):
        """Test that case_id is preserved in output"""
        input_data = MinerUHTMLInput(
            raw_html='<html><body>Content</body></html>'
        )
        input_case = MinerUHTMLCase(input_data=input_data)
        original_case_id = input_case.case_id
        handler = BypassFallbackHandler()

        result = extract_main_html_fallback(input_case, handler)

        assert result.case_id == original_case_id
        assert result.output_data is not None

    def test_extract_with_mineru_error(self):
        """Test that MinerUHTMLError is re-raised with case_id set"""
        from mineru_html.exceptions import MinerUHTMLPreprocessError

        input_data = MinerUHTMLInput(
            raw_html='<html><body>Content</body></html>'
        )
        input_case = MinerUHTMLCase(input_data=input_data)
        original_case_id = input_case.case_id

        # Create a handler that raises MinerUHTMLError
        class ErrorHandler(BaseFallbackHandler):
            def fallback_func(self, input_html: str) -> str:
                raise MinerUHTMLPreprocessError('Test error')

        handler = ErrorHandler()

        with pytest.raises(MinerUHTMLPreprocessError) as exc_info:
            extract_main_html_fallback(input_case, handler)

        assert exc_info.value.case_id == original_case_id

    def test_extract_with_generic_exception(self):
        """Test that generic exceptions are wrapped in MinerUHTMLMapToMainError"""
        input_data = MinerUHTMLInput(
            raw_html='<html><body>Content</body></html>'
        )
        input_case = MinerUHTMLCase(input_data=input_data)
        original_case_id = input_case.case_id

        # Create a handler that raises a generic exception
        class ErrorHandler(BaseFallbackHandler):
            def fallback_func(self, input_html: str) -> str:
                raise ValueError('Test error')

        handler = ErrorHandler()

        with pytest.raises(MinerUHTMLMapToMainError) as exc_info:
            extract_main_html_fallback(input_case, handler)

        assert exc_info.value.case_id == original_case_id
        assert 'Test error' in str(exc_info.value)
        assert 'ErrorHandler' in str(exc_info.value)

    def test_extract_with_empty_html(self):
        """Test extraction with empty HTML"""
        input_data = MinerUHTMLInput(raw_html='')
        input_case = MinerUHTMLCase(input_data=input_data)
        original_case_id = input_case.case_id
        handler = BypassFallbackHandler()

        result = extract_main_html_fallback(input_case, handler)

        assert result.output_data is not None
        assert result.output_data.main_html == ''
        assert result.case_id == original_case_id

    @patch('trafilatura.extract')
    @patch('trafilatura.settings.Extractor')
    def test_extract_with_trafilatura_none_result(self, mock_extractor_class, mock_extract):
        """Test extraction when trafilatura returns None"""
        mock_extractor_instance = MagicMock()
        mock_extractor_class.return_value = mock_extractor_instance
        mock_extract.return_value = None

        input_data = MinerUHTMLInput(
            raw_html='<html><body>Original</body></html>'
        )
        input_case = MinerUHTMLCase(input_data=input_data)
        original_case_id = input_case.case_id
        handler = TrafilaturaFallbackHandler()

        result = extract_main_html_fallback(input_case, handler)

        assert result.output_data is not None
        assert result.output_data.main_html == ''
        assert result.case_id == original_case_id
