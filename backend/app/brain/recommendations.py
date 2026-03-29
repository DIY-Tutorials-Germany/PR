"""Recommendation engine — rule-based triggers and LLM-generated insights."""

import numpy as np
import structlog

logger = structlog.stdlib.get_logger()


RULES = [
    {
        "check": "attention_early_drop",
        "category": "attention",
        "severity": "critical",
        "title": "Attention drops in the first 5 seconds",
        "description": (
            "Viewers are losing focus within the first 5 seconds. "
            "Consider a stronger visual hook or pattern interrupt in your opening."
        ),
    },
    {
        "check": "attention_sustained_drop",
        "category": "attention",
        "severity": "warning",
        "title": "Sustained attention drop detected",
        "description": (
            "Attention drops by more than 20% for an extended period. "
            "Add a visual or narrative change to re-engage viewers at this point."
        ),
    },
    {
        "check": "cognitive_overload",
        "category": "cognitive_load",
        "severity": "critical",
        "title": "Cognitive overload detected",
        "description": (
            "Content complexity exceeds comfortable processing levels. "
            "Simplify the message, reduce on-screen text, or slow the pacing."
        ),
    },
    {
        "check": "weak_emotion_opening",
        "category": "emotion",
        "severity": "warning",
        "title": "Low emotional engagement in opening",
        "description": (
            "The first 10 seconds lack emotional triggers. "
            "Add a music swell, personal story, or surprising visual to hook viewers."
        ),
    },
    {
        "check": "low_decision_score",
        "category": "decision",
        "severity": "critical",
        "title": "Weak decision intent before call-to-action",
        "description": (
            "Decision-making areas are not sufficiently activated before the CTA. "
            "Add an emotional hook or urgency signal 3-5 seconds before your call-to-action."
        ),
    },
    {
        "check": "low_memory_encoding",
        "category": "memory",
        "severity": "warning",
        "title": "Low memorability score",
        "description": (
            "Content may not be memorable enough. "
            "Consider adding a distinctive visual, unexpected element, or stronger narrative arc."
        ),
    },
    {
        "check": "strong_emotion_peak",
        "category": "emotion",
        "severity": "info",
        "title": "Strong emotional peak detected",
        "description": (
            "This moment generates a strong emotional response. "
            "Consider using it as a key frame, thumbnail, or ad preview moment."
        ),
    },
]


def generate_recommendations(analysis_result: dict) -> list[dict]:
    """Generate rule-based recommendations from analysis results.

    Args:
        analysis_result: Output from compute_full_analysis().

    Returns:
        List of recommendation dicts with category, severity, title, description.
    """
    recommendations = []
    attention = np.array(analysis_result.get("attention_curve", []))
    emotion = np.array(analysis_result.get("emotion_curve", []))
    cognitive_load = np.array(analysis_result.get("cognitive_load_curve", []))
    memory_score = analysis_result.get("memory_score", 50)
    decision_score = analysis_result.get("decision_score", 50)

    for rule in RULES:
        check = rule["check"]
        triggered = False
        timestamp_ms = None

        if check == "attention_early_drop" and len(attention) > 15:
            # Check if attention drops below 40 within first 15 frames (~5s at 3fps)
            if np.any(attention[:15] < 40):
                triggered = True
                idx = int(np.argmax(attention[:15] < 40))
                timestamp_ms = idx * 333

        elif check == "attention_sustained_drop" and len(attention) > 10:
            # Sliding window: check for >20pt drop sustained over 10 frames
            for i in range(10, len(attention)):
                if attention[i - 10] - attention[i] > 20:
                    triggered = True
                    timestamp_ms = i * 333
                    break

        elif check == "cognitive_overload" and len(cognitive_load) > 0:
            # Check for cognitive load > 85 sustained for > 5 frames
            high_load = cognitive_load > 85
            if len(high_load) > 5:
                for i in range(5, len(high_load)):
                    if np.all(high_load[i - 5 : i]):
                        triggered = True
                        timestamp_ms = (i - 5) * 333
                        break

        elif check == "weak_emotion_opening" and len(emotion) > 30:
            if np.mean(emotion[:30]) < 30:
                triggered = True

        elif check == "low_decision_score":
            if decision_score < 40:
                triggered = True

        elif check == "low_memory_encoding":
            if memory_score < 35:
                triggered = True

        elif check == "strong_emotion_peak" and len(emotion) > 0:
            if np.max(emotion) > 80:
                triggered = True
                timestamp_ms = int(np.argmax(emotion)) * 333

        if triggered:
            rec = {
                "category": rule["category"],
                "severity": rule["severity"],
                "title": rule["title"],
                "description": rule["description"],
            }
            if timestamp_ms is not None:
                rec["timestamp_ms"] = timestamp_ms
            recommendations.append(rec)

    # Sort: critical first, then warning, then info
    severity_order = {"critical": 0, "warning": 1, "info": 2}
    recommendations.sort(key=lambda r: severity_order.get(r["severity"], 3))

    logger.info("recommendations_generated", count=len(recommendations))
    return recommendations
