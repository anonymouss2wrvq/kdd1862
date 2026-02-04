import json

import pytest

from mineru_html.exceptions import MinerUHTMLResponseParseError
from mineru_html.process.parse_result import (find_brace_pair,
                                              parse_json_by_remove_last_chars,
                                              parse_llm_response)


class TestFindBracePair:
    """Test cases for find_brace_pair function"""

    def test_valid_json_string(self):
        """Test with valid JSON string"""
        response = '{"1": "main", "2": "other"}'
        result = find_brace_pair(response)
        assert result == '{"1": "main", "2": "other"}'

    def test_json_with_extra_text_before(self):
        """Test with extra text before JSON"""
        response = 'Here is the result: {"1": "main", "2": "other"}'
        result = find_brace_pair(response)
        assert result == '{"1": "main", "2": "other"}'

    def test_json_with_extra_text_after(self):
        """Test with extra text after JSON"""
        response = '{"1": "main", "2": "other"} and some extra text'
        result = find_brace_pair(response)
        assert result == '{"1": "main", "2": "other"}'

    def test_json_with_extra_text_before_and_after(self):
        """Test with extra text before and after JSON"""
        response = 'Prefix text {"1": "main", "2": "other"} suffix text'
        result = find_brace_pair(response)
        assert result == '{"1": "main", "2": "other"}'

    def test_json_with_multiple_braces(self):
        """Test with multiple brace pairs"""
        response = 'Text {inner} {"1": "main"} more text'
        result = find_brace_pair(response)
        assert result == '{inner} {"1": "main"}'

    def test_only_left_brace(self):
        """Test with only left brace, no right brace"""
        response = 'Text {"1": "main"'
        result = find_brace_pair(response)
        assert result == '{"1": "main"'

    def test_no_left_brace(self):
        """Test with no left brace raises error"""
        response = 'Text without braces'
        with pytest.raises(MinerUHTMLResponseParseError, match='No left brace found'):
            find_brace_pair(response)

    def test_empty_string(self):
        """Test with empty string raises error"""
        response = ''
        with pytest.raises(MinerUHTMLResponseParseError, match='No left brace found'):
            find_brace_pair(response)

    def test_only_right_brace(self):
        """Test with only right brace raises error"""
        response = 'Text }'
        with pytest.raises(MinerUHTMLResponseParseError, match='No left brace found'):
            find_brace_pair(response)

    def test_nested_braces(self):
        """Test with nested braces"""
        response = '{"outer": {"inner": "value"}}'
        result = find_brace_pair(response)
        assert result == '{"outer": {"inner": "value"}}'

    def test_braces_with_newlines(self):
        """Test with braces containing newlines"""
        response = '{\n"1": "main",\n"2": "other"\n}'
        result = find_brace_pair(response)
        assert result == '{\n"1": "main",\n"2": "other"\n}'

    def test_braces_with_whitespace(self):
        """Test with braces and whitespace"""
        response = '  {  "1": "main"  }  '
        result = find_brace_pair(response)
        assert result == '{  "1": "main"  }'


class TestParseJsonByRemoveLastChars:
    """Test cases for parse_json_by_remove_last_chars function"""

    def test_valid_json(self):
        """Test with valid JSON string"""
        response = '{"1": "main", "2": "other"}'
        result = parse_json_by_remove_last_chars(response)
        assert result == {'1': 'main', '2': 'other'}

    def test_json_with_trailing_comma(self):
        """Test with trailing comma"""
        response = '{"1": "main", "2": "other",}'
        result = parse_json_by_remove_last_chars(response)
        assert result == {'1': 'main', '2': 'other'}

    def test_json_with_extra_chars(self):
        """Test with extra characters at the end"""
        response = '{"1": "main", "2": "other"}extra'
        result = parse_json_by_remove_last_chars(response)
        assert result == {'1': 'main', '2': 'other'}

    def test_json_with_multiple_extra_chars(self):
        """Test with multiple extra characters"""
        response = '{"1": "main", "2": "other"}abc123'
        result = parse_json_by_remove_last_chars(response)
        assert result == {'1': 'main', '2': 'other'}

    def test_json_with_trailing_comma_and_extra_chars(self):
        """Test with trailing comma and extra characters"""
        response = '{"1": "main", "2": "other",}extra'
        result = parse_json_by_remove_last_chars(response)
        assert result == {'1': 'main', '2': 'other'}

    def test_json_missing_closing_brace(self):
        """Test with missing closing brace"""
        response = '{"1": "main", "2": "other"'
        result = parse_json_by_remove_last_chars(response)
        assert result == {'1': 'main', '2': 'other'}

    def test_json_missing_closing_brace_with_extra(self):
        """Test with missing closing brace and extra text"""
        response = '{"1": "main", "2": "other"extra'
        result = parse_json_by_remove_last_chars(response)
        assert result == {'1': 'main', '2': 'other'}

    def test_empty_string(self):
        """Test with empty string - function doesn't enter loop, returns None implicitly"""
        response = ''
        # When response is empty, idx = 0, while loop condition is False
        # Function implicitly returns None (which doesn't match the dict return type)
        # The function won't raise "No valid prefix" error because the loop never executes
        # We test the actual behavior: function returns None (implicit return)
        result = parse_json_by_remove_last_chars(response)
        assert result is None

    def test_no_valid_json(self):
        """Test with no valid JSON raises error"""
        response = 'not a json'
        with pytest.raises(MinerUHTMLResponseParseError, match='No valid prefix can be parsed as a json dict'):
            parse_json_by_remove_last_chars(response)

    def test_only_braces(self):
        """Test with only braces - function adds '}' which breaks valid JSON"""
        response = '{}'
        # The function always adds '}' at the end, so '{}' becomes '{}}' which is invalid
        # Then it tries with idx=1, which triggers the error condition
        with pytest.raises(MinerUHTMLResponseParseError, match='No valid prefix can be parsed as a json dict'):
            parse_json_by_remove_last_chars(response)

    def test_single_key_value(self):
        """Test with single key-value pair"""
        response = '{"key": "value"}'
        result = parse_json_by_remove_last_chars(response)
        assert result == {'key': 'value'}

    def test_multiple_key_value_pairs(self):
        """Test with multiple key-value pairs"""
        response = '{"1": "main", "2": "other", "3": "main"}'
        result = parse_json_by_remove_last_chars(response)
        assert result == {'1': 'main', '2': 'other', '3': 'main'}

    def test_nested_json(self):
        """Test with nested JSON structure"""
        response = '{"outer": {"inner": "value"}}'
        result = parse_json_by_remove_last_chars(response)
        assert result == {'outer': {'inner': 'value'}}

    def test_json_with_newlines(self):
        """Test with JSON containing newlines"""
        response = '{\n"1": "main",\n"2": "other"\n}'
        result = parse_json_by_remove_last_chars(response)
        assert result == {'1': 'main', '2': 'other'}

    def test_json_with_trailing_whitespace(self):
        """Test with trailing whitespace"""
        response = '{"1": "main", "2": "other"}   '
        result = parse_json_by_remove_last_chars(response)
        assert result == {'1': 'main', '2': 'other'}


class TestParseLlmResponse:
    """Test cases for parse_llm_response function"""

    def test_valid_json_response(self):
        """Test with valid JSON response"""
        response = '{"1": "main", "2": "other"}'
        result = parse_llm_response(response)
        assert result == {'1': 'main', '2': 'other'}

    def test_json_with_extra_text_before(self):
        """Test with extra text before JSON"""
        response = 'Here is the result: {"1": "main", "2": "other"}'
        result = parse_llm_response(response)
        assert result == {'1': 'main', '2': 'other'}

    def test_json_with_extra_text_after(self):
        """Test with extra text after JSON"""
        response = '{"1": "main", "2": "other"} and some extra text'
        result = parse_llm_response(response)
        assert result == {'1': 'main', '2': 'other'}

    def test_json_with_trailing_comma(self):
        """Test with trailing comma"""
        response = '{"1": "main", "2": "other",}'
        result = parse_llm_response(response)
        assert result == {'1': 'main', '2': 'other'}

    def test_json_missing_closing_brace(self):
        """Test with missing closing brace"""
        response = '{"1": "main", "2": "other"'
        result = parse_llm_response(response)
        assert result == {'1': 'main', '2': 'other'}

    def test_json_with_extra_chars(self):
        """Test with extra characters"""
        response = '{"1": "main", "2": "other"}extra'
        result = parse_llm_response(response)
        assert result == {'1': 'main', '2': 'other'}

    def test_empty_response(self):
        """Test with empty response raises error"""
        response = ''
        with pytest.raises(MinerUHTMLResponseParseError):
            parse_llm_response(response)

    def test_no_braces(self):
        """Test with no braces raises error"""
        response = 'Text without braces'
        with pytest.raises(MinerUHTMLResponseParseError):
            parse_llm_response(response)

    def test_no_valid_json(self):
        """Test with no valid JSON raises error"""
        response = '{not valid json}'
        with pytest.raises(MinerUHTMLResponseParseError, match=f'Cannot parse JSON response, the raw response is {response}.'):
            parse_llm_response(response)

    def test_only_left_brace(self):
        """Test with only left brace"""
        response = '{'
        with pytest.raises(MinerUHTMLResponseParseError, match='Cannot parse JSON response'):
            parse_llm_response(response)

    def test_only_right_brace(self):
        """Test with only right brace raises error"""
        response = '}'
        with pytest.raises(MinerUHTMLResponseParseError, match='Not valid response'):
            parse_llm_response(response)

    def test_nested_json(self):
        """Test with nested JSON"""
        response = '{"outer": {"inner": "value"}}'
        result = parse_llm_response(response)
        assert result == {'outer': {'inner': 'value'}}

    def test_complex_response_with_explanation(self):
        """Test with complex response containing explanation"""
        response = 'Based on the HTML, here is my analysis: {"1": "main", "2": "other"}. This classification is based on...'
        result = parse_llm_response(response)
        assert result == {'1': 'main', '2': 'other'}

    def test_response_with_newlines(self):
        """Test with response containing newlines"""
        response = '{\n"1": "main",\n"2": "other"\n}'
        result = parse_llm_response(response)
        assert result == {'1': 'main', '2': 'other'}

    def test_response_with_multiple_braces(self):
        """Test with multiple brace pairs - cannot parse mixed content"""
        response = 'Text {inner} {"1": "main"} more'
        # find_brace_pair returns '{inner} {"1": "main"}' which is not valid JSON
        # parse_json_by_remove_last_chars also cannot parse it
        with pytest.raises(MinerUHTMLResponseParseError, match='Cannot parse JSON response'):
            parse_llm_response(response)

    def test_response_with_multiple_braces_case2(self):
        """Test with multiple brace pairs - cannot parse mixed content"""
        response = 'Text  {"1": "main"} {inner} more'
        # find_brace_pair returns '{inner} {"1": "main"}' which is not valid JSON
        # parse_json_by_remove_last_chars also cannot parse it
        result = parse_llm_response(response)
        assert result == {'1': 'main'}

    def test_compact_response(self):
        """Test with compact response format without braces"""
        response = '1main2other3main'
        result = parse_llm_response(response)
        assert result == {'1': 'main', '2': 'other', '3': 'main'}

    def test_compact_response_with_text(self):
        """Test compact response mixed with text"""
        response = 'Result: 1main2other done.'
        result = parse_llm_response(response)
        assert result == {'1': 'main', '2': 'other'}

    def test_single_key_value(self):
        """Test with single key-value pair"""
        response = '{"key": "value"}'
        result = parse_llm_response(response)
        assert result == {'key': 'value'}

    def test_empty_dict(self):
        """Test with empty dictionary"""
        response = '{}'
        result = parse_llm_response(response)
        assert result == {}

    def test_large_response(self):
        """Test with large response containing many keys"""
        keys = [str(i) for i in range(100)]
        values = ['main' if i % 2 == 0 else 'other' for i in range(100)]
        json_dict = {k: v for k, v in zip(keys, values)}
        response = json.dumps(json_dict)
        result = parse_llm_response(response)
        assert result == json_dict

    def test_response_with_unicode(self):
        """Test with response containing unicode characters"""
        response = '{"1": "主要内容", "2": "其他"}'
        result = parse_llm_response(response)
        assert result == {'1': '主要内容', '2': '其他'}

    def test_error_message_contains_original_response(self):
        """Test that error message contains original response"""
        response = '{invalid json'
        with pytest.raises(MinerUHTMLResponseParseError) as exc_info:
            parse_llm_response(response)
        assert response in str(exc_info.value)

    def test_json_with_trailing_comma_and_whitespace(self):
        """Test with trailing comma and whitespace"""
        response = '{"1": "main", "2": "other", }'
        result = parse_llm_response(response)
        assert result == {'1': 'main', '2': 'other'}


class TestParseResult:
    """Test cases for parse_result function"""

    def test_parse_result_success(self):
        """Test successful parse_result"""
        from mineru_html.base import (MinerUHTMLCase, MinerUHTMLGenerateOutput,
                                      MinerUHTMLInput)
        from mineru_html.process.parse_result import parse_result

        input_data = MinerUHTMLInput(raw_html='<html>raw</html>')
        input_case = MinerUHTMLCase(input_data=input_data)
        original_case_id = input_case.case_id
        input_case.generate_output = MinerUHTMLGenerateOutput(
            response='{"1": "main", "2": "other"}'
        )

        result = parse_result(input_case)

        assert isinstance(result, MinerUHTMLCase)
        assert result.case_id == original_case_id
        assert result.parse_result is not None
        assert result.parse_result.item_label == {'1': 'main', '2': 'other'}

    def test_parse_result_with_extra_text(self):
        """Test parse_result with extra text in response"""
        from mineru_html.base import (MinerUHTMLCase, MinerUHTMLGenerateOutput,
                                      MinerUHTMLInput)
        from mineru_html.process.parse_result import parse_result

        input_data = MinerUHTMLInput(raw_html='<html>raw</html>')
        input_case = MinerUHTMLCase(input_data=input_data)
        input_case.generate_output = MinerUHTMLGenerateOutput(
            response='Here is the result: {"1": "main", "2": "other"} and more text'
        )

        result = parse_result(input_case)

        assert result.parse_result is not None
        assert result.parse_result.item_label == {'1': 'main', '2': 'other'}

    def test_parse_result_with_trailing_comma(self):
        """Test parse_result with trailing comma"""
        from mineru_html.base import (MinerUHTMLCase, MinerUHTMLGenerateOutput,
                                      MinerUHTMLInput)
        from mineru_html.process.parse_result import parse_result

        input_data = MinerUHTMLInput(raw_html='<html>raw</html>')
        input_case = MinerUHTMLCase(input_data=input_data)
        input_case.generate_output = MinerUHTMLGenerateOutput(
            response='{"1": "main", "2": "other",}'
        )

        result = parse_result(input_case)

        assert result.parse_result is not None
        assert result.parse_result.item_label == {'1': 'main', '2': 'other'}

    def test_parse_result_with_missing_generate_output(self):
        """Test parse_result raises error when generate_output is missing"""
        from mineru_html.base import MinerUHTMLCase, MinerUHTMLInput
        from mineru_html.exceptions import MinerUHTMLResponseParseError
        from mineru_html.process.parse_result import parse_result

        input_data = MinerUHTMLInput(raw_html='<html>raw</html>')
        input_case = MinerUHTMLCase(input_data=input_data)
        # generate_output is None

        with pytest.raises((MinerUHTMLResponseParseError, AttributeError)):
            parse_result(input_case)

    def test_parse_result_with_invalid_json(self):
        """Test parse_result with invalid JSON raises error"""
        from mineru_html.base import (MinerUHTMLCase, MinerUHTMLGenerateOutput,
                                      MinerUHTMLInput)
        from mineru_html.exceptions import MinerUHTMLResponseParseError
        from mineru_html.process.parse_result import parse_result

        input_data = MinerUHTMLInput(raw_html='<html>raw</html>')
        input_case = MinerUHTMLCase(input_data=input_data)
        original_case_id = input_case.case_id
        input_case.generate_output = MinerUHTMLGenerateOutput(
            response='Invalid JSON response'
        )

        with pytest.raises(MinerUHTMLResponseParseError) as exc_info:
            parse_result(input_case)
        assert exc_info.value.case_id == original_case_id

    def test_parse_result_preserves_case_id(self):
        """Test that parse_result preserves case_id"""
        from mineru_html.base import (MinerUHTMLCase, MinerUHTMLGenerateOutput,
                                      MinerUHTMLInput)
        from mineru_html.process.parse_result import parse_result

        input_data = MinerUHTMLInput(raw_html='<html>raw</html>')
        input_case = MinerUHTMLCase(input_data=input_data)
        original_case_id = input_case.case_id
        input_case.generate_output = MinerUHTMLGenerateOutput(
            response='{"1": "main"}'
        )

        result = parse_result(input_case)

        assert result.case_id == original_case_id

    def test_parse_result_sets_case_id_on_error(self):
        """Test that parse_result sets case_id on MinerUHTMLError"""
        from mineru_html.base import (MinerUHTMLCase, MinerUHTMLGenerateOutput,
                                      MinerUHTMLInput)
        from mineru_html.exceptions import MinerUHTMLResponseParseError
        from mineru_html.process.parse_result import parse_result

        input_data = MinerUHTMLInput(raw_html='<html>raw</html>')
        input_case = MinerUHTMLCase(input_data=input_data)
        original_case_id = input_case.case_id
        input_case.generate_output = MinerUHTMLGenerateOutput(
            response='Invalid JSON'
        )

        with pytest.raises(MinerUHTMLResponseParseError) as exc_info:
            parse_result(input_case)
        assert exc_info.value.case_id == original_case_id

    def test_parse_result_with_empty_dict(self):
        """Test parse_result with empty dictionary"""
        from mineru_html.base import (MinerUHTMLCase, MinerUHTMLGenerateOutput,
                                      MinerUHTMLInput)
        from mineru_html.process.parse_result import parse_result

        input_data = MinerUHTMLInput(raw_html='<html>raw</html>')
        input_case = MinerUHTMLCase(input_data=input_data)
        input_case.generate_output = MinerUHTMLGenerateOutput(
            response='{}'
        )

        result = parse_result(input_case)

        assert result.parse_result is not None
        assert result.parse_result.item_label == {}
