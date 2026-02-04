import pytest

from mineru_html.constants import ITEM_ID_ATTR
from mineru_html.exceptions import MinerUHTMLPromptError
from mineru_html.process.build_prompt import (get_full_prompt,
                                              get_full_prompt_long_compact,
                                              get_full_prompt_long_v0,
                                              get_full_prompt_long_v1,
                                              get_full_prompt_long_v2)


class TestGetFullPromptLongV0:
    """Test cases for get_full_prompt_long_v0 function"""

    def test_basic_html_input(self):
        """Test with basic HTML input"""
        html_str = f'<div {ITEM_ID_ATTR}="1">Content</div>'
        result = get_full_prompt_long_v0(html_str)
        assert isinstance(result, str)
        assert html_str in result
        assert ITEM_ID_ATTR in result

    def test_multiple_item_ids(self):
        """Test with multiple item_ids in HTML"""
        html_str = f'<div {ITEM_ID_ATTR}="1">Content1</div><div {ITEM_ID_ATTR}="2">Content2</div>'
        result = get_full_prompt_long_v0(html_str)
        assert html_str in result
        assert ITEM_ID_ATTR in result

    def test_empty_html_string(self):
        """Test with empty HTML string"""
        html_str = ''
        result = get_full_prompt_long_v0(html_str)
        assert isinstance(result, str)
        assert html_str in result

    def test_complex_html_structure(self):
        """Test with complex HTML structure"""
        html_str = """
        <html>
            <body>
                <div {item_id_attr}="1">Main content</div>
                <div {item_id_attr}="2">Sidebar</div>
            </body>
        </html>
        """.format(item_id_attr=ITEM_ID_ATTR)
        result = get_full_prompt_long_v0(html_str)
        assert html_str in result

    def test_prompt_contains_instructions(self):
        """Test that prompt contains expected instructions"""
        html_str = '<div>Test</div>'
        result = get_full_prompt_long_v0(html_str)
        assert 'main' in result.lower()
        assert 'other' in result.lower()
        assert 'json' in result.lower()
        assert ITEM_ID_ATTR in result

    def test_prompt_contains_output_format_example(self):
        """Test that prompt contains output format example"""
        html_str = '<div>Test</div>'
        result = get_full_prompt_long_v0(html_str)
        assert '"1"' in result or '"other"' in result or '"main"' in result

    def test_html_with_special_characters(self):
        """Test with HTML containing special characters"""
        html_str = f'<div {ITEM_ID_ATTR}="1">&lt;script&gt;alert("test")&lt;/script&gt;</div>'
        result = get_full_prompt_long_v0(html_str)
        assert html_str in result

    def test_html_with_newlines(self):
        """Test with HTML containing newlines"""
        html_str = f'<div {ITEM_ID_ATTR}="1">\nLine 1\nLine 2\n</div>'
        result = get_full_prompt_long_v0(html_str)
        assert html_str in result


class TestGetFullPromptLongV1:
    """Test cases for get_full_prompt_long_v1 function"""

    def test_basic_html_input(self):
        """Test with basic HTML input"""
        html_str = f'<div {ITEM_ID_ATTR}="1">Content</div>'
        result = get_full_prompt_long_v1(html_str)
        assert isinstance(result, str)
        assert html_str in result
        assert ITEM_ID_ATTR in result

    def test_multiple_item_ids(self):
        """Test with multiple item_ids in HTML"""
        html_str = f'<div {ITEM_ID_ATTR}="1">Content1</div><div {ITEM_ID_ATTR}="2">Content2</div>'
        result = get_full_prompt_long_v1(html_str)
        assert html_str in result
        assert ITEM_ID_ATTR in result

    def test_empty_html_string(self):
        """Test with empty HTML string"""
        html_str = ''
        result = get_full_prompt_long_v1(html_str)
        assert isinstance(result, str)
        assert html_str in result

    def test_complex_html_structure(self):
        """Test with complex HTML structure"""
        html_str = """
        <html>
            <body>
                <div {item_id_attr}="1">Main content</div>
                <div {item_id_attr}="2">Sidebar</div>
            </body>
        </html>
        """.format(item_id_attr=ITEM_ID_ATTR)
        result = get_full_prompt_long_v1(html_str)
        assert html_str in result

    def test_prompt_contains_chinese_instructions(self):
        """Test that v1 prompt contains Chinese instructions"""
        html_str = '<div>Test</div>'
        result = get_full_prompt_long_v1(html_str)
        # Check for Chinese characters that should be in v1 prompt
        assert '任务' in result or '目标' in result or '主体' in result or '辅助' in result

    def test_prompt_contains_output_format_example(self):
        """Test that prompt contains output format example"""
        html_str = '<div>Test</div>'
        result = get_full_prompt_long_v1(html_str)
        assert '"1"' in result or '"main"' in result or '"other"' in result

    def test_html_with_special_characters(self):
        """Test with HTML containing special characters"""
        html_str = f'<div {ITEM_ID_ATTR}="1">&lt;script&gt;alert("test")&lt;/script&gt;</div>'
        result = get_full_prompt_long_v1(html_str)
        assert html_str in result

    def test_html_with_newlines(self):
        """Test with HTML containing newlines"""
        html_str = f'<div {ITEM_ID_ATTR}="1">\nLine 1\nLine 2\n</div>'
        result = get_full_prompt_long_v1(html_str)
        assert html_str in result

    def test_v1_different_from_v0(self):
        """Test that v1 prompt is different from v0"""
        html_str = '<div>Test</div>'
        v0_result = get_full_prompt_long_v0(html_str)
        v1_result = get_full_prompt_long_v1(html_str)
        assert v0_result != v1_result


class TestGetFullPromptLongV2:
    """Test cases for get_full_prompt_long_v2 function"""

    def test_basic_html_input(self):
        """Test with basic HTML input"""
        html_str = f'<div {ITEM_ID_ATTR}="1">Content</div>'
        result = get_full_prompt_long_v2(html_str)
        assert isinstance(result, str)
        assert html_str in result
        assert ITEM_ID_ATTR in result

    def test_multiple_item_ids(self):
        """Test with multiple item_ids in HTML"""
        html_str = f'<div {ITEM_ID_ATTR}="1">Content1</div><div {ITEM_ID_ATTR}="2">Content2</div>'
        result = get_full_prompt_long_v2(html_str)
        assert html_str in result
        assert ITEM_ID_ATTR in result

    def test_empty_html_string(self):
        """Test with empty HTML string"""
        html_str = ''
        result = get_full_prompt_long_v2(html_str)
        assert isinstance(result, str)
        assert html_str in result

    def test_complex_html_structure(self):
        """Test with complex HTML structure"""
        html_str = """
        <html>
            <body>
                <div {item_id_attr}="1">Main content</div>
                <div {item_id_attr}="2">Sidebar</div>
            </body>
        </html>
        """.format(item_id_attr=ITEM_ID_ATTR)
        result = get_full_prompt_long_v2(html_str)
        assert html_str in result

    def test_prompt_contains_chinese_instructions(self):
        """Test that v2 prompt contains Chinese instructions"""
        html_str = '<div>Test</div>'
        result = get_full_prompt_long_v2(html_str)
        # Check for Chinese characters that should be in v2 prompt
        assert '任务' in result or '目标' in result or '主体' in result or '辅助' in result

    def test_prompt_contains_output_format_example(self):
        """Test that prompt contains output format example"""
        html_str = '<div>Test</div>'
        result = get_full_prompt_long_v2(html_str)
        assert '"1"' in result or '"main"' in result or '"other"' in result

    def test_html_with_special_characters(self):
        """Test with HTML containing special characters"""
        html_str = f'<div {ITEM_ID_ATTR}="1">&lt;script&gt;alert("test")&lt;/script&gt;</div>'
        result = get_full_prompt_long_v2(html_str)
        assert html_str in result

    def test_html_with_newlines(self):
        """Test with HTML containing newlines"""
        html_str = f'<div {ITEM_ID_ATTR}="1">\nLine 1\nLine 2\n</div>'
        result = get_full_prompt_long_v2(html_str)
        assert html_str in result

    def test_v2_different_from_v0(self):
        """Test that v2 prompt is different from v0"""
        html_str = '<div>Test</div>'
        v0_result = get_full_prompt_long_v0(html_str)
        v2_result = get_full_prompt_long_v2(html_str)
        assert v0_result != v2_result

    def test_v2_different_from_v1(self):
        """Test that v2 prompt is different from v1"""
        html_str = '<div>Test</div>'
        v1_result = get_full_prompt_long_v1(html_str)
        v2_result = get_full_prompt_long_v2(html_str)
        assert v1_result != v2_result

    def test_v2_contains_specific_keywords(self):
        """Test that v2 prompt contains specific keywords"""
        html_str = '<div>Test</div>'
        result = get_full_prompt_long_v2(html_str)
        # Check for v2-specific content
        assert '网页正文提取引擎' in result or '噪音过滤器' in result or '正文召回率' in result


class TestGetFullPromptLongCompact:
    """Test cases for get_full_prompt_long_compact function"""

    def test_basic_html_input(self):
        """Test with basic HTML input"""
        html_str = f'<div {ITEM_ID_ATTR}="1">Content</div>'
        result = get_full_prompt_long_compact(html_str)
        assert isinstance(result, str)
        assert html_str in result
        assert ITEM_ID_ATTR in result

    def test_prompt_contains_compact_format(self):
        """Test that compact prompt contains compact output format instructions"""
        html_str = '<div>Test</div>'
        result = get_full_prompt_long_compact(html_str)
        assert '{item_id}{category}' in result
        assert 'main' in result.lower()
        assert 'other' in result.lower()


class TestGetFullPrompt:
    """Test cases for get_full_prompt function"""

    def test_default_version_v0(self):
        """Test that default version is v0"""
        html_str = '<div>Test</div>'
        result_default = get_full_prompt(html_str)
        result_v0 = get_full_prompt(html_str, version='v0')
        assert result_default == result_v0

    def test_version_v0(self):
        """Test with version v0"""
        html_str = '<div>Test</div>'
        result = get_full_prompt(html_str, version='v0')
        expected = get_full_prompt_long_v0(html_str)
        assert result == expected

    def test_version_v1(self):
        """Test with version v1"""
        html_str = '<div>Test</div>'
        result = get_full_prompt(html_str, version='v1')
        expected = get_full_prompt_long_v1(html_str)
        assert result == expected

    def test_version_v2(self):
        """Test with version v2"""
        html_str = '<div>Test</div>'
        result = get_full_prompt(html_str, version='v2')
        expected = get_full_prompt_long_v2(html_str)
        assert result == expected

    def test_version_compact(self):
        """Test with version compact"""
        html_str = '<div>Test</div>'
        result = get_full_prompt(html_str, version='compact')
        expected = get_full_prompt_long_compact(html_str)
        assert result == expected

    def test_unsupported_version(self):
        """Test with unsupported version raises error"""
        html_str = '<div>Test</div>'
        with pytest.raises(MinerUHTMLPromptError, match='Unsupported prompt version'):
            get_full_prompt(html_str, version='v4')

    def test_unsupported_version_v3(self):
        """Test with another unsupported version"""
        html_str = '<div>Test</div>'
        with pytest.raises(MinerUHTMLPromptError, match='Unsupported prompt version: v3'):
            get_full_prompt(html_str, version='v3')

    def test_empty_string_version(self):
        """Test with empty string version"""
        html_str = '<div>Test</div>'
        with pytest.raises(MinerUHTMLPromptError, match='Unsupported prompt version: '):
            get_full_prompt(html_str, version='')

    def test_case_sensitive_version(self):
        """Test that version is case sensitive"""
        html_str = '<div>Test</div>'
        # V0 (uppercase) should not work
        with pytest.raises(MinerUHTMLPromptError, match='Unsupported prompt version: V0'):
            get_full_prompt(html_str, version='V0')

    def test_different_versions_produce_different_results(self):
        """Test that different versions produce different prompts"""
        html_str = '<div>Test</div>'
        v0_result = get_full_prompt(html_str, version='v0')
        v1_result = get_full_prompt(html_str, version='v1')
        v2_result = get_full_prompt(html_str, version='v2')
        compact_result = get_full_prompt(html_str, version='compact')
        assert v0_result != v1_result
        assert v0_result != v2_result
        assert v0_result != compact_result
        assert v1_result != v2_result
        assert v1_result != compact_result
        assert v2_result != compact_result

    def test_same_version_same_input_produces_same_result(self):
        """Test that same version and input produces same result"""
        html_str = '<div>Test</div>'
        result1 = get_full_prompt(html_str, version='v0')
        result2 = get_full_prompt(html_str, version='v0')
        assert result1 == result2

    def test_html_with_item_ids(self):
        """Test with HTML containing item_ids"""
        html_str = f'<div {ITEM_ID_ATTR}="1">Content</div><div {ITEM_ID_ATTR}="2">More</div>'
        result = get_full_prompt(html_str, version='v0')
        assert html_str in result
        assert ITEM_ID_ATTR in result


class TestPromptErrorHandling:
    """Test cases for error handling in prompt functions"""

    def test_v0_handles_formatting_errors(self):
        """Test that v0 handles potential formatting errors gracefully"""
        # This test ensures the try-except block works
        # We can't easily trigger an exception in f-string formatting,
        # but we can verify the function doesn't crash with edge cases
        html_str = '{"key": "value"}'  # JSON-like string that might cause issues
        result = get_full_prompt_long_v0(html_str)
        assert isinstance(result, str)
        assert len(result) > 0

    def test_v1_handles_formatting_errors(self):
        """Test that v1 handles potential formatting errors gracefully"""
        html_str = '{"key": "value"}'
        result = get_full_prompt_long_v1(html_str)
        assert isinstance(result, str)
        assert len(result) > 0

    def test_get_full_prompt_handles_errors(self):
        """Test that get_full_prompt handles errors from underlying functions"""
        # This is mainly to ensure error propagation works correctly
        html_str = '<div>Test</div>'
        result = get_full_prompt(html_str, version='v0')
        assert isinstance(result, str)

    def test_very_long_html_string(self):
        """Test with very long HTML string"""
        html_str = '<div>' + 'Content ' * 1000 + '</div>'
        result = get_full_prompt_long_v0(html_str)
        assert html_str in result
        assert len(result) > len(html_str)

    def test_html_with_unicode_characters(self):
        """Test with HTML containing unicode characters"""
        html_str = f'<div {ITEM_ID_ATTR}="1">中文内容 🎉 测试</div>'
        result = get_full_prompt_long_v0(html_str)
        assert html_str in result

    def test_html_with_unicode_characters_v1(self):
        """Test v1 with HTML containing unicode characters"""
        html_str = f'<div {ITEM_ID_ATTR}="1">中文内容 🎉 测试</div>'
        result = get_full_prompt_long_v1(html_str)
        assert html_str in result

    def test_v2_handles_formatting_errors(self):
        """Test that v2 handles potential formatting errors gracefully"""
        html_str = '{"key": "value"}'
        result = get_full_prompt_long_v2(html_str)
        assert isinstance(result, str)
        assert len(result) > 0

    def test_html_with_unicode_characters_v2(self):
        """Test v2 with HTML containing unicode characters"""
        html_str = f'<div {ITEM_ID_ATTR}="1">中文内容 🎉 测试</div>'
        result = get_full_prompt_long_v2(html_str)
        assert html_str in result


class TestBuildPrompt:
    """Test cases for build_prompt function"""

    def test_build_prompt_success(self):
        """Test successful build_prompt"""
        from mineru_html.base import (MinerUHTMLCase, MinerUHTMLInput,
                                      MinerUHTMLProcessData)
        from mineru_html.process.build_prompt import build_prompt

        input_data = MinerUHTMLInput(raw_html='<html>raw</html>')
        input_case = MinerUHTMLCase(input_data=input_data)
        input_case.process_data = MinerUHTMLProcessData(
            simpled_html=f'<div {ITEM_ID_ATTR}="1">Test</div>',
            map_html='<html>map</html>'
        )

        result = build_prompt(input_case, prompt_version='v0')

        assert isinstance(result, MinerUHTMLCase)
        assert result.case_id == input_case.case_id
        assert result.generate_input is not None
        assert result.generate_input.full_prompt is not None
        assert f'{ITEM_ID_ATTR}="1"' in result.generate_input.full_prompt

    def test_build_prompt_with_missing_process_data(self):
        """Test build_prompt raises error when process_data is missing"""
        from mineru_html.base import MinerUHTMLCase, MinerUHTMLInput
        from mineru_html.exceptions import MinerUHTMLPromptError
        from mineru_html.process.build_prompt import build_prompt

        input_data = MinerUHTMLInput(raw_html='<html>raw</html>')
        input_case = MinerUHTMLCase(input_data=input_data)
        # process_data is None

        with pytest.raises((MinerUHTMLPromptError, AttributeError)):
            build_prompt(input_case, prompt_version='v0')

    def test_build_prompt_with_unsupported_version(self):
        """Test build_prompt with unsupported version"""
        from mineru_html.base import (MinerUHTMLCase, MinerUHTMLInput,
                                      MinerUHTMLProcessData)
        from mineru_html.exceptions import MinerUHTMLPromptError
        from mineru_html.process.build_prompt import build_prompt

        input_data = MinerUHTMLInput(raw_html='<html>raw</html>')
        input_case = MinerUHTMLCase(input_data=input_data)
        input_case.process_data = MinerUHTMLProcessData(
            simpled_html=f'<div {ITEM_ID_ATTR}="1">Test</div>',
            map_html='<html>map</html>'
        )

        with pytest.raises(MinerUHTMLPromptError, match='Unsupported prompt version'):
            build_prompt(input_case, prompt_version='v99')

    def test_build_prompt_preserves_case_id(self):
        """Test that build_prompt preserves case_id"""
        from mineru_html.base import (MinerUHTMLCase, MinerUHTMLInput,
                                      MinerUHTMLProcessData)
        from mineru_html.process.build_prompt import build_prompt

        input_data = MinerUHTMLInput(raw_html='<html>raw</html>')
        input_case = MinerUHTMLCase(input_data=input_data)
        original_case_id = input_case.case_id
        input_case.process_data = MinerUHTMLProcessData(
            simpled_html=f'<div {ITEM_ID_ATTR}="1">Test</div>',
            map_html='<html>map</html>'
        )

        result = build_prompt(input_case, prompt_version='v0')

        assert result.case_id == original_case_id

    def test_build_prompt_sets_case_id_on_error(self):
        """Test that build_prompt sets case_id on MinerUHTMLError"""
        from mineru_html.base import (MinerUHTMLCase, MinerUHTMLInput,
                                      MinerUHTMLProcessData)
        from mineru_html.exceptions import MinerUHTMLPromptError
        from mineru_html.process.build_prompt import build_prompt

        input_data = MinerUHTMLInput(raw_html='<html>raw</html>')
        input_case = MinerUHTMLCase(input_data=input_data)
        original_case_id = input_case.case_id
        input_case.process_data = MinerUHTMLProcessData(
            simpled_html=f'<div {ITEM_ID_ATTR}="1">Test</div>',
            map_html='<html>map</html>'
        )

        with pytest.raises(MinerUHTMLPromptError) as exc_info:
            build_prompt(input_case, prompt_version='invalid')
        assert exc_info.value.case_id == original_case_id
