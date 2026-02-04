import pytest

from mineru_html.base import (MinerUHTMLCase, MinerUHTMLGenerateInput,
                              MinerUHTMLGenerateOutput, MinerUHTMLInput,
                              MinerUHTMLOutput, MinerUHTMLParseResult,
                              MinerUHTMLProcessData)
from mineru_html.exceptions import MinerUHTMLError


class TestMinerUHTMLGenerateInput:
    """Test cases for MinerUHTMLGenerateInput class"""

    def test_init_with_required_only(self):
        """Test creating an instance with only required parameter"""
        input_obj = MinerUHTMLGenerateInput(full_prompt='Test prompt')
        assert input_obj.full_prompt == 'Test prompt'
        assert input_obj.uid is not None
        assert isinstance(input_obj.uid, str)

    def test_model_validate(self):
        """Test creating instance from dictionary using model_validate"""
        data = {
            'full_prompt': 'Test prompt'
        }
        input_obj = MinerUHTMLGenerateInput.model_validate(data)
        assert input_obj.full_prompt == 'Test prompt'
        assert input_obj.uid is not None
        assert isinstance(input_obj.uid, str)

    def test_model_validate_missing_required_field(self):
        """Test model_validate raises ValidationError when required field is missing"""
        data = {}
        with pytest.raises(Exception):  # Pydantic ValidationError
            MinerUHTMLGenerateInput.model_validate(data)

    def test_model_dump(self):
        """Test converting instance to dictionary"""
        input_obj = MinerUHTMLGenerateInput(full_prompt='Test prompt')
        result = input_obj.model_dump()
        assert result['full_prompt'] == 'Test prompt'
        assert 'full_prompt' in result
        assert 'uid' in result
        assert isinstance(result['uid'], str)

    def test_round_trip_conversion(self):
        """Test converting to dict and back maintains data integrity"""
        original = MinerUHTMLGenerateInput(full_prompt='Test prompt')
        dict_repr = original.model_dump()
        restored = MinerUHTMLGenerateInput.model_validate(dict_repr)
        assert restored.full_prompt == original.full_prompt
        assert restored.uid == original.uid

    def test_empty_string_values(self):
        """Test handling of empty string values"""
        input_obj = MinerUHTMLGenerateInput(full_prompt='')
        assert input_obj.full_prompt == ''
        assert input_obj.uid is not None
        assert isinstance(input_obj.uid, str)

        result = input_obj.model_dump()
        assert result['full_prompt'] == ''
        assert 'uid' in result
        assert isinstance(result['uid'], str)


class TestMinerUHTMLGenerateOutput:
    """Test cases for MinerUHTMLGenerateOutput class"""

    def test_init_with_required_only(self):
        """Test creating an instance with only required parameter"""
        output_obj = MinerUHTMLGenerateOutput(response='Test response')
        assert output_obj.response == 'Test response'
        assert output_obj.uid is not None
        assert isinstance(output_obj.uid, str)

    def test_model_validate(self):
        """Test creating instance from dictionary using model_validate"""
        data = {
            'response': 'Test response',
        }
        output_obj = MinerUHTMLGenerateOutput.model_validate(data)
        assert output_obj.response == 'Test response'
        assert output_obj.uid is not None
        assert isinstance(output_obj.uid, str)

    def test_model_validate_missing_required_field(self):
        """Test model_validate raises ValidationError when required field is missing"""
        data = {}
        with pytest.raises(Exception):  # Pydantic ValidationError
            MinerUHTMLGenerateOutput.model_validate(data)

    def test_model_dump(self):
        """Test converting instance to dictionary"""
        output_obj = MinerUHTMLGenerateOutput(response='Test response')
        result = output_obj.model_dump()
        assert result['response'] == 'Test response'
        assert 'response' in result
        assert 'uid' in result
        assert isinstance(result['uid'], str)

    def test_round_trip_conversion(self):
        """Test converting to dict and back maintains data integrity"""
        original = MinerUHTMLGenerateOutput(response='Test response')
        dict_repr = original.model_dump()
        restored = MinerUHTMLGenerateOutput.model_validate(dict_repr)
        assert restored.response == original.response
        assert restored.uid == original.uid

    def test_empty_string_values(self):
        """Test handling of empty string values"""
        output_obj = MinerUHTMLGenerateOutput(response='')
        assert output_obj.response == ''
        assert output_obj.uid is not None
        assert isinstance(output_obj.uid, str)

        result = output_obj.model_dump()
        assert result['response'] == ''
        assert 'uid' in result
        assert isinstance(result['uid'], str)


class TestMinerUHTMLProcessData:
    """Test cases for MinerUHTMLProcessData class"""

    def test_init_with_required_only(self):
        """Test creating an instance with only required parameters"""
        process_data = MinerUHTMLProcessData(
            simpled_html='<div>Simplified HTML</div>',
            map_html='<div>Map HTML</div>'
        )
        assert process_data.simpled_html == '<div>Simplified HTML</div>'
        assert process_data.map_html == '<div>Map HTML</div>'
        assert process_data.uid is not None
        assert isinstance(process_data.uid, str)

    def test_model_validate(self):
        """Test creating instance from dictionary using model_validate"""
        data = {
            'simpled_html': '<div>Simplified HTML</div>',
            'map_html': '<div>Map HTML</div>'
        }
        process_data = MinerUHTMLProcessData.model_validate(data)
        assert process_data.simpled_html == '<div>Simplified HTML</div>'
        assert process_data.map_html == '<div>Map HTML</div>'
        assert process_data.uid is not None
        assert isinstance(process_data.uid, str)

    def test_model_validate_missing_required_field(self):
        """Test model_validate raises ValidationError when required field is missing"""
        # Missing simpled_html
        data1 = {
            'map_html': '<div>Map HTML</div>'
        }
        with pytest.raises(Exception):  # Pydantic ValidationError
            MinerUHTMLProcessData.model_validate(data1)

        # Missing map_html
        data2 = {
            'simpled_html': '<div>Simplified HTML</div>'
        }
        with pytest.raises(Exception):  # Pydantic ValidationError
            MinerUHTMLProcessData.model_validate(data2)

    def test_model_validate_empty_dict(self):
        """Test model_validate raises ValidationError when dictionary is empty"""
        data = {}
        with pytest.raises(Exception):  # Pydantic ValidationError
            MinerUHTMLProcessData.model_validate(data)

    def test_model_dump(self):
        """Test converting instance to dictionary"""
        process_data = MinerUHTMLProcessData(
            simpled_html='<div>Simplified HTML</div>',
            map_html='<div>Map HTML</div>'
        )
        result = process_data.model_dump()
        assert result['simpled_html'] == '<div>Simplified HTML</div>'
        assert result['map_html'] == '<div>Map HTML</div>'
        assert 'simpled_html' in result
        assert 'map_html' in result
        assert 'uid' in result
        assert isinstance(result['uid'], str)

    def test_round_trip_conversion(self):
        """Test converting to dict and back maintains data integrity"""
        original = MinerUHTMLProcessData(
            simpled_html='<div>Simplified HTML</div>',
            map_html='<div>Map HTML</div>'
        )
        dict_repr = original.model_dump()
        restored = MinerUHTMLProcessData.model_validate(dict_repr)
        assert restored.simpled_html == original.simpled_html
        assert restored.map_html == original.map_html
        assert restored.uid == original.uid

    def test_empty_string_values(self):
        """Test handling of empty string values"""
        process_data = MinerUHTMLProcessData(
            simpled_html='',
            map_html=''
        )
        assert process_data.simpled_html == ''
        assert process_data.map_html == ''
        assert process_data.uid is not None
        assert isinstance(process_data.uid, str)

        result = process_data.model_dump()
        assert result['simpled_html'] == ''
        assert result['map_html'] == ''
        assert 'uid' in result
        assert isinstance(result['uid'], str)

    def test_large_html_content(self):
        """Test handling of large HTML content"""
        large_html = '<html><body>' + '<div>Content</div>' * 1000 + '</body></html>'
        process_data = MinerUHTMLProcessData(
            simpled_html=large_html,
            map_html=large_html
        )
        assert len(process_data.simpled_html) > 10000
        assert len(process_data.map_html) > 10000

        result = process_data.model_dump()
        assert len(result['simpled_html']) > 10000
        assert len(result['map_html']) > 10000

    def test_special_characters_in_html(self):
        """Test handling of special characters in HTML content"""
        special_html = '<html><body>&lt;script&gt;alert("XSS")&lt;/script&gt;</body></html>'
        process_data = MinerUHTMLProcessData(
            simpled_html=special_html,
            map_html=special_html
        )
        assert process_data.simpled_html == special_html
        assert process_data.map_html == special_html

        result = process_data.model_dump()
        assert result['simpled_html'] == special_html
        assert result['map_html'] == special_html

    def test_multiline_html_content(self):
        """Test handling of multiline HTML content"""
        multiline_html = """<html>
<body>
    <div>Line 1</div>
    <div>Line 2</div>
    <div>Line 3</div>
</body>
</html>"""
        process_data = MinerUHTMLProcessData(
            simpled_html=multiline_html,
            map_html=multiline_html
        )
        assert '\n' in process_data.simpled_html
        assert process_data.simpled_html == multiline_html

        result = process_data.model_dump()
        assert result['simpled_html'] == multiline_html
        assert '\n' in result['simpled_html']


class TestMinerUHTMLInput:
    """Test cases for MinerUHTMLInput class"""

    def test_init_with_required_only(self):
        """Test creating an instance with only required parameter"""
        input_obj = MinerUHTMLInput(raw_html='<html><body>Raw HTML</body></html>')
        assert input_obj.raw_html == '<html><body>Raw HTML</body></html>'
        assert input_obj.uid is not None
        assert isinstance(input_obj.uid, str)

    def test_model_validate(self):
        """Test creating instance from dictionary using model_validate"""
        data = {
            'raw_html': '<html><body>Raw HTML</body></html>'
        }
        input_obj = MinerUHTMLInput.model_validate(data)
        assert input_obj.raw_html == '<html><body>Raw HTML</body></html>'
        assert input_obj.uid is not None
        assert isinstance(input_obj.uid, str)

    def test_model_validate_missing_required_field(self):
        """Test model_validate raises ValidationError when required field is missing"""
        data = {}
        with pytest.raises(Exception):  # Pydantic ValidationError
            MinerUHTMLInput.model_validate(data)

    def test_model_dump(self):
        """Test converting instance to dictionary"""
        input_obj = MinerUHTMLInput(raw_html='<html><body>Raw HTML</body></html>')
        result = input_obj.model_dump()
        assert result['raw_html'] == '<html><body>Raw HTML</body></html>'
        assert 'raw_html' in result
        assert 'uid' in result
        assert isinstance(result['uid'], str)

    def test_round_trip_conversion(self):
        """Test converting to dict and back maintains data integrity"""
        original = MinerUHTMLInput(raw_html='<html><body>Raw HTML</body></html>')
        dict_repr = original.model_dump()
        restored = MinerUHTMLInput.model_validate(dict_repr)
        assert restored.raw_html == original.raw_html
        assert restored.uid == original.uid

    def test_empty_string_values(self):
        """Test handling of empty string values"""
        input_obj = MinerUHTMLInput(raw_html='')
        assert input_obj.raw_html == ''
        assert input_obj.uid is not None
        assert isinstance(input_obj.uid, str)

        result = input_obj.model_dump()
        assert result['raw_html'] == ''
        assert 'uid' in result
        assert isinstance(result['uid'], str)

    def test_large_html_content(self):
        """Test handling of large HTML content"""
        large_html = '<html><body>' + '<div>Content</div>' * 1000 + '</body></html>'
        input_obj = MinerUHTMLInput(raw_html=large_html)
        assert len(input_obj.raw_html) > 10000

        result = input_obj.model_dump()
        assert len(result['raw_html']) > 10000


class TestMinerUHTMLOutput:
    """Test cases for MinerUHTMLOutput class"""

    def test_init_with_required_only(self):
        """Test creating an instance with only required parameter"""
        output_obj = MinerUHTMLOutput(main_html='<html><body>Main HTML</body></html>')
        assert output_obj.main_html == '<html><body>Main HTML</body></html>'
        assert output_obj.uid is not None
        assert isinstance(output_obj.uid, str)

    def test_model_validate(self):
        """Test creating instance from dictionary using model_validate"""
        data = {
            'main_html': '<html><body>Main HTML</body></html>'
        }
        output_obj = MinerUHTMLOutput.model_validate(data)
        assert output_obj.main_html == '<html><body>Main HTML</body></html>'
        assert output_obj.uid is not None
        assert isinstance(output_obj.uid, str)

    def test_model_validate_missing_required_field(self):
        """Test model_validate raises ValidationError when required field is missing"""
        data = {}
        with pytest.raises(Exception):  # Pydantic ValidationError
            MinerUHTMLOutput.model_validate(data)

    def test_model_dump(self):
        """Test converting instance to dictionary"""
        output_obj = MinerUHTMLOutput(main_html='<html><body>Main HTML</body></html>')
        result = output_obj.model_dump()
        assert result['main_html'] == '<html><body>Main HTML</body></html>'
        assert 'main_html' in result
        assert 'uid' in result
        assert isinstance(result['uid'], str)

    def test_round_trip_conversion(self):
        """Test converting to dict and back maintains data integrity"""
        original = MinerUHTMLOutput(main_html='<html><body>Main HTML</body></html>')
        dict_repr = original.model_dump()
        restored = MinerUHTMLOutput.model_validate(dict_repr)
        assert restored.main_html == original.main_html
        assert restored.uid == original.uid

    def test_empty_string_values(self):
        """Test handling of empty string values"""
        output_obj = MinerUHTMLOutput(main_html='')
        assert output_obj.main_html == ''
        assert output_obj.uid is not None
        assert isinstance(output_obj.uid, str)

        result = output_obj.model_dump()
        assert result['main_html'] == ''
        assert 'uid' in result
        assert isinstance(result['uid'], str)

    def test_large_html_content(self):
        """Test handling of large HTML content"""
        large_html = '<html><body>' + '<div>Content</div>' * 1000 + '</body></html>'
        output_obj = MinerUHTMLOutput(main_html=large_html)
        assert len(output_obj.main_html) > 10000

        result = output_obj.model_dump()
        assert len(result['main_html']) > 10000

    def test_special_characters_in_html(self):
        """Test handling of special characters in HTML content"""
        special_html = '<html><body>&lt;script&gt;alert("XSS")&lt;/script&gt;</body></html>'
        output_obj = MinerUHTMLOutput(main_html=special_html)
        assert output_obj.main_html == special_html

        result = output_obj.model_dump()
        assert result['main_html'] == special_html

    def test_multiline_html_content(self):
        """Test handling of multiline HTML content"""
        multiline_html = """<html>
<body>
    <div>Line 1</div>
    <div>Line 2</div>
    <div>Line 3</div>
</body>
</html>"""
        output_obj = MinerUHTMLOutput(main_html=multiline_html)
        assert '\n' in output_obj.main_html
        assert output_obj.main_html == multiline_html

        result = output_obj.model_dump()
        assert result['main_html'] == multiline_html
        assert '\n' in result['main_html']

    def test_complex_html_structure(self):
        """Test handling of complex HTML structure"""
        complex_html = """<html>
<head>
    <title>Test Page</title>
    <meta charset="UTF-8">
    <style>
        body { font-family: Arial; }
    </style>
</head>
<body>
    <header>
        <nav>
            <ul>
                <li><a href="#home">Home</a></li>
                <li><a href="#about">About</a></li>
            </ul>
        </nav>
    </header>
    <main>
        <article>
            <h1>Title</h1>
            <p>Content paragraph</p>
        </article>
    </main>
    <footer>
        <p>&copy; 2024</p>
    </footer>
</body>
</html>"""
        output_obj = MinerUHTMLOutput(main_html=complex_html)
        assert '<html>' in output_obj.main_html
        assert '<head>' in output_obj.main_html
        assert '<body>' in output_obj.main_html

        result = output_obj.model_dump()
        assert '<html>' in result['main_html']
        assert '<head>' in result['main_html']
        assert '<body>' in result['main_html']


class TestMinerUHTMLParseResult:
    """Test cases for MinerUHTMLParseResult class"""

    def test_init_with_required_only(self):
        """Test creating an instance with only required parameter"""
        parse_result = MinerUHTMLParseResult(item_label={'1': 'main', '2': 'header'})
        assert parse_result.item_label == {'1': 'main', '2': 'header'}
        assert parse_result.uid is not None
        assert isinstance(parse_result.uid, str)

    def test_model_validate(self):
        """Test creating instance from dictionary using model_validate"""
        data = {
            'item_label': {'1': 'main', '2': 'header'}
        }
        parse_result = MinerUHTMLParseResult.model_validate(data)
        assert parse_result.item_label == {'1': 'main', '2': 'header'}
        assert parse_result.uid is not None
        assert isinstance(parse_result.uid, str)

    def test_model_validate_missing_required_field(self):
        """Test model_validate raises ValidationError when required field is missing"""
        data = {}
        with pytest.raises(Exception):  # Pydantic ValidationError
            MinerUHTMLParseResult.model_validate(data)

    def test_model_dump(self):
        """Test converting instance to dictionary"""
        parse_result = MinerUHTMLParseResult(item_label={'1': 'main', '2': 'header'})
        result = parse_result.model_dump()
        assert result['item_label'] == {'1': 'main', '2': 'header'}
        assert 'item_label' in result
        assert 'uid' in result
        assert isinstance(result['uid'], str)

    def test_round_trip_conversion(self):
        """Test converting to dict and back maintains data integrity"""
        original = MinerUHTMLParseResult(item_label={'1': 'main', '2': 'header'})
        dict_repr = original.model_dump()
        restored = MinerUHTMLParseResult.model_validate(dict_repr)
        assert restored.item_label == original.item_label
        assert restored.uid == original.uid

    def test_empty_dict_item_label(self):
        """Test handling of empty dict item_label"""
        parse_result = MinerUHTMLParseResult(item_label={})
        assert parse_result.item_label == {}
        assert parse_result.uid is not None

        result = parse_result.model_dump()
        assert result['item_label'] == {}
        assert 'uid' in result

    def test_large_item_label(self):
        """Test handling of large item_label dictionary"""
        large_dict = {str(i): f'label_{i}' for i in range(1000)}
        parse_result = MinerUHTMLParseResult(item_label=large_dict)
        assert len(parse_result.item_label) == 1000
        assert parse_result.item_label['500'] == 'label_500'

        result = parse_result.model_dump()
        assert len(result['item_label']) == 1000


class TestMinerUHTMLCase:
    """Test cases for MinerUHTMLCase class"""

    def test_init_with_input_data(self):
        """Test creating an instance with input_data"""
        input_data = MinerUHTMLInput(raw_html='<html>Test</html>')
        case = MinerUHTMLCase(input_data=input_data)
        assert case.input_data == input_data
        assert case.case_id is not None
        assert isinstance(case.case_id, str)
        assert case.process_data is None
        assert case.generate_input is None
        assert case.generate_output is None
        assert case.parse_result is None
        assert case.output_data is None
        assert case.error is None

    def test_case_id_is_unique(self):
        """Test that each case gets a unique case_id"""
        input_data = MinerUHTMLInput(raw_html='<html>Test</html>')
        case1 = MinerUHTMLCase(input_data=input_data)
        case2 = MinerUHTMLCase(input_data=input_data)
        assert case1.case_id != case2.case_id

    def test_set_error(self):
        """Test set_error method"""
        input_data = MinerUHTMLInput(raw_html='<html>Test</html>')
        case = MinerUHTMLCase(input_data=input_data)
        assert case.error is None

        error = MinerUHTMLError('Test error')
        case.set_error(error)
        assert case.error == error
        assert case.error.message == 'Test error'

    def test_set_error_multiple_times(self):
        """Test setting error multiple times"""
        input_data = MinerUHTMLInput(raw_html='<html>Test</html>')
        case = MinerUHTMLCase(input_data=input_data)

        error1 = MinerUHTMLError('First error')
        case.set_error(error1)
        assert case.error == error1

        error2 = MinerUHTMLError('Second error')
        case.set_error(error2)
        assert case.error == error2

    def test_assign_process_data(self):
        """Test assigning process_data"""
        input_data = MinerUHTMLInput(raw_html='<html>Test</html>')
        case = MinerUHTMLCase(input_data=input_data)
        assert case.process_data is None

        process_data = MinerUHTMLProcessData(
            simpled_html='<div>Simplified</div>',
            map_html='<div>Map</div>'
        )
        case.process_data = process_data
        assert case.process_data == process_data

    def test_assign_generate_input(self):
        """Test assigning generate_input"""
        input_data = MinerUHTMLInput(raw_html='<html>Test</html>')
        case = MinerUHTMLCase(input_data=input_data)
        assert case.generate_input is None

        generate_input = MinerUHTMLGenerateInput(full_prompt='Test prompt')
        case.generate_input = generate_input
        assert case.generate_input == generate_input

    def test_assign_generate_output(self):
        """Test assigning generate_output"""
        input_data = MinerUHTMLInput(raw_html='<html>Test</html>')
        case = MinerUHTMLCase(input_data=input_data)
        assert case.generate_output is None

        generate_output = MinerUHTMLGenerateOutput(response='Test response')
        case.generate_output = generate_output
        assert case.generate_output == generate_output

    def test_assign_parse_result(self):
        """Test assigning parse_result"""
        input_data = MinerUHTMLInput(raw_html='<html>Test</html>')
        case = MinerUHTMLCase(input_data=input_data)
        assert case.parse_result is None

        parse_result = MinerUHTMLParseResult(item_label={'1': 'main'})
        case.parse_result = parse_result
        assert case.parse_result == parse_result

    def test_assign_output_data(self):
        """Test assigning output_data"""
        input_data = MinerUHTMLInput(raw_html='<html>Test</html>')
        case = MinerUHTMLCase(input_data=input_data)
        assert case.output_data is None

        output_data = MinerUHTMLOutput(main_html='<html>Main</html>')
        case.output_data = output_data
        assert case.output_data == output_data

    def test_main_html_property_with_output_data(self):
        """Test main_html property when output_data exists"""
        input_data = MinerUHTMLInput(raw_html='<html>Test</html>')
        case = MinerUHTMLCase(input_data=input_data)
        output_data = MinerUHTMLOutput(main_html='<html>Main Content</html>')
        case.output_data = output_data

        assert case.main_html == '<html>Main Content</html>'

    def test_main_html_property_without_output_data(self):
        """Test main_html property when output_data is None"""
        input_data = MinerUHTMLInput(raw_html='<html>Test</html>')
        case = MinerUHTMLCase(input_data=input_data)
        assert case.output_data is None

        assert case.main_html is None

    def test_main_html_property_returns_none_when_output_data_none(self):
        """Test main_html property returns None when output_data is None"""
        input_data = MinerUHTMLInput(raw_html='<html>Test</html>')
        case = MinerUHTMLCase(input_data=input_data)
        # output_data is None by default

        result = case.main_html
        assert result is None
