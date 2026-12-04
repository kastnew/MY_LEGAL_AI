"""Registry các chiến lược thử nghiệm cho GraphFilterPostProcessor (KG2RAG).

Khi viết thêm phương án mới ở graph_builder.py, grouping.py hoặc selector.py,
đăng ký vào các dict dưới đây để bật/tắt qua tên chiến lược.
"""

from typing import Any, Callable, Dict

from util.kg_strategies.graph_builder import GRAPH_STRATEGIES
from util.kg_strategies.grouping import GROUP_STRATEGIES
from util.kg_strategies.selector import SELECT_STRATEGIES

StrategyFn = Callable[..., Any]

__all__: list[str] = [
    "GRAPH_STRATEGIES",
    "GROUP_STRATEGIES",
    "SELECT_STRATEGIES",
    "StrategyFn",
]
