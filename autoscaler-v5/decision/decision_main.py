from __future__ import annotations
from typing import Dict, Any

from decision.rules import decide_action


def make_decision(
    config: Dict[str, Any],
    predicted_qps: float,
    features: Dict[str, Any],   # v3新增
    current_replicas: int,
    state: Dict[str, Any],
) -> Dict[str, Any]:
    action, target_replicas, reason, updated_state = decide_action(
        config=config,
        predicted_qps=predicted_qps,
        features=features,   # v3新增
        current_replicas=current_replicas,
        state=state,
    )

    return {
        "predicted_qps": predicted_qps,
        "current_replicas": current_replicas,
        "target_replicas": target_replicas,
        "action": action,
        "reason": reason,
        "updated_state": updated_state,
    }