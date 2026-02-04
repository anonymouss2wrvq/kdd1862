# implementations/transformers_api.py
from typing import Any, Dict, Optional

from transformers import AutoTokenizer

from mineru_html.api import MinerUHTMLConfig, MinerUHTMLGeneric
from mineru_html.inference.factory import create_transformers_backend


class MinerUHTML_Transformers(MinerUHTMLGeneric):
    """MinerUHTML implementation with Transformers backend"""

    def __init__(
        self,
        model_path: str,
        config: MinerUHTMLConfig = None,
        tokenizer: Optional[AutoTokenizer] = None,
        model_init_kwargs: Optional[Dict[str, Any]] = None,
        model_gen_kwargs: Optional[Dict[str, Any]] = None
    ):
        if config is None:
            config = MinerUHTMLConfig()

        # Create Transformers backend
        if model_init_kwargs is None:
            model_init_kwargs = {
                'device_map': 'auto',
                'dtype': 'auto',
            }

        llm = create_transformers_backend(
            model_path=model_path,
            max_context_window=32 * 1024,
            tokenizer=tokenizer,
            model_init_kwargs=model_init_kwargs,
            model_gen_kwargs=model_gen_kwargs
        )

        super().__init__(llm, config)
