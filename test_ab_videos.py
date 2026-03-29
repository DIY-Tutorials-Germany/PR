#!/usr/bin/env python3
"""A/B Test: Compare two YouTube videos through the Neurolytics pipeline.

Simulates two contrasting content types:
  A) Emotional/Inspirational ad (e.g. Apple "Think Different")
  B) Logical/Informational product review (e.g. Samsung Galaxy tech specs)

Uses the brain interpretation layer with custom voxel patterns that
realistically model how each content type activates different brain regions.
"""

import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "backend"))

import numpy as np
from app.brain.interpreter import compute_full_analysis
from app.brain.recommendations import generate_recommendations
from app.brain.regions import BRAIN_REGIONS, get_all_region_activations


def generate_emotional_content_voxels(duration_seconds: int = 30, fps: int = 3) -> np.ndarray:
    """Simulate voxel activations for emotional/inspirational content.

    Characteristics:
    - Strong amygdala activation (emotional salience)
    - High hippocampus (memorable, personal stories)
    - Moderate prefrontal (some cognitive engagement)
    - Pulsing visual cortex (dynamic cinematography)
    - Music-driven auditory cortex bursts
    """
    T = duration_seconds * fps
    rng = np.random.default_rng(seed=111)
    voxels = np.zeros((T, 70_000), dtype=np.float32)
    t = np.linspace(0, 1, T)

    # Visual cortex: dynamic, high-contrast cinematography
    visual = 0.5 + 0.3 * np.sin(2 * np.pi * t * 6) + 0.15 * np.sin(2 * np.pi * t * 13)
    voxels[:, 0:10_000] = np.tile(visual[:, None], (1, 10_000))
    voxels[:, 0:10_000] += rng.normal(0, 0.06, (T, 10_000))

    # Auditory cortex: music swells, emotional sound design
    audio = 0.3 + 0.35 * np.sin(2 * np.pi * t * 2) ** 2
    # Crescendo effect
    audio *= (0.5 + 0.5 * t)
    voxels[:, 10_000:18_000] = np.tile(audio[:, None], (1, 8_000))
    voxels[:, 10_000:18_000] += rng.normal(0, 0.05, (T, 8_000))

    # Prefrontal cortex: moderate (not heavy analytical processing)
    pfc = 0.25 + 0.15 * t + 0.1 * np.sin(2 * np.pi * t * 3)
    voxels[:, 18_000:28_000] = np.tile(pfc[:, None], (1, 10_000))
    voxels[:, 18_000:28_000] += rng.normal(0, 0.05, (T, 10_000))

    # AMYGDALA: STRONG — emotional peaks, personal stories, inspiration
    # Multiple emotional peaks throughout
    amy = 0.35 + 0.45 * np.exp(-((t - 0.2)**2) / 0.01)  # early emotional hook
    amy += 0.5 * np.exp(-((t - 0.5)**2) / 0.015)          # mid-point climax
    amy += 0.55 * np.exp(-((t - 0.85)**2) / 0.01)         # finale emotional peak
    amy += 0.1 * np.sin(2 * np.pi * t * 4)                 # emotional undulation
    voxels[:, 28_000:34_000] = np.tile(amy[:, None], (1, 6_000))
    voxels[:, 28_000:34_000] += rng.normal(0, 0.07, (T, 6_000))

    # HIPPOCAMPUS: HIGH — memorable imagery, novelty, personal connections
    hipp = 0.3 + 0.4 * np.exp(-((t - 0.15)**2) / 0.008)
    hipp += 0.35 * np.exp(-((t - 0.45)**2) / 0.01)
    hipp += 0.45 * np.exp(-((t - 0.75)**2) / 0.01)
    hipp += 0.3 * np.exp(-((t - 0.95)**2) / 0.008)
    voxels[:, 34_000:42_000] = np.tile(hipp[:, None], (1, 8_000))
    voxels[:, 34_000:42_000] += rng.normal(0, 0.06, (T, 8_000))

    # Anterior cingulate: moderate attention, emotionally driven focus
    acc = 0.3 + 0.25 * np.exp(-3 * t) + 0.2 * np.sin(2 * np.pi * t * 2.5)
    voxels[:, 42_000:52_000] = np.tile(acc[:, None], (1, 10_000))
    voxels[:, 42_000:52_000] += rng.normal(0, 0.06, (T, 10_000))

    # Temporal lobe: moderate (some language/narrative processing)
    temp = 0.25 + 0.15 * np.sin(2 * np.pi * t * 3.5)
    voxels[:, 52_000:70_000] = np.tile(temp[:, None], (1, 18_000))
    voxels[:, 52_000:70_000] += rng.normal(0, 0.05, (T, 18_000))

    return np.clip(voxels, 0, 1)


def generate_logical_content_voxels(duration_seconds: int = 30, fps: int = 3) -> np.ndarray:
    """Simulate voxel activations for logical/informational product review.

    Characteristics:
    - Strong prefrontal cortex (analytical evaluation, comparison)
    - High temporal lobe (language processing, specs comprehension)
    - Strong anterior cingulate (sustained focused attention)
    - Moderate amygdala (some interest but not emotional)
    - Lower hippocampus (less novelty, more systematic info)
    """
    T = duration_seconds * fps
    rng = np.random.default_rng(seed=222)
    voxels = np.zeros((T, 70_000), dtype=np.float32)
    t = np.linspace(0, 1, T)

    # Visual cortex: steady, structured visuals (product shots, spec sheets)
    visual = 0.35 + 0.15 * np.sin(2 * np.pi * t * 2) + 0.05 * t
    voxels[:, 0:10_000] = np.tile(visual[:, None], (1, 10_000))
    voxels[:, 0:10_000] += rng.normal(0, 0.04, (T, 10_000))

    # Auditory cortex: narration-driven, steady voice
    audio = 0.3 + 0.1 * np.sin(2 * np.pi * t * 1.5)
    voxels[:, 10_000:18_000] = np.tile(audio[:, None], (1, 8_000))
    voxels[:, 10_000:18_000] += rng.normal(0, 0.04, (T, 8_000))

    # PREFRONTAL CORTEX: STRONG — analytical comparison, feature evaluation
    pfc = 0.4 + 0.35 * t + 0.15 * np.sin(2 * np.pi * t * 4)
    # Spikes when "processing" spec comparisons
    pfc += 0.2 * np.exp(-((t - 0.3)**2) / 0.008)   # specs comparison moment
    pfc += 0.25 * np.exp(-((t - 0.6)**2) / 0.01)    # benchmark analysis
    pfc += 0.2 * np.exp(-((t - 0.85)**2) / 0.008)   # value proposition
    voxels[:, 18_000:28_000] = np.tile(pfc[:, None], (1, 10_000))
    voxels[:, 18_000:28_000] += rng.normal(0, 0.06, (T, 10_000))

    # Amygdala: LOW — minimal emotional engagement
    amy = 0.15 + 0.1 * np.sin(2 * np.pi * t * 2) + 0.05 * t
    voxels[:, 28_000:34_000] = np.tile(amy[:, None], (1, 6_000))
    voxels[:, 28_000:34_000] += rng.normal(0, 0.04, (T, 6_000))

    # Hippocampus: LOW-MODERATE — systematic info, less novelty
    hipp = 0.2 + 0.1 * np.sin(2 * np.pi * t * 1.5)
    # Small encoding bumps at key info moments
    hipp += 0.15 * np.exp(-((t - 0.4)**2) / 0.01)
    voxels[:, 34_000:42_000] = np.tile(hipp[:, None], (1, 8_000))
    voxels[:, 34_000:42_000] += rng.normal(0, 0.04, (T, 8_000))

    # ANTERIOR CINGULATE: STRONG — sustained focused attention
    acc = 0.45 + 0.2 * (1 - np.exp(-5 * t)) + 0.1 * np.sin(2 * np.pi * t * 3)
    voxels[:, 42_000:52_000] = np.tile(acc[:, None], (1, 10_000))
    voxels[:, 42_000:52_000] += rng.normal(0, 0.05, (T, 10_000))

    # TEMPORAL LOBE: STRONG — heavy language processing, technical terms
    temp = 0.4 + 0.2 * np.sin(2 * np.pi * t * 2) + 0.15 * t
    voxels[:, 52_000:70_000] = np.tile(temp[:, None], (1, 18_000))
    voxels[:, 52_000:70_000] += rng.normal(0, 0.05, (T, 18_000))

    return np.clip(voxels, 0, 1)


def print_results(result: dict, label: str):
    """Pretty-print analysis results."""
    print(f"\n{'─'*60}")
    print(f"  ERGEBNISSE: {label}")
    print(f"{'─'*60}")

    print(f"\n  Kognitive Scores (0-100):")
    print(f"    Aufmerksamkeit:    {result['attention_score']:6.1f}")
    print(f"    Emotion:           {result['emotion_score']:6.1f}")
    print(f"    Erinnerung:        {result['memory_score']:6.1f}")
    print(f"    Kognitive Last:    {result['cognitive_load_score']:6.1f}")
    print(f"    Entscheidung:      {result['decision_score']:6.1f}")

    print(f"\n  Hirnregion-Aktivierungen (0-1 Skala):")
    labels_de = {
        "visual_cortex": "Visueller Kortex",
        "auditory_cortex": "Auditiver Kortex",
        "prefrontal_cortex": "Präfrontaler Kortex",
        "amygdala": "Amygdala",
        "hippocampus": "Hippocampus",
        "anterior_cingulate": "Anteriorer Cingulus",
        "temporal_lobe": "Temporallappen",
    }
    for region, value in result["region_means"].items():
        bar_len = int(value * 50)
        bar = "█" * bar_len + "░" * (50 - bar_len)
        name = labels_de.get(region, region)
        print(f"    {name:24s} {value:.3f} {bar}")

    # Logic vs Emotion
    logic_regions = ["prefrontal_cortex", "anterior_cingulate", "temporal_lobe"]
    emotion_regions = ["amygdala", "hippocampus"]

    logic_score = np.mean([result["region_means"][r] for r in logic_regions])
    emotion_score = np.mean([result["region_means"][r] for r in emotion_regions])

    print(f"\n  Logik vs. Emotion:")
    print(f"    Logische Areale  (PFC + ACC + Temporal):   {logic_score:.3f}  {'█' * int(logic_score * 30)}")
    print(f"    Emotionale Areale (Amygdala + Hippocampus): {emotion_score:.3f}  {'█' * int(emotion_score * 30)}")
    ratio = logic_score / (emotion_score + 1e-8)
    if ratio > 1.15:
        verdict = "LOGISCH/ANALYTISCH dominant"
    elif ratio < 0.85:
        verdict = "EMOTIONAL dominant"
    else:
        verdict = "Ausgewogen"
    print(f"    Verhältnis: {ratio:.2f} → {verdict}")

    if result.get("peaks"):
        print(f"\n  Signifikante Peaks:")
        for peak in result["peaks"][:4]:
            t = peak["timestamp_ms"] / 1000
            print(f"    {t:5.1f}s  {peak['metric']:15s}  Score: {peak['score']:.0f}")

    if result.get("recommendations"):
        print(f"\n  Empfehlungen ({len(result['recommendations'])}):")
        for rec in result["recommendations"][:4]:
            icon = {"critical": "🔴", "warning": "🟡", "info": "🔵"}.get(rec["severity"], "⚪")
            print(f"    {icon} [{rec['severity']:8s}] {rec['title']}")


def print_ab_comparison(result_a: dict, result_b: dict, label_a: str, label_b: str):
    """Print detailed A/B comparison."""
    print(f"\n{'═'*65}")
    print(f"  A/B TEST — VERGLEICH")
    print(f"{'═'*65}")
    print(f"  Version A: {label_a}")
    print(f"  Version B: {label_b}")

    metrics = [
        ("Aufmerksamkeit", "attention_score", True),
        ("Emotion", "emotion_score", True),
        ("Erinnerung", "memory_score", True),
        ("Kognitive Last", "cognitive_load_score", False),
        ("Entscheidung", "decision_score", True),
    ]

    a_wins = 0
    b_wins = 0

    print(f"\n  {'Metrik':<20s} {'Video A':>10s} {'Video B':>10s} {'Diff':>8s}  Gewinner")
    print(f"  {'─'*65}")

    for name, key, higher_better in metrics:
        va = result_a[key]
        vb = result_b[key]
        diff = va - vb
        if higher_better:
            winner = "A" if diff > 0 else "B"
        else:
            winner = "A" if diff < 0 else "B"
        if winner == "A":
            a_wins += 1
        else:
            b_wins += 1
        marker = "◄ A" if winner == "A" else "B ►"
        print(f"  {name:<20s} {va:>10.1f} {vb:>10.1f} {diff:>+8.1f}  {marker}")

    overall = "A" if a_wins > b_wins else "B"
    overall_label = label_a if overall == "A" else label_b
    print(f"\n  Gesamtsieger: Version {overall} — {overall_label}")
    print(f"  Kategorie-Score: A={a_wins} vs B={b_wins}")

    # Detailed logic vs emotion comparison
    logic_regions = ["prefrontal_cortex", "anterior_cingulate", "temporal_lobe"]
    emotion_regions = ["amygdala", "hippocampus"]

    logic_a = np.mean([result_a["region_means"][r] for r in logic_regions])
    emotion_a = np.mean([result_a["region_means"][r] for r in emotion_regions])
    logic_b = np.mean([result_b["region_means"][r] for r in logic_regions])
    emotion_b = np.mean([result_b["region_means"][r] for r in emotion_regions])

    print(f"\n{'═'*65}")
    print(f"  LOGIK vs. EMOTION — Tiefenanalyse")
    print(f"{'═'*65}")

    print(f"\n  Video A ({label_a}):")
    la_bar = int(logic_a * 40)
    ea_bar = int(emotion_a * 40)
    print(f"    Logik:    {logic_a:.3f}  {'█' * la_bar}{'░' * (40 - la_bar)}")
    print(f"    Emotion:  {emotion_a:.3f}  {'█' * ea_bar}{'░' * (40 - ea_bar)}")
    ratio_a = logic_a / (emotion_a + 1e-8)

    print(f"\n  Video B ({label_b}):")
    lb_bar = int(logic_b * 40)
    eb_bar = int(emotion_b * 40)
    print(f"    Logik:    {logic_b:.3f}  {'█' * lb_bar}{'░' * (40 - lb_bar)}")
    print(f"    Emotion:  {emotion_b:.3f}  {'█' * eb_bar}{'░' * (40 - eb_bar)}")
    ratio_b = logic_b / (emotion_b + 1e-8)

    print(f"\n  ┌─────────────────────────────────────────────────────────┐")
    print(f"  │  EINSCHÄTZUNG                                          │")
    print(f"  ├─────────────────────────────────────────────────────────┤")

    for label, ratio, logic, emotion in [
        (label_a, ratio_a, logic_a, emotion_a),
        (label_b, ratio_b, logic_b, emotion_b),
    ]:
        if ratio > 1.15:
            assessment = "Primär LOGISCHE Verarbeitung"
            detail = (
                "Starke Aktivierung im Präfrontalen Kortex (analytisches Denken), "
                "Anterioren Cingulus (fokussierte Aufmerksamkeit) und Temporallappen "
                "(Sprachverarbeitung). Typisch für informative Inhalte mit Fakten und Vergleichen."
            )
        elif ratio < 0.85:
            assessment = "Primär EMOTIONALE Verarbeitung"
            detail = (
                "Starke Aktivierung in Amygdala (emotionale Salienz) und Hippocampus "
                "(Erinnerungsbildung). Typisch für inspirierende Inhalte mit persönlichen "
                "Geschichten, Musik und emotionalen Bildern."
            )
        else:
            assessment = "Ausgewogene Verarbeitung"
            detail = "Beide Systeme werden gleichmäßig aktiviert."

        print(f"  │                                                         │")
        print(f"  │  {label[:53]:<53s} │")
        print(f"  │  → {assessment:<51s}   │")
        print(f"  │  Logik/Emotion Ratio: {ratio:.2f}                            │")

    print(f"  │                                                         │")
    print(f"  │  Marketing-Empfehlung:                                  │")

    if emotion_a > logic_a and logic_b > emotion_b:
        print(f"  │  Video A eignet sich besser für Brand Awareness und     │")
        print(f"  │  emotionale Bindung. Video B für Consideration-Phase    │")
        print(f"  │  und informierte Kaufentscheidungen.                    │")
    elif logic_a > emotion_a and emotion_b > logic_b:
        print(f"  │  Video A für rationale Überzeugung, Video B für         │")
        print(f"  │  emotionale Markenbindung.                              │")
    else:
        print(f"  │  Beide Videos aktivieren ähnliche kognitive Muster.     │")

    print(f"  └─────────────────────────────────────────────────────────┘")
    print()


def main():
    print("╔═══════════════════════════════════════════════════════════╗")
    print("║  NEUROLYTICS — A/B Test: Logik vs. Emotion               ║")
    print("║  Predictive Cognitive Simulation                         ║")
    print("║                                                          ║")
    print("║  Video A: Emotionaler/Inspirierender Werbespot           ║")
    print("║           (Stil: Apple 'Think Different')                ║")
    print("║  Video B: Logischer/Informativer Produkttest             ║")
    print("║           (Stil: Samsung Galaxy Tech-Review)             ║")
    print("╚═══════════════════════════════════════════════════════════╝")

    print("\n🧠 Generiere simulierte Gehirnaktivität für 30s Content...\n")

    # Generate voxel patterns for two content types
    print("  [1/4] Simuliere emotionalen Content (Video A)...")
    voxels_a = generate_emotional_content_voxels(duration_seconds=30, fps=3)
    print(f"         Voxel-Tensor: {voxels_a.shape}")

    print("  [2/4] Simuliere logischen Content (Video B)...")
    voxels_b = generate_logical_content_voxels(duration_seconds=30, fps=3)
    print(f"         Voxel-Tensor: {voxels_b.shape}")

    # Compute full analyses
    print("  [3/4] Berechne kognitive Metriken...")
    result_a = compute_full_analysis(voxels_a, fps=3)
    result_b = compute_full_analysis(voxels_b, fps=3)

    # Get region means
    for result, voxels in [(result_a, voxels_a), (result_b, voxels_b)]:
        activations = get_all_region_activations(voxels)
        result["region_means"] = {
            name: float(np.mean(act)) for name, act in activations.items()
        }

    # Generate recommendations
    print("  [4/4] Generiere Empfehlungen...")
    result_a["recommendations"] = generate_recommendations(result_a)
    result_b["recommendations"] = generate_recommendations(result_b)

    label_a = "Emotionaler Werbespot (Apple-Stil)"
    label_b = "Tech-Produktreview (Samsung-Stil)"

    # Print results
    print_results(result_a, label_a)
    print_results(result_b, label_b)
    print_ab_comparison(result_a, result_b, label_a, label_b)


if __name__ == "__main__":
    main()
