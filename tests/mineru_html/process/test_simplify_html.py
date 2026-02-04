import pytest
from lxml import html

from mineru_html.base import (MinerUHTMLCase, MinerUHTMLInput,
                              MinerUHTMLProcessData)
from mineru_html.process.simplify_html import (add_data_uids, build_uid_map,
                                               clean_attributes,
                                               extract_paragraphs,
                                               is_data_table,
                                               is_meaningful_content,
                                               post_process_html,
                                               remove_all_uids,
                                               remove_inline_tags,
                                               remove_specific_elements,
                                               remove_tags,
                                               remove_xml_declaration,
                                               simplify_html, simplify_list,
                                               simplify_single_input,
                                               truncate_html_element_selective)


class TestRemoveXmlDeclaration:
    """Test remove_xml_declaration function"""

    def test_remove_standard_xml_declaration(self):
        """Test removing standard XML declaration"""
        html_str = '<?xml version="1.0" encoding="UTF-8"?><html><body>Test</body></html>'
        result = remove_xml_declaration(html_str)
        assert '<?xml' not in result
        assert '<html><body>Test</body></html>' in result

    def test_remove_xml_declaration_without_question_mark(self):
        """Test removing XML declaration without ending question mark"""
        html_str = '<?xml version="1.0"><html><body>Test</body></html>'
        result = remove_xml_declaration(html_str)
        assert '<?xml' not in result

    def test_no_xml_declaration(self):
        """Test HTML without XML declaration"""
        html_str = '<html><body>Test</body></html>'
        result = remove_xml_declaration(html_str)
        assert result == html_str

    def test_empty_string(self):
        """Test empty string"""
        result = remove_xml_declaration('')
        assert result == ''


class TestPostProcessHtml:
    """Test post_process_html function"""

    def test_normalize_whitespace(self):
        """Test normalizing whitespace characters"""
        html_content = '<div>   Hello    World   </div>'
        result = post_process_html(html_content)
        assert '  ' not in result  # Should not have consecutive spaces

    def test_preserve_tag_content(self):
        """Test preserving tag content"""
        html_content = '<div>Text with\nnewline</div>'
        result = post_process_html(html_content)
        assert '<div>' in result
        assert '</div>' in result

    def test_empty_string(self):
        """Test empty string"""
        result = post_process_html('')
        assert result == ''

    def test_strip_result(self):
        """Test result has leading/trailing whitespace removed"""
        html_content = '   <div>Test</div>   '
        result = post_process_html(html_content)
        assert not result.startswith(' ')
        assert not result.endswith(' ')


class TestAddDataUids:
    """Test add_data_uids function"""

    def test_add_uids_to_all_nodes(self):
        """Test adding data-uid attribute to all nodes"""
        dom = html.fromstring('<html><body><div><p>Test</p></div></body></html>')
        add_data_uids(dom)

        # Check all nodes have data-uid
        for node in dom.iter():
            assert 'data-uid' in node.attrib

    def test_uids_are_unique(self):
        """Test generated UIDs are unique"""
        dom = html.fromstring('<html><body><div><p>Test</p></div></body></html>')
        add_data_uids(dom)

        uids = [node.get('data-uid') for node in dom.iter()]
        assert len(uids) == len(set(uids))  # All UIDs should be unique


class TestRemoveAllUids:
    """Test remove_all_uids function"""

    def test_remove_all_uids(self):
        """Test removing all data-uid attributes"""
        dom = html.fromstring('<html><body><div>Test</div></body></html>')
        add_data_uids(dom)
        remove_all_uids(dom)

        # Check all nodes have no data-uid
        for node in dom.iter():
            assert 'data-uid' not in node.attrib


class TestBuildUidMap:
    """Test build_uid_map function"""

    def test_build_uid_map(self):
        """Test building UID map"""
        dom = html.fromstring('<html><body><div>Test</div></body></html>')
        add_data_uids(dom)
        uid_map = build_uid_map(dom)

        assert isinstance(uid_map, dict)
        assert len(uid_map) > 0
        # Verify mapping correctness
        for uid, node in uid_map.items():
            assert node.get('data-uid') == uid


class TestRemoveTags:
    """Test remove_tags function"""

    def test_remove_script_tags(self):
        """Test removing script tags"""
        dom = html.fromstring('<html><body><script>alert("test")</script><div>Content</div></body></html>')
        remove_tags(dom)

        scripts = dom.xpath('.//script')
        assert len(scripts) == 0
        assert len(dom.xpath('.//div')) == 1

    def test_remove_style_tags(self):
        """Test removing style tags"""
        dom = html.fromstring('<html><head><style>body { color: red; }</style></head><body>Test</body></html>')
        remove_tags(dom)

        styles = dom.xpath('.//style')
        assert len(styles) == 0


class TestIsMeaningfulContent:
    """Test is_meaningful_content function"""

    def test_element_with_text(self):
        """Test element with text"""
        element = html.fromstring('<div>Test content</div>')
        assert is_meaningful_content(element) is True

    def test_element_with_img(self):
        """Test element with image"""
        element = html.fromstring('<div><img src="test.jpg" alt="test"></div>')
        assert is_meaningful_content(element) is True

    def test_empty_element(self):
        """Test empty element"""
        element = html.fromstring('<div></div>')
        assert is_meaningful_content(element) is False

    def test_element_with_nested_content(self):
        """Test element with nested content"""
        element = html.fromstring('<div><p>Nested content</p></div>')
        assert is_meaningful_content(element) is True


class TestRemoveSpecificElements:
    """Test remove_specific_elements function"""

    def test_remove_body_level_match(self):
        dom = html.fromstring('<html><body><div class="nav">hidden</div><p>keep</p></body></html>')
        remove_specific_elements(dom)

        assert len(dom.xpath('//div')) == 0
        paragraphs = dom.xpath('//p')
        assert len(paragraphs) == 1
        assert paragraphs[0].text == 'keep'

    def test_tail_text_preserved_to_previous_sibling(self):
        dom = html.fromstring('<html><body><p>before</p><div class="nav">hidden</div> after</body></html>')
        remove_specific_elements(dom)

        p_node = dom.xpath('//p')[0]
        assert p_node.text == 'before after'
        assert len(dom.xpath('//div')) == 0

    def test_recursive_removal_for_invisible_style(self):
        dom = html.fromstring(
            '<html><body><section><span style="display: none;">hidden</span><b>visible</b></section></body></html>'
        )
        remove_specific_elements(dom)

        assert len(dom.xpath('//span')) == 0
        bold_nodes = dom.xpath('//b')
        assert len(bold_nodes) == 1
        assert bold_nodes[0].text == 'visible'


class TestCleanAttributes:
    """Test clean_attributes function"""

    def test_clean_img_attributes(self):
        """Test cleaning image attributes, keeping src and alt"""
        element = html.fromstring('<img src="test.jpg" alt="Test" class="img-class" id="img-id" data-custom="value">')
        clean_attributes(element)

        assert element.get('src') == 'test.jpg'
        assert element.get('alt') == 'Test'
        assert element.get('class') == 'img-class'
        assert element.get('id') == 'img-id'
        assert element.get('data-custom') is None

    def test_remove_base64_img(self):
        """Test removing base64 images"""
        element = html.fromstring('<img src="data:image/png;base64,iVBORw0KGgo=" alt="Test">')
        clean_attributes(element)

        assert element.get('src') is None
        assert element.get('alt') == 'Test'

    def test_clean_div_attributes(self):
        """Test cleaning div attributes, keeping only class and id"""
        element = html.fromstring('<div class="test" id="test-id" style="color:red" data-attr="value">Content</div>')
        clean_attributes(element)

        assert element.get('class') == 'test'
        assert element.get('id') == 'test-id'
        assert element.get('style') is None
        assert element.get('data-attr') is None


class TestSimplifyList:
    """Test simplify_list function"""

    def test_simplify_ul_list(self):
        """Test simplifying ul list"""
        element = html.fromstring('<ul><li>Item 1</li><li>Item 2</li><li>Item 3</li><li>Item 4</li></ul>')
        simplify_list(element)

        items = list(element.iterchildren())
        # Should only keep first and last, with ellipsis in between
        assert len([item for item in items if item.tag == 'li']) == 2
        assert any(item.text == '...' for item in items if item.tag == 'span')

    def test_simplify_short_list(self):
        """Test short list (no more than 2 items)"""
        element = html.fromstring('<ul><li>Item 1</li><li>Item 2</li></ul>')
        simplify_list(element)

        items = list(element.iterchildren())
        assert len([item for item in items if item.tag == 'li']) == 2

    def test_simplify_dl_list(self):
        """Test simplifying dl list"""
        element = html.fromstring('<dl><dt>Term 1</dt><dd>Def 1</dd><dt>Term 2</dt><dd>Def 2</dd><dt>Term 3</dt><dd>Def 3</dd></dl>')
        simplify_list(element)

        dts = [item for item in element.iterchildren() if item.tag == 'dt']
        assert len(dts) == 2  # First and last group


class TestIsDataTable:
    """Test is_data_table function"""

    def test_table_with_caption(self):
        """Test table with caption"""
        table = html.fromstring('<table><caption>Table Title</caption><tr><td>Data</td></tr></table>')
        assert is_data_table(table) is True

    def test_table_with_colgroup(self):
        """Test table with colgroup"""
        table = html.fromstring('<table><colgroup><col></col></colgroup><tr><td>Data</td></tr></table>')
        assert is_data_table(table) is True

    def test_table_with_role(self):
        """Test table with role="table\""""
        table = html.fromstring('<table role="table"><tr><td>Data</td></tr></table>')
        assert is_data_table(table) is True

    def test_layout_table(self):
        """Test layout table"""
        table = html.fromstring('<table><tr><td><div>Block content</div></td></tr></table>')
        assert is_data_table(table) is False


class TestSimplifyHtml:
    """Test simplify_html function"""

    def test_simple_html(self):
        """Test simple HTML"""
        html_str = '<html><body><div>Test content</div></body></html>'
        simplified, original = simplify_html(html_str)

        assert isinstance(simplified, str)
        assert isinstance(original, str)
        assert 'Test content' in simplified
        assert '<html>' in simplified

    def test_html_with_script(self):
        """Test HTML with script tags"""
        html_str = '<html><head><script>alert("test")</script></head><body><div>Content</div></body></html>'
        simplified, original = simplify_html(html_str)

        assert 'script' not in simplified.lower()
        assert 'Content' in simplified

    def test_html_with_multiple_paragraphs(self):
        """Test HTML with multiple paragraphs"""
        html_str = '<html><body><p>Paragraph 1</p><p>Paragraph 2</p><p>Paragraph 3</p></body></html>'
        simplified, original = simplify_html(html_str)

        assert 'Paragraph 1' in simplified
        assert 'Paragraph 2' in simplified
        assert 'Paragraph 3' in simplified

    def test_html_with_table(self):
        """Test HTML with table"""
        html_str = '<html><body><table><tr><td>Cell 1</td><td>Cell 2</td></tr></table></body></html>'
        simplified, original = simplify_html(html_str)

        assert 'Cell 1' in simplified or 'Cell 2' in simplified

    def test_html_with_list(self):
        """Test HTML with list"""
        html_str = '<html><body><ul><li>Item 1</li><li>Item 2</li></ul></body></html>'
        simplified, original = simplify_html(html_str)

        assert 'Item' in simplified

    def test_empty_html(self):
        """Test empty HTML"""
        html_str = '<html><body></body></html>'
        simplified, original = simplify_html(html_str)

        assert isinstance(simplified, str)
        assert isinstance(original, str)


class TestSimplifySingleInput:
    """Test simplify_single_input function"""

    def test_simple_input(self):
        """Test simple input"""
        input_data = MinerUHTMLInput(
            raw_html='<html><body><div>Test content</div></body></html>'
        )
        input_case = MinerUHTMLCase(input_data=input_data)
        original_case_id = input_case.case_id

        result = simplify_single_input(input_case)

        assert isinstance(result, MinerUHTMLCase)
        assert result.case_id == original_case_id
        assert result.input_data.raw_html == input_data.raw_html
        assert result.process_data is not None
        assert isinstance(result.process_data, MinerUHTMLProcessData)
        assert result.process_data.simpled_html is not None
        assert result.process_data.map_html is not None

    def test_input_with_case_id(self):
        """Test case_id is preserved"""
        input_data = MinerUHTMLInput(
            raw_html='<html><body><p>Content</p></body></html>'
        )
        input_case = MinerUHTMLCase(input_data=input_data)
        original_case_id = input_case.case_id

        result = simplify_single_input(input_case)

        assert result.case_id == original_case_id
        assert result.process_data is not None

    def test_input_with_complex_html(self):
        """Test complex HTML input"""
        input_data = MinerUHTMLInput(
            raw_html='<html><head><style>body { color: red; }</style></head><body><div><p>Paragraph 1</p><p>Paragraph 2</p></div></body></html>'
        )
        input_case = MinerUHTMLCase(input_data=input_data)

        result = simplify_single_input(input_case)

        assert isinstance(result, MinerUHTMLCase)
        assert result.process_data is not None
        assert 'Paragraph' in result.process_data.simpled_html

    def test_input_with_invalid_html(self):
        """Test invalid HTML input (should be able to handle)"""
        input_data = MinerUHTMLInput(
            raw_html='<div>Unclosed tag'
        )
        input_case = MinerUHTMLCase(input_data=input_data)
        # Should be able to handle without throwing exception (because HTMLParser is used for fixing)
        result = simplify_single_input(input_case)
        assert isinstance(result, MinerUHTMLCase)
        assert result.process_data is not None

    def test_input_raises_preprocess_error(self):
        """Test preprocessing error (when Pydantic validation fails)"""
        # Since MinerUHTMLInput is a Pydantic model, raw_html=None will throw validation error when creating object
        # This test verifies that if input data is invalid, it will fail at object creation
        with pytest.raises(Exception):  # Pydantic ValidationError
            _ = MinerUHTMLInput(
                raw_html=None  # type: ignore
            )

    def test_input_preserves_case_id(self):
        """Test case_id is preserved during processing"""
        input_data = MinerUHTMLInput(
            raw_html='<html><body><p>Test</p></body></html>'
        )
        input_case = MinerUHTMLCase(input_data=input_data)
        original_case_id = input_case.case_id

        result = simplify_single_input(input_case)

        assert result.case_id == original_case_id
        assert result is input_case  # Should return the same object

    def test_input_sets_process_data(self):
        """Test process_data is set correctly"""
        input_data = MinerUHTMLInput(
            raw_html='<html><body><div>Content</div></body></html>'
        )
        input_case = MinerUHTMLCase(input_data=input_data)
        assert input_case.process_data is None

        result = simplify_single_input(input_case)

        assert result.process_data is not None
        assert isinstance(result.process_data, MinerUHTMLProcessData)
        assert result.process_data.simpled_html is not None
        assert result.process_data.map_html is not None


class TestRemoveInlineTags:
    """Test remove_inline_tags function"""

    def test_remove_span_tags(self):
        """Test removing span tags"""
        element = html.fromstring('<div><span>Text</span><p>Paragraph</p></div>')
        remove_inline_tags(element)

        spans = element.xpath('.//span')
        assert len(spans) == 0
        assert 'Text' in html.tostring(element, encoding='unicode')

    def test_preserve_img_tags(self):
        """Test preserving img tags"""
        element = html.fromstring('<div><span><img src="test.jpg"></span></div>')
        remove_inline_tags(element)

        # Because it contains img, span should be preserved
        spans = element.xpath('.//span')
        assert len(spans) > 0 or len(element.xpath('.//img')) > 0

    def test_preserve_br_tags(self):
        """Test preserving br tags"""
        element = html.fromstring('<div><span>Text<br>More</span></div>')
        remove_inline_tags(element)

        # Because it contains br, span should be preserved or br is preserved
        assert len(element.xpath('.//br')) > 0 or 'Text' in html.tostring(element, encoding='unicode')


class TestExtractParagraphs:
    """Test extract_paragraphs function"""

    def test_extract_simple_paragraphs(self):
        """Test extracting simple paragraphs"""
        dom = html.fromstring('<html><body><p>Paragraph 1</p><p>Paragraph 2</p></body></html>')
        add_data_uids(dom)
        uid_map = build_uid_map(dom)

        paragraphs = extract_paragraphs(dom, uid_map)

        assert len(paragraphs) > 0
        assert all('html' in p for p in paragraphs)
        assert all('content_type' in p for p in paragraphs)

    def test_extract_paragraphs_with_mixed_content(self):
        """Test extracting paragraphs with mixed content"""
        dom = html.fromstring('<html><body><span>Text with<span>mixed</span><div>inline</div> content</span></body></html>')
        add_data_uids(dom)
        uid_map = build_uid_map(dom)

        paragraphs = extract_paragraphs(dom, uid_map)

        assert len(paragraphs) > 0
        # Should contain mixed type content
        content_types = [p['content_type'] for p in paragraphs]
        assert any(ct in ['mixed', 'inline_elements', 'unwrapped_text'] for ct in content_types)

    def test_inline_with_block_descendant_sets_flag(self):
        """Should mark cc-block-type when inline element contains block-level element."""
        dom = html.fromstring(
            '<html><body><ul><li><span><div>block</div></span></li></ul></body></html>'
        )
        add_data_uids(dom)
        uid_map = build_uid_map(dom)

        extract_paragraphs(dom, uid_map)

        span = dom.xpath('//span')[0]
        assert span.get('cc-block-type') == 'true'

    def test_no_block_tags_do_not_set_flag(self):
        """Content within no_block_tags does not trigger block-level marking."""
        dom = html.fromstring(
            '<html><body><span><math><mi>x</mi></math></span></body></html>'
        )
        add_data_uids(dom)
        uid_map = build_uid_map(dom)

        extract_paragraphs(dom, uid_map)

        span = dom.xpath('//span')[0]
        assert span.get('cc-block-type') is None


class TestTruncateHtmlElementSelective:
    """Test truncate_html_element_selective function"""

    def test_truncates_basic_text_with_ellipsis(self):
        element = html.fromstring('<div>abcdef</div>')
        truncate_html_element_selective(element, max_length=3)
        result = html.tostring(element, encoding='unicode')

        assert '<div>abc...' in result
        assert 'abcdef' not in result

    def test_respects_excluded_tags_and_counts_tail(self):
        element = html.fromstring('<div>aaa<code>bbbb</code>ccc</div>')
        truncate_html_element_selective(element, max_length=4, exclude_tags={'code'})
        result = html.tostring(element, encoding='unicode')

        assert '<code>bbbb</code>' in result  # Code block content should not be truncated
        assert 'ccc' not in result            # Tail should be truncated and ellipsis appended
        assert 'c...' in result

    def test_removes_following_siblings_after_truncation(self):
        element = html.fromstring('<div><p>aaaa</p><p>bbbb</p><p>cccc</p></div>')
        truncate_html_element_selective(element, max_length=2)
        result = html.tostring(element, encoding='unicode')

        assert '<p>aa...</p>' in result
        assert 'bbbb' not in result
        assert 'cccc' not in result

    def test_returns_unchanged_when_under_limit(self):
        element = html.fromstring('<div>abc<code>de</code></div>')
        truncate_html_element_selective(element, max_length=5, exclude_tags={'code'})
        result = html.tostring(element, encoding='unicode')

        assert result == '<div>abc<code>de</code></div>'
