from mineru_html.constants import ITEM_ID_ATTR
from mineru_html.utils import build_dummy_response, get_all_item_ids


class TestGetAllItemIds:
    """Test cases for get_all_item_ids function"""

    def test_single_item_id(self):
        """Test extracting a single item_id"""
        input_str = f'<div {ITEM_ID_ATTR}="1">Content</div>'
        result = get_all_item_ids(input_str)
        assert result == [1]

    def test_multiple_item_ids(self):
        """Test extracting multiple item_ids"""
        input_str = f'<div {ITEM_ID_ATTR}="1">Content1</div><div {ITEM_ID_ATTR}="2">Content2</div><div {ITEM_ID_ATTR}="3">Content3</div>'
        result = get_all_item_ids(input_str)
        assert result == [1, 2, 3]

    def test_fake_item_id_in_substring(self):
        """Test extracting item_ids with fake item_id in substring of attribute value"""
        input_str = f'<div data_{ITEM_ID_ATTR}="1">Content1</div><div {ITEM_ID_ATTR}="2">Content2</div><div {ITEM_ID_ATTR}="3">Content3</div>'
        result = get_all_item_ids(input_str)
        assert result == [2, 3]

    def test_item_ids_in_different_order(self):
        """Test extracting item_ids that appear in different order"""
        input_str = f'<div {ITEM_ID_ATTR}="5">Content</div><div {ITEM_ID_ATTR}="2">Content</div><div {ITEM_ID_ATTR}="8">Content</div>'
        result = get_all_item_ids(input_str)
        assert result == [5, 2, 8]

    def test_item_ids_with_large_numbers(self):
        """Test extracting item_ids with large numbers"""
        input_str = f'<div {ITEM_ID_ATTR}="1000">Content</div><div {ITEM_ID_ATTR}="9999">Content</div>'
        result = get_all_item_ids(input_str)
        assert result == [1000, 9999]

    def test_item_ids_with_zero(self):
        """Test extracting item_id with zero"""
        input_str = f'<div {ITEM_ID_ATTR}="0">Content</div>'
        result = get_all_item_ids(input_str)
        assert result == [0]

    def test_no_item_ids(self):
        """Test with string containing no item_ids"""
        input_str = '<div>Content without item_id</div>'
        result = get_all_item_ids(input_str)
        assert result == []

    def test_empty_string(self):
        """Test with empty string"""
        input_str = ''
        result = get_all_item_ids(input_str)
        assert result == []

    def test_item_ids_with_whitespace(self):
        """Test extracting item_ids with whitespace around"""
        input_str = f'  <div {ITEM_ID_ATTR}="1">Content</div>  <div {ITEM_ID_ATTR}="2">Content</div>  '  # noqa: E221, E222
        result = get_all_item_ids(input_str)
        assert result == [1, 2]

    def test_item_ids_with_other_attributes(self):
        """Test extracting item_ids when elements have other attributes"""
        input_str = f'<div class="test" {ITEM_ID_ATTR}="1" id="mydiv">Content</div><div {ITEM_ID_ATTR}="2" style="color:red">Content</div>'
        result = get_all_item_ids(input_str)
        assert result == [1, 2]

    def test_item_ids_in_nested_elements(self):
        """Test extracting item_ids from nested elements"""
        input_str = f'<div><div {ITEM_ID_ATTR}="1">Nested</div></div><div {ITEM_ID_ATTR}="2">Outer</div>'
        result = get_all_item_ids(input_str)
        assert result == [1, 2]

    def test_item_ids_with_single_quotes(self):
        """Test that item_ids with single quotes are not matched (only double quotes)"""
        input_str = f"<div {ITEM_ID_ATTR}='1'>Content</div>"
        result = get_all_item_ids(input_str)
        assert result == []

    def test_item_ids_with_mixed_quotes(self):
        """Test extracting item_ids with double quotes in mixed quote context"""
        input_str = f'<div {ITEM_ID_ATTR}="1">Content</div><div {ITEM_ID_ATTR}=\'2\'>Content</div>'
        result = get_all_item_ids(input_str)
        assert result == [1]  # Only the double-quoted one should match

    def test_item_ids_with_leading_zeros(self):
        """Test extracting item_ids with leading zeros"""
        input_str = f'<div {ITEM_ID_ATTR}="01">Content</div><div {ITEM_ID_ATTR}="007">Content</div>'
        result = get_all_item_ids(input_str)
        assert result == [1, 7]  # Leading zeros are removed when converting to int

    def test_item_ids_in_complex_html(self):
        """Test extracting item_ids from complex HTML structure"""
        input_str = f"""
        <html>
            <head><title>Test</title></head>
            <body>
            <div {ITEM_ID_ATTR}="1">Section 1</div>
            <div class="container">
                <p {ITEM_ID_ATTR}="2">Paragraph</p>
                <span {ITEM_ID_ATTR}="3">Span</span>
            </div>
            <footer {ITEM_ID_ATTR}="4">Footer</footer>
            </body>
        </html>
        """  # noqa: E221, E222
        result = get_all_item_ids(input_str)
        assert result == [1, 2, 3, 4]

    def test_item_ids_with_duplicates(self):
        """Test extracting item_ids when same id appears multiple times"""
        input_str = f'<div {ITEM_ID_ATTR}="1">Content1</div><div {ITEM_ID_ATTR}="2">Content2</div><div {ITEM_ID_ATTR}="1">Content3</div>'
        result = get_all_item_ids(input_str)
        assert result == [1, 2, 1]  # Duplicates should be preserved

    def test_item_ids_with_non_numeric_value(self):
        """Test that non-numeric values in item_id attribute are handled"""
        # This should not match the pattern since it requires digits
        input_str = f'<div {ITEM_ID_ATTR}="abc">Content</div>'
        result = get_all_item_ids(input_str)
        assert result == []

    def test_item_ids_with_partial_match(self):
        """Test that partial matches are not extracted"""
        input_str = f'<div {ITEM_ID_ATTR}="123abc">Content</div>'
        result = get_all_item_ids(input_str)
        # The pattern requires digits only, so "123abc" won't match
        assert result == []

    def test_item_ids_with_negative_numbers(self):
        """Test extracting item_ids that look like negative numbers (but pattern only matches digits)"""
        input_str = f'<div {ITEM_ID_ATTR}="-1">Content</div>'
        result = get_all_item_ids(input_str)
        # The pattern \d+ only matches positive digits, so "-1" won't match
        assert result == []


class TestBuildDummyResponse:
    """Test cases for build_dummy_response function"""

    def test_empty_list(self):
        """Test building response with empty list"""
        item_ids = []
        result = build_dummy_response(item_ids, 'v0')
        assert result == '{}'

    def test_single_item_id(self):
        """Test building response with single item_id"""
        item_ids = [1]
        result = build_dummy_response(item_ids, 'v0')
        assert result == '{ "1":"other"}'

    def test_multiple_item_ids(self):
        """Test building response with multiple item_ids"""
        item_ids = [1, 2, 3]
        result = build_dummy_response(item_ids, 'v0')
        assert result == '{ "1":"other", "2":"other", "3":"other"}'

    def test_large_item_ids(self):
        """Test building response with large item_ids"""
        item_ids = [1000, 9999, 12345]
        result = build_dummy_response(item_ids, 'v0')
        assert result == '{ "1000":"other", "9999":"other", "12345":"other"}'

    def test_item_ids_with_zero(self):
        """Test building response with zero"""
        item_ids = [0]
        result = build_dummy_response(item_ids, 'v0')
        assert result == '{ "0":"other"}'

    def test_item_ids_in_different_order(self):
        """Test building response preserves item_ids order"""
        item_ids = [5, 2, 8, 1]
        result = build_dummy_response(item_ids, 'v0')
        assert result == '{ "5":"other", "2":"other", "8":"other", "1":"other"}'

    def test_item_ids_with_duplicates(self):
        """Test building response with duplicate item_ids"""
        item_ids = [1, 2, 1, 3]
        result = build_dummy_response(item_ids, 'v0')
        assert result == '{ "1":"other", "2":"other", "1":"other", "3":"other"}'

    def test_single_item_no_comma(self):
        """Test that single item response has no comma"""
        item_ids = [42]
        result = build_dummy_response(item_ids, 'v0')
        assert result == '{ "42":"other"}'
        assert result.count(',') == 0

    def test_multiple_items_comma_separation(self):
        """Test that multiple items are comma-separated correctly"""
        item_ids = [1, 2, 3]
        result = build_dummy_response(item_ids, 'v0')
        # Should have 2 commas (one less than number of items)
        assert result.count(',') == 2
        assert ' "1":"other",' in result
        assert ' "2":"other",' in result

    def test_last_item_no_comma(self):
        """Test that last item in multiple items has no trailing comma"""
        item_ids = [1, 2, 3]
        result = build_dummy_response(item_ids, 'v0')
        # Last item should not have a comma after it
        assert not result.endswith(',}')
        assert result.endswith('}')
        assert ' "3":"other"}' in result

    def test_json_structure(self):
        """Test that output is valid JSON-like structure"""
        item_ids = [1, 2, 3]
        result = build_dummy_response(item_ids, 'v0')
        assert result.startswith('{')
        assert result.endswith('}')
        assert ' "1":"other"' in result
        assert ' "2":"other"' in result
        assert ' "3":"other"' in result

    def test_all_items_have_other_value(self):
        """Test that all items have "other" as value"""
        item_ids = [1, 2, 3, 4, 5]
        result = build_dummy_response(item_ids, 'v0')
        # Count occurrences of "other"
        assert result.count('"other"') == len(item_ids)

    def test_item_ids_as_strings_in_output(self):
        """Test that item_ids are converted to strings in output"""
        item_ids = [123, 456]
        result = build_dummy_response(item_ids, 'v0')
        assert ' "123"' in result
        assert ' "456"' in result

    def test_sequential_item_ids(self):
        """Test building response with sequential item_ids"""
        item_ids = list(range(1, 6))  # [1, 2, 3, 4, 5]
        result = build_dummy_response(item_ids, 'v0')
        assert result == '{ "1":"other", "2":"other", "3":"other", "4":"other", "5":"other"}'

    def test_non_sequential_item_ids(self):
        """Test building response with non-sequential item_ids"""
        item_ids = [10, 5, 20, 1]
        result = build_dummy_response(item_ids, 'v0')
        assert result == '{ "10":"other", "5":"other", "20":"other", "1":"other"}'

    def test_very_large_list(self):
        """Test building response with a very large list of item_ids"""
        item_ids = list(range(1, 101))  # 100 items
        result = build_dummy_response(item_ids, 'v0')
        assert result.startswith('{')
        assert result.endswith('}')
        # Should have 99 commas (one less than number of items)
        assert result.count(',') == 99
        # Should have 100 "other" values
        assert result.count('"other"') == 100
        # Check first and last items
        assert ' "1":"other",' in result
        assert ' "100":"other"}' in result

    def test_special_case_two_items(self):
        """Test building response with exactly two items"""
        item_ids = [1, 2]
        result = build_dummy_response(item_ids, 'v0')
        assert result == '{ "1":"other", "2":"other"}'
        # Should have exactly one comma
        assert result.count(',') == 1

    def test_spaces_before_keys(self):
        """Test that there are spaces before each key"""
        item_ids = [1, 2, 3]
        result = build_dummy_response(item_ids, 'v0')
        # Each key should be preceded by a space
        assert ' "1":"other"' in result
        assert ' "2":"other"' in result
        assert ' "3":"other"' in result

    def test_opening_brace_format(self):
        """Test that opening brace is followed by a space"""
        item_ids = [1]
        result = build_dummy_response(item_ids, 'v0')
        # Should start with '{ ' (opening brace and space)
        assert result.startswith('{ ')

    def test_empty_list_compact(self):
        """Test compact response with empty list"""
        item_ids = []
        result = build_dummy_response(item_ids, 'compact')
        assert result == ''

    def test_single_item_id_compact(self):
        """Test compact response with single item_id"""
        item_ids = [1]
        result = build_dummy_response(item_ids, 'compact')
        assert result == '1other'

    def test_multiple_item_ids_compact(self):
        """Test compact response with multiple item_ids"""
        item_ids = [1, 2, 3]
        result = build_dummy_response(item_ids, 'compact')
        assert result == '1other2other3other'

    def test_compact_preserves_order(self):
        """Test compact response preserves item_ids order"""
        item_ids = [5, 2, 8, 1]
        result = build_dummy_response(item_ids, 'compact')
        assert result == '5other2other8other1other'
