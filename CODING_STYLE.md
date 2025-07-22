# 项目编码与风格指南

本文档旨在为本项目的开发提供一套统一的编码规范、命名约定和风格指南。遵循这些规则有助于保持代码库的清晰、一致和可维护性。

## 1. 文件和目录命名

- **文件/模块命名**: **必须** 使用全小写的 **蛇形命名法 (snake_case)**。文件名应清晰地反映其内容。
  - :white_check_mark: **正确**: `card_agent.py`, `chat_session.py`, `utils.py`
  - :x: **错误**: `cardAgent.py`, `ChatSession.py`, `my_utils.py`

- **目录/包命名**: **必须** 使用全小写的 **蛇形命名法 (snake_case)**。
  - :white_check_mark: **正确**: `agents`, `tools`, `chat_history`
  - :x: **错误**: `Agents`, `myTools`

## 2. 代码命名约定

我们遵循 [PEP 8](https://www.python.org/dev/peps/pep-0008/) 的标准命名约定。

- **类名 (Classes)**: **必须** 使用 **大驼峰命名法 (UpperCamelCase / PascalCase)**。
  - :white_check_mark: **正确**: `class CardAgent:`, `class ToolInterface:`
  - :x: **错误**: `class card_agent:`, `class toolInterface:`

- **函数和方法 (Functions & Methods)**: **必须** 使用全小写的 **蛇形命名法 (snake_case)**。
  - :white_check_mark: **正确**: `def run(self, user_input):`, `def send_message(message):`
  - :x: **错误**: `def Run(self, userInput):`, `def sendMessage(message):`

- **变量 (Variables)**: **必须** 使用全小写的 **蛇形命名法 (snake_case)**。
  - :white_check_mark: **正确**: `user_input = "..."`, `max_loops = 5`
  - :x: **错误**: `userInput = "..."`, `MaxLoops = 5`

- **常量 (Constants)**: **必须** 使用全大写的 **蛇形命名法 (SNAKE_CASE)**。常量应在模块的顶层定义。
  - :white_check_mark: **正确**: `SYSTEM_PROMPT = "..."`, `MAX_RETRIES = 3`
  - :x: **错误**: `system_prompt = "..."`, `maxRetries = 3`

## 3. 代码风格与格式化

- **代码格式化**: 项目统一使用 **Black** 作为代码格式化工具。在提交代码前，请确保已对修改过的文件运行 Black。
  ```bash
  # 安装 Black
  pip install black

  # 格式化整个项目
  black .
  ```

- **代码检查 (Linting)**: 项目使用 **Ruff** 作为 Linter，它能快速检查出代码中的风格问题和潜在错误。
  ```bash
  # 安装 Ruff
  pip install ruff

  # 检查整个项目
  ruff check .
  ```

- **行长度**: 每行代码的最大长度不应超过 **88个字符**（Black 的默认值）。

## 4. 文档字符串 (Docstrings)

- 所有模块、类、函数和方法都 **必须** 有文档字符串。
- 文档字符串 **必须** 使用三个双引号 `"""..."""`。
- 我们采用 **Google Python 风格的文档字符串**。它清晰、易读，并且易于解析。

  **示例:**
  ```python
  def run(self, user_input: str) -> str:
      """执行ReAct循环来响应用户输入。

      这是一个多行示例，展示了如何描述函数的行为、参数和返回值。

      Args:
          user_input (str): 用户的请求或指令。

      Returns:
          str: Agent生成的最终答案，通常是卡牌内容。
      """
      # ... 函数实现 ...
  ```

## 5. 导入 (Imports)

- 导入语句应始终放在文件的顶部，仅在模块注释和文档字符串之后。
- 导入应按以下顺序分组：
  1.  标准库导入 (e.g., `os`, `re`, `typing`)
  2.  第三方库导入 (e.g., `langchain_google_genai`)
  3.  本项目内部的本地应用导入 (e.g., `from agents.agent import BaseAgent`)
- 在每个分组之间留一个空行。
