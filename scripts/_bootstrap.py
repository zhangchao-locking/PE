# 逐行说明：启用延迟注解解析，让类型提示在运行时保持轻量。
from __future__ import annotations

# 逐行说明：导入当前模块需要的依赖，用于影像读写、处理、报告或命令行控制。
import sys
# 逐行说明：导入当前模块需要的依赖，用于影像读写、处理、报告或命令行控制。
from pathlib import Path


# 逐行说明：计算并保存 ROOT，作为后续步骤使用的中间状态。
ROOT = Path(__file__).resolve().parents[1]
# 逐行说明：计算并保存 SRC，作为后续步骤使用的中间状态。
SRC = ROOT / "src"
# 逐行说明：根据当前状态进入条件分支，防止无效流程继续执行。
if str(SRC) not in sys.path:
    # 逐行说明：执行当前语句，推进已经校验过的处理流程。
    sys.path.insert(0, str(SRC))
