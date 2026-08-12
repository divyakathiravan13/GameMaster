"""
memory/importance.py — Rule-based importance scoring for memory events
"""

def score_importance(description: str, tags: list[str]) -> float:
    """
    Scores the importance of a memory event from 0.0 to 1.0.
    - 0.0: Trivial (e.g. looking around, standard movement).
    - 0.5: Mildly important (e.g. entering a new zone, examining a puzzle).
    - 1.0: Crucial state changes (e.g. taking a key, solving a puzzle).
    """
    desc_lower = description.lower()
    
    # 1. State changes and key pickups (Importance: 1.0)
    if "key" in desc_lower or "take" in desc_lower or "pickup" in desc_lower or "obtain" in desc_lower:
        return 1.0
        
    # 2. Combat / Danger / Quest actions (Importance: 0.8)
    if any(tag in tags for tag in ["combat", "quest_complete", "death", "damage"]):
        return 0.8
        
    # 3. Dialogue or discovering secrets (Importance: 0.5)
    if "discover" in desc_lower or "secret" in desc_lower or "talk" in desc_lower or "dialogue" in tags:
        return 0.5
        
    # 4. Default exploration / Movement (Importance: 0.1)
    return 0.1
