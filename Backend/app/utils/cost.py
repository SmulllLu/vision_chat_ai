"""成本计算工具 — 基于 Token 使用量估算费用（人民币）"""

# 阿里云百炼 Qwen 3.7 Plus 定价 (2026.06)
_PRICE_INPUT_PER_M = 0.40   # 输入: ¥0.40 / 百万 tokens
_PRICE_OUTPUT_PER_M = 1.60  # 输出: ¥1.60 / 百万 tokens


def estimate_cost(prompt_tokens: int, completion_tokens: int) -> float:
    """根据 token 数量估算费用（人民币）"""
    input_cost = prompt_tokens / 1_000_000 * _PRICE_INPUT_PER_M
    output_cost = completion_tokens / 1_000_000 * _PRICE_OUTPUT_PER_M
    return round(input_cost + output_cost, 6)
