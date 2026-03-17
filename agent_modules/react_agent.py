import json
import re
import os
from langchain_community.chat_models import ChatZhipuAI
from langchain_core.messages import HumanMessage

class ReActAgent:
    def __init__(self, tools, model="glm-4", temperature=0.0):
        self.tools = {tool.name: tool for tool in tools}
        self.llm = ChatZhipuAI(
            model=model,
            temperature=temperature,
            api_key=os.environ.get('ZHIPUAI_API_KEY')
        )
        self.max_iterations = 10

    def run(self, user_input):
        messages = [
            {"role": "system", "content": self._system_prompt()},
            {"role": "user", "content": f"请严格按照格式调用工具来回答问题：{user_input}"}
        ]
        print("=== 系统提示词 ===")
        print(self._system_prompt())
        for i in range(self.max_iterations):
            response = self.llm.invoke([HumanMessage(content=messages[-1]["content"])])
            content = response.content
            print(f"\n🔍 第 {i+1} 轮思考:\n{content}\n")

            # 检查最终答案
            final_match = re.search(r"<final_answer>(.*?)</final_answer>", content, re.DOTALL)
            if final_match:
                return final_match.group(1).strip()

            # --- 解析行动 ---
            tool_name = None
            tool_input = None

            # 1. 标准 JSON 格式
            json_match = re.search(r'\{.*"tool".*"input".*\}', content, re.DOTALL)
            if json_match:
                try:
                    action = json.loads(json_match.group(0))
                    tool_name = action.get("tool")
                    tool_input = action.get("input")
                except:
                    pass

            # 2. <tool:name> 标签
            if not tool_name:
                tag_match = re.search(r'<tool:(\w+)>(.*?)</tool:\1>', content, re.DOTALL)
                if tag_match:
                    tool_name = tag_match.group(1)
                    inner = tag_match.group(2).strip()
                    try:
                        inner_json = json.loads(inner)
                        if "city" in inner_json:
                            tool_input = inner_json["city"]
                        elif "input" in inner_json:
                            tool_input = inner_json["input"]
                        else:
                            for v in inner_json.values():
                                if isinstance(v, str):
                                    tool_input = v
                                    break
                    except:
                        tool_input = inner

            # 3. Action: 行
            if not tool_name:
                for line in content.split('\n'):
                    if line.strip().startswith("Action:"):
                        action_str = line.split("Action:", 1)[1].strip()
                        try:
                            action = json.loads(action_str)
                            tool_name = action.get("tool")
                            tool_input = action.get("input")
                        except:
                            parts = action_str.split(':', 1)
                            if len(parts) == 2:
                                tool_name = parts[0].strip()
                                tool_input = parts[1].strip()
                        break

            # 4. 代码块中的表达式（针对你的输出）
            if not tool_name:
                # 匹配 ```python ... ``` 或 ```...``` 中的 print(表达式) 或直接表达式
                code_match = re.search(r'```(?:python)?\s*(?:print\()?([0-9+\-*/.\s]+?)(?:\))?\s*```', content, re.DOTALL)
                if code_match:
                    expr = code_match.group(1).strip()
                    # 简单验证是否为数学表达式
                    if re.match(r'^[0-9+\-*/.\s]+$', expr):
                        tool_name = "Calculator"
                        tool_input = expr

            # 如果解析到工具，执行
            if tool_name and tool_input:
                # 工具名标准化
                tool_name_lower = tool_name.lower()
                if tool_name_lower in ["weather", "weather_tool", "天气"]:
                    tool_name = "Weather"
                elif tool_name_lower in ["calculator", "calc", "计算器", "math_calculator"]:
                    tool_name = "Calculator"

                if tool_name in self.tools:
                    observation = self.tools[tool_name].func(tool_input)
                    print(f"🛠️ 行动: {tool_name}({tool_input}) -> {observation}")
                    messages.append({"role": "user", "content": f"观察结果: {observation}"})
                    continue
                else:
                    print(f"⚠️ 未知工具: {tool_name}")

            # 如果没找到任何行动，直接返回内容（可能是最终答案）
            print("⚠️ 模型未按格式输出，尝试直接返回内容作为答案")
            return content.strip()

        return "达到最大迭代次数，未得到最终答案。"

    def _system_prompt(self):
        tool_descriptions = "\n".join([
            f"- {tool.name}: {tool.description}" for tool in self.tools.values()
        ])
        return f"""你是一个必须使用工具的助手。**所有问题都必须通过调用工具解决，绝不能直接回答。**

可用工具：
{tool_descriptions}

请严格按照以下两步流程执行：

**第一步：输出一个JSON对象，指定要调用的工具和输入。**
- 对于天气查询，必须输出例如：{{"tool": "Weather", "input": "武汉"}}
- 对于数学计算，必须输出例如：{{"tool": "Calculator", "input": "3+2"}}
**不要输出任何其他文字，只输出这个JSON。**

**第二步：你会收到工具返回的观察结果，然后输出最终答案。**
最终答案格式：<final_answer>你的答案</final_answer>

**重要规则**：
- 任何天气查询（如“武汉天气”）必须调用 Weather 工具，绝不能提供建议或替代方案。
- 任何数学计算（如 3+2）必须调用 Calculator 工具，绝对不能在回答中自行计算。
- 工具名必须严格使用 "Weather" 或 "Calculator"。
- 收到观察结果后，必须用 <final_answer> 包裹最终答案。

**错误示例（绝对禁止）**：
- 用户：武汉天气
- ❌ 错误输出：建议使用天气应用
- ✅ 正确输出：{{"tool": "Weather", "input": "武汉"}}
- 用户：3+2
- ❌ 错误输出：5
- ✅ 正确输出：{{"tool": "Calculator", "input": "3+2"}}
"""