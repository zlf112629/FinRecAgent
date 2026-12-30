"""冒烟测试：确认包可导入且入口函数行为符合预期。"""

import pytest

from finrecagent import main


def test_main_prints_greeting(capsys: pytest.CaptureFixture[str]) -> None:
    """入口函数应打印约定的问候语。"""
    main()
    assert capsys.readouterr().out.strip() == "Hello from finrecagent!"
