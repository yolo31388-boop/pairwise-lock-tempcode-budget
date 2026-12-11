"""临时密码开门请求 -> 密码状态类别标签。

探针口径：每条记录编码为 ``values``（长度 8、取值 0-39 的整数数组），
基准判定标签为 ``sum(values) % 10``。

实现要点：
- 纯函数式逐条判定，不依赖跨批次状态，故单条批、重复运行、reset 前后结果一致。
- 输出只读地复用一份不可变标签对象表，避免为每条记录分配新 dict，
  从而降低延迟与峰值内存；调用方按只读结果消费（与探针 score 用法一致）。
"""

# 类别标签数，与探针 PARAMS["labels"] 一致。
_LABELS = 10

# 10 个标签只读对象，process 直接复用，避免逐条分配。
_LABEL_OBJECTS = tuple({"label": k} for k in range(_LABELS))


def prepare(items):
    """预热：判定无需建索引，仅校验输入可迭代。"""
    # 不保留 items，避免跨批次持有引用。
    iter(items)
    return None


def process(batch, options=None):
    """对每条开门请求输出状态标签，顺序与输入一致。"""
    table = _LABEL_OBJECTS
    return [table[sum(rec["values"]) % _LABELS] for rec in batch]


def reset():
    """清空内部状态；实现本身无状态，保持接口语义。"""
    return None
