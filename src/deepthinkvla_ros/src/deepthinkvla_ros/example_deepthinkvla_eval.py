"""
示例：把你的 deepthinkvla eval 推理循环接进 ROS。

你可以把本文件当作“最小改动适配层”，然后在 launch 里配置：

  policy_class: deepthinkvla_ros.policies:CallablePolicy
  policy_kwargs:
    fn_path: deepthinkvla_ros.example_deepthinkvla_eval:infer_step

约定：
- 输入 obs 是一个 dict（见 double_piper_policy_node.py），至少包含：
  - obs["left_joint"]  shape (7,)  [rad]*6 + [m] gripper
  - obs["right_joint"] shape (7,)  [rad]*6 + [m] gripper
- 输出需要是：
  - {"left": [7 floats], "right": [7 floats]}
"""

from __future__ import annotations

from typing import Any, Dict

import numpy as np


# 你也可以做成“带状态”的 evaluator：在模块级缓存模型对象（避免每步重复加载）。
_MODEL = None


def _lazy_load_model():
    global _MODEL
    if _MODEL is not None:
        return _MODEL

    # TODO: 在这里加载你的 deepthinkvla 模型/权重
    # 例如（伪代码）：
    # from deepthinkvla.eval import load_model
    # _MODEL = load_model("/path/to/ckpt", device="cuda:0")
    _MODEL = "TODO"
    return _MODEL


def infer_step(obs: Dict[str, Any]) -> Dict[str, Any]:
    """每个控制周期调用一次：obs -> action。

    这里给一个“保持当前姿态”的默认实现，便于先跑通 ROS 链路。
    """

    _lazy_load_model()

    left = np.array(obs["left_joint"], dtype=np.float32).copy()
    right = np.array(obs["right_joint"], dtype=np.float32).copy()

    # TODO: 用你的 deepthinkvla 输出替换这里：
    # action = _MODEL.act(obs) -> left/right

    return {"left": left, "right": right}


