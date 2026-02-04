# api.py - Cleaned up version
import logging
from dataclasses import dataclass
from functools import partial
from typing import Callable, Dict, List, Literal, Tuple, TypeVar, Union

from mineru_html.base import MinerUHTMLBase, MinerUHTMLCase, MinerUHTMLInput
from mineru_html.exceptions import MinerUHTMLConfigError, MinerUHTMLTypeError
from mineru_html.inference.base_backend import InferenceBackend
from mineru_html.inference.openai_backend import OpenaiAPIInferenceBackend
from mineru_html.inference.vllm_backend import VLLMInferenceBackend
from mineru_html.process import (build_prompt, extract_main_html_fallback,
                                 extract_main_html_single,
                                 get_fallback_handler, parse_result,
                                 simplify_single_input)

ValidSingleInputType = Union[str, MinerUHTMLInput]
ValidInputType = Union[ValidSingleInputType, list[ValidSingleInputType]]


MinerUInType = TypeVar('MinerUInType', bound=MinerUHTMLBase)
MinerUOutType = TypeVar('MinerUOutType', bound=MinerUHTMLBase)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class MinerUHTMLConfig:
    use_fall_back: Literal['trafilatura', 'bypass', 'empty'] = 'trafilatura'
    early_load: bool = True
    prompt_version: str = 'compact'

    def valid(self) -> bool:
        if self.use_fall_back not in ['trafilatura', 'bypass', 'empty']:
            raise MinerUHTMLConfigError('use_fall_back must be "trafilatura", "bypass" or "empty"')
        return True


def convert_input_to_map(input_data: ValidInputType) -> Tuple[Dict[str, MinerUHTMLCase], List[str]]:
    case_list: List[MinerUHTMLCase] = []

    # convert to list if not list
    input_data_list: List[ValidSingleInputType] = input_data if isinstance(input_data, list) else [input_data]

    for input_item in input_data_list:
        if isinstance(input_item, str):
            mineru_case = MinerUHTMLCase(input_data=MinerUHTMLInput(raw_html=input_item))
        elif isinstance(input_item, MinerUHTMLInput):
            mineru_case = MinerUHTMLCase(input_data=input_item)
        else:
            mineru_case = MinerUHTMLCase(input_data=input_item)
            mineru_case.set_error(MinerUHTMLTypeError(f'Invalid input type: {type(input_item)}'))

        case_list.append(mineru_case)

    return {case.case_id: case for case in case_list}, [case.case_id for case in case_list]


def map_function(
    input_case_map: Dict[str, MinerUHTMLCase],
    map_function: Callable[[MinerUHTMLCase], MinerUHTMLCase],
    apply_on_error: bool = False
) -> Dict[str, MinerUHTMLCase]:
    output_case_map = {}
    for k, case in input_case_map.items():
        try:
            if apply_on_error:
                is_apply = case.error is not None
            else:
                is_apply = case.error is None

            if is_apply:
                output_case = map_function(case)
            else:
                output_case = case

        except Exception as e:
            case.set_error(e)
            output_case = case

        output_case_map[k] = output_case

    return output_case_map


class MinerUHTMLGeneric:

    def __init__(self, llm: InferenceBackend, config: MinerUHTMLConfig):
        self.llm = llm
        self.config = config
        self.fallback_handler = get_fallback_handler(config.use_fall_back)
        if self.config.early_load:
            self.llm.setup_llm()

    def process(self, input_data: ValidInputType) -> List[MinerUHTMLCase]:
        case_map, input_keys = convert_input_to_map(input_data)

        # Process to simpled_map
        case_map = map_function(case_map, simplify_single_input)

        # Process to generate_map
        generate_func = partial(build_prompt, prompt_version=self.config.prompt_version)
        case_map = map_function(case_map, generate_func)

        # Process to generate_out_map
        generate_input_map = {k: v.generate_input for k, v in case_map.items() if v.error is None}
        generate_output_map, error_map = self.llm.process(generate_input_map)
        for k, error in error_map.items():
            case_map[k].set_error(error)
        for k, generate_output in generate_output_map.items():
            case_map[k].generate_output = generate_output

        # Process to parse_map
        case_map = map_function(case_map, parse_result)

        # Process to main_map
        case_map = map_function(case_map, extract_main_html_single)

        # handle fallback
        fallback_func = partial(extract_main_html_fallback, fallback_handler=self.fallback_handler)
        case_map = map_function(case_map, fallback_func, apply_on_error=True)

        return [case_map[k] for k in input_keys]


class MinerUHTML(MinerUHTMLGeneric):
    def __init__(self, model_path: str, config: MinerUHTMLConfig = None):
        if config is None:
            config = MinerUHTMLConfig()
        model_init_kwargs = {
            'tensor_parallel_size': 1,
            'gpu_memory_utilization': 0.8,
        }
        llm = VLLMInferenceBackend(
            model_path=model_path,
            max_context_window=32 * 1024,
            response_format=config.prompt_version,
            model_init_kwargs=model_init_kwargs
        )
        super().__init__(llm, config)


class MinerUHTML_OpenAI(MinerUHTMLGeneric):
    def __init__(self, base_url: str, sk: str, model: str, config: MinerUHTMLConfig = None, retry_times: int = 3):
        if config is None:
            config = MinerUHTMLConfig()
        llm = OpenaiAPIInferenceBackend(
            base_url=base_url,
            max_context_window=128 * 1024,
            sk=sk,
            model=model,
            retry_times=retry_times
        )
        llm.response_format = config.prompt_version
        super().__init__(llm, config)
