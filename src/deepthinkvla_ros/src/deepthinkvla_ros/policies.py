from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, Optional

import numpy as np


@dataclass
class PolicyOutput:
    """Standardized action container.

    - left/right: np.ndarray shape (7,) in [rad]*6 + [meter] for gripper
    """

    left: np.ndarray
    right: np.ndarray


class BasePolicy:
    """A minimal policy interface.

    Your DeepThinkVLA eval wrapper can implement the same interface:
    - reset()
    - act(obs: dict) -> PolicyOutput
    """

    def reset(self) -> None:
        return None

    def act(self, obs: Dict[str, Any]) -> PolicyOutput:
        raise NotImplementedError


class ZeroPolicy(BasePolicy):
    """Keeps both arms at 0 rad, gripper closed."""

    def act(self, obs: Dict[str, Any]) -> PolicyOutput:
        left = np.zeros(7, dtype=np.float32)
        right = np.zeros(7, dtype=np.float32)
        return PolicyOutput(left=left, right=right)


class HoldStatePolicy(BasePolicy):
    """Holds current joint states (pass-through from observations)."""

    def __init__(self, default_gripper: float = 0.0):
        self.default_gripper = float(default_gripper)

    def act(self, obs: Dict[str, Any]) -> PolicyOutput:
        left = np.array(obs.get("left_joint", np.zeros(7)), dtype=np.float32).copy()
        right = np.array(obs.get("right_joint", np.zeros(7)), dtype=np.float32).copy()

        if left.shape[0] < 7:
            left = np.pad(left, (0, 7 - left.shape[0]))
        if right.shape[0] < 7:
            right = np.pad(right, (0, 7 - right.shape[0]))

        if not np.isfinite(left[6]):
            left[6] = self.default_gripper
        if not np.isfinite(right[6]):
            right[6] = self.default_gripper

        return PolicyOutput(left=left[:7], right=right[:7])


class CallablePolicy(BasePolicy):
    """Wrap an arbitrary Python callable as a policy.

    This is the easiest way to "plug in" your existing deepthinkvla eval code without
    changing this repo:

    - Provide a function path in ROS param: policy_kwargs.fn_path: "pkg.mod:fn"
    - The function signature should be: fn(obs: dict) -> dict or PolicyOutput
      - If dict: {"left": [7 floats], "right": [7 floats]} (np/py list ok)
    """

    def __init__(self, fn_path: str):
        if ":" not in fn_path:
            raise ValueError('fn_path must be like "some.module:callable_name"')
        module_name, fn_name = fn_path.split(":", 1)
        mod = __import__(module_name, fromlist=[fn_name])
        self._fn = getattr(mod, fn_name)

    def act(self, obs: Dict[str, Any]) -> PolicyOutput:
        out = self._fn(obs)
        if isinstance(out, PolicyOutput):
            return out
        if not isinstance(out, dict) or "left" not in out or "right" not in out:
            raise ValueError('callable must return PolicyOutput or dict with keys "left"/"right"')
        left = np.asarray(out["left"], dtype=np.float32)
        right = np.asarray(out["right"], dtype=np.float32)
        return PolicyOutput(left=left, right=right)


def make_policy(import_path: str, kwargs: Optional[Dict[str, Any]] = None) -> BasePolicy:
    """Dynamic policy factory.

    import_path format: "some.module:ClassName"
    """

    if kwargs is None:
        kwargs = {}

    if ":" not in import_path:
        raise ValueError('policy_class must be like "some.module:ClassName"')

    module_name, cls_name = import_path.split(":", 1)
    mod = __import__(module_name, fromlist=[cls_name])
    cls = getattr(mod, cls_name)
    return cls(**kwargs)


