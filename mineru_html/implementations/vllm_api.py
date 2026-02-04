# implementations/vllm_api.py
from mineru_html.api import MinerUHTMLConfig, MinerUHTMLGeneric
from mineru_html.inference.factory import create_vllm_backend


class MinerUHTML(MinerUHTMLGeneric):
    """MinerUHTML implementation with VLLM backend"""

    def __init__(self, model_path: str, config: MinerUHTMLConfig = None):
        if config is None:
            config = MinerUHTMLConfig()

        # Create VLLM backend
        model_init_kwargs = {
            'tensor_parallel_size': 1,
            'gpu_memory_utilization': 0.8,
        }

        llm = create_vllm_backend(
            model_path=model_path,
            response_format=config.prompt_version,
            max_context_window=32 * 1024,
            model_init_kwargs=model_init_kwargs
        )

        super().__init__(llm, config)
