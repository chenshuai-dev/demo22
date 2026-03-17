import math
def calculate(expression: str) -> str:
    """
    计算数学表达式，如 "3.5 * 2 + 1"
    """
    # 允许使用 math 模块中的函数（如 sqrt, sin 等）
    allowed = {k: v for k, v in math.__dict__.items() if not k.startswith('__')}
    # 额外添加一些常用内置函数
    allowed.update({'abs': abs, 'round': round})
    try:
        # 安全地计算表达式，禁用内置函数 __builtins__ 来降低风险
        result = eval(expression, {"__builtins__": {}}, allowed)
        return f"{expression} = {result}"
    except Exception as e:
        return f"计算错误: {e}"
