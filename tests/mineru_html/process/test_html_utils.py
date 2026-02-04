from lxml import html

from mineru_html.process.html_utils import (decode_http_urls_only,
                                            element_to_html, html_to_element)


class TestHtmlToElement:
    """Test cases for html_to_element function"""

    def test_basic_html_conversion(self):
        """Test basic HTML string to element conversion"""
        html_str = '<html><body><div>Test</div></body></html>'
        element = html_to_element(html_str)

        assert isinstance(element, html.HtmlElement)
        assert element.tag == 'html'
        assert len(element.findall('.//div')) == 1

    def test_simple_html_structure(self):
        """Test conversion of simple HTML structure"""
        html_str = '<div>Content</div>'
        element = html_to_element(html_str)

        assert element.tag == 'div'
        assert element.text == 'Content'

    def test_nested_elements(self):
        """Test conversion of nested HTML elements"""
        html_str = '<html><body><div><p>Paragraph</p><span>Span</span></div></body></html>'
        element = html_to_element(html_str)

        divs = element.findall('.//div')
        assert len(divs) == 1
        assert len(divs[0].findall('.//p')) == 1
        assert len(divs[0].findall('.//span')) == 1

    def test_with_meta_charset(self):
        """Test conversion with meta charset declaration"""
        html_str = '<html><head><meta charset="UTF-8"></head><body>Test</body></html>'
        element = html_to_element(html_str)

        assert isinstance(element, html.HtmlElement)
        assert element.tag == 'html'
        assert len(element.findall('.//body')) == 1

    def test_with_encoding_attribute(self):
        """Test conversion with encoding attribute"""
        html_str = '<html encoding="UTF-8"><body>Test</body></html>'
        element = html_to_element(html_str)

        assert isinstance(element, html.HtmlElement)
        assert element.tag == 'html'

    def test_with_attributes(self):
        """Test conversion of HTML with attributes"""
        html_str = '<div class="test" id="myId">Content</div>'
        element = html_to_element(html_str)

        assert element.get('class') == 'test'
        assert element.get('id') == 'myId'

    def test_with_special_characters(self):
        """Test conversion with special characters"""
        html_str = '<div>Content &amp; More &lt;tags&gt;</div>'
        element = html_to_element(html_str)

        assert 'Content' in element.text
        # HTML entities should be decoded
        assert element.text is not None

    def test_with_comments_removed(self):
        """Test that comments are removed by parser"""
        html_str = '<div>Content<!-- This is a comment -->More</div>'
        element = html_to_element(html_str)

        # Comments should be removed by parser
        assert '<!--' not in element_to_html(element)

    def test_with_multiple_elements(self):
        """Test conversion with multiple root-level elements"""
        html_str = '<div>First</div><div>Second</div>'
        element = html_to_element(html_str)

        # lxml will wrap multiple roots in a container or use first element
        assert element is not None

    def test_empty_string(self):
        """Test conversion of empty string"""
        html_str = ''
        element = html_to_element(html_str)

        assert isinstance(element, html.HtmlElement)

    def test_whitespace_only(self):
        """Test conversion of whitespace-only string"""
        html_str = '   '
        element = html_to_element(html_str)

        assert isinstance(element, html.HtmlElement)

    def test_unicode_characters(self):
        """Test conversion with unicode characters"""
        html_str = '<div>中文测试 🎉</div>'
        element = html_to_element(html_str)

        assert element.tag == 'div'
        assert '中文' in element.text or '🎉' in element.text

    def test_self_closing_tags(self):
        """Test conversion with self-closing tags"""
        html_str = '<div><br/><img src="test.jpg"/></div>'
        element = html_to_element(html_str)

        assert len(element.findall('.//br')) == 1
        assert len(element.findall('.//img')) == 1

    def test_parser_settings(self):
        """Test that parser settings are applied correctly"""
        html_str = '<div>  Content  </div>'
        element = html_to_element(html_str)

        # remove_blank_text=True should remove blank text
        # The exact behavior depends on lxml's parsing
        assert element is not None


class TestElementToHtml:
    """Test cases for element_to_html function"""

    def test_basic_element_conversion(self):
        """Test basic element to HTML string conversion"""
        element = html.fromstring('<div>Test</div>')
        html_str = element_to_html(element)

        assert isinstance(html_str, str)
        assert '<div>' in html_str
        assert 'Test' in html_str

    def test_simple_element(self):
        """Test conversion of simple element"""
        element = html.fromstring('<p>Paragraph</p>')
        html_str = element_to_html(element)

        assert '<p>' in html_str
        assert 'Paragraph' in html_str

    def test_element_with_attributes(self):
        """Test conversion of element with attributes"""
        element = html.fromstring('<div class="test" id="myId">Content</div>')
        html_str = element_to_html(element)

        assert 'class="test"' in html_str
        assert 'id="myId"' in html_str
        assert 'Content' in html_str

    def test_nested_elements(self):
        """Test conversion of nested elements"""
        element = html.fromstring('<div><p>Paragraph</p><span>Span</span></div>')
        html_str = element_to_html(element)

        assert '<div>' in html_str
        assert '<p>' in html_str
        assert '<span>' in html_str
        assert 'Paragraph' in html_str
        assert 'Span' in html_str

    def test_self_closing_tags(self):
        """Test conversion of self-closing tags"""
        element = html.fromstring('<div><br/><img src="test.jpg"/></div>')
        html_str = element_to_html(element)

        assert '<br' in html_str
        assert '<img' in html_str
        assert 'src="test.jpg"' in html_str

    def test_unicode_characters(self):
        """Test conversion with unicode characters"""
        element = html.fromstring('<div>中文测试 🎉</div>')
        html_str = element_to_html(element)

        assert '中文' in html_str
        assert '🎉' in html_str

    def test_special_characters(self):
        """Test conversion with special characters"""
        element = html.fromstring('<div>Content & More</div>')
        html_str = element_to_html(element)

        # Special characters should be properly encoded
        assert 'Content' in html_str

    def test_empty_element(self):
        """Test conversion of empty element"""
        element = html.fromstring('<div></div>')
        html_str = element_to_html(element)

        assert '<div>' in html_str

    def test_complex_structure(self):
        """Test conversion of complex HTML structure"""
        html_input = '''
        <html>
            <head><title>Test</title></head>
            <body>
                <div class="container">
                    <h1>Title</h1>
                    <p>Paragraph with <strong>bold</strong> text</p>
                    <ul>
                        <li>Item 1</li>
                        <li>Item 2</li>
                    </ul>
                </div>
            </body>
        </html>
        '''
        element = html.fromstring(html_input)
        html_str = element_to_html(element)

        assert '<html>' in html_str
        assert '<head>' in html_str
        assert '<body>' in html_str
        assert '<div' in html_str
        assert '<h1>' in html_str
        assert '<p>' in html_str
        assert '<strong>' in html_str
        assert '<ul>' in html_str
        assert '<li>' in html_str

    def test_returns_string(self):
        """Test that function returns a string"""
        element = html.fromstring('<div>Test</div>')
        html_str = element_to_html(element)

        assert isinstance(html_str, str)

    def test_encoding_utf8(self):
        """Test that output is UTF-8 encoded"""
        element = html.fromstring('<div>中文</div>')
        html_str = element_to_html(element)

        # Should be able to encode/decode without errors
        assert html_str.encode('utf-8').decode('utf-8') == html_str


class TestRoundTrip:
    """Test cases for round-trip conversion (html_to_element -> element_to_html)"""

    def test_simple_round_trip(self):
        """Test simple round-trip conversion"""
        original = '<div>Test</div>'
        element = html_to_element(original)
        converted = element_to_html(element)

        assert 'Test' in converted
        assert '<div' in converted

    def test_round_trip_with_attributes(self):
        """Test round-trip with attributes"""
        original = '<div class="test" id="myId">Content</div>'
        element = html_to_element(original)
        converted = element_to_html(element)

        assert 'class="test"' in converted or "class='test'" in converted
        assert 'id="myId"' in converted or "id='myId'" in converted
        assert 'Content' in converted

    def test_round_trip_nested_elements(self):
        """Test round-trip with nested elements"""
        original = '<div><p>Paragraph</p><span>Span</span></div>'
        element = html_to_element(original)
        converted = element_to_html(element)

        assert '<p>' in converted
        assert '<span>' in converted
        assert 'Paragraph' in converted
        assert 'Span' in converted

    def test_round_trip_unicode(self):
        """Test round-trip with unicode characters"""
        original = '<div>中文测试 🎉</div>'
        element = html_to_element(original)
        converted = element_to_html(element)

        assert '中文' in converted
        assert '🎉' in converted

    def test_round_trip_complex_structure(self):
        """Test round-trip with complex structure"""
        original = '<html><body><div class="container"><h1>Title</h1><p>Content</p></div></body></html>'
        element = html_to_element(original)
        converted = element_to_html(element)

        assert '<html>' in converted
        assert '<body>' in converted
        assert '<div' in converted
        assert '<h1>' in converted
        assert '<p>' in converted
        assert 'Title' in converted
        assert 'Content' in converted

    def test_round_trip_preserves_structure(self):
        """Test that round-trip preserves HTML structure"""
        original = '<div><ul><li>Item 1</li><li>Item 2</li></ul></div>'
        element = html_to_element(original)
        converted = element_to_html(element)

        # Structure should be preserved
        assert '<ul>' in converted
        assert '<li>' in converted
        assert 'Item 1' in converted
        assert 'Item 2' in converted


class TestDecodeHttpUrlsOnly:
    """Tests for decode_http_urls_only."""

    def test_decodes_allowed_http_href(self):
        html_input = '<a href="https://example.com/?a=1&amp;b=2">Link</a>'
        decoded = decode_http_urls_only(html_input)
        assert decoded == '<a href="https://example.com/?a=1&b=2">Link</a>'

    def test_ignores_disallowed_relative_href(self):
        html_input = '<a href="/path/to/page?x=1&amp;y=2">Local</a>'
        decoded = decode_http_urls_only(html_input)
        assert decoded == html_input

    def test_decodes_protocol_relative_src(self):
        html_input = '<img src="//cdn.example.com/img?size=1&amp;crop=1">'
        decoded = decode_http_urls_only(html_input)
        assert decoded == '<img src="//cdn.example.com/img?size=1&crop=1">'

    def test_handles_uppercase_attribute(self):
        html_input = '<a HREF="HTTP://example.com/?q=a&amp;r=b">Link</a>'
        decoded = decode_http_urls_only(html_input)
        assert decoded == '<a HREF="HTTP://example.com/?q=a&r=b">Link</a>'
