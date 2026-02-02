"""
Photo Classification Gate
=========================

This module implements the two-stage photo classification gate that
determines if a submitted photo is construction-related.

The classification gate is critical for:
1. Saving resources - Non-construction photos rejected immediately
2. Improving accuracy - Verification focuses on relevant content
3. Catching fraud - Workers can't submit random photos for payment

Two-Stage Process:
------------------
Stage 1: Vision model (qwen3-vl:32b) analyzes the photo
Stage 2: Reasoning model (gpt-oss:120b) refines and translates to Spanish

Functions:
----------
- classify_photo: Main classification function (two-stage)
- refine_and_translate: Stage 2 refinement and translation
- batch_classify_photos: Classify multiple photos

Author: Victory Square Partners
"""

import re
from pathlib import Path
from typing import Dict, Optional, Tuple

from ollama import chat

from ..config import CONFIG
from ..models.classification import ClassificationResult, create_error_result


def refine_and_translate(
    vision_output: str,
    reasoning_model: str = None
) -> Tuple[str, str, str]:
    """
    Stage 2: Use reasoning model to refine classification and translate to Spanish.

    Takes the raw output from the vision model and:
    1. Refines the reasoning to be more professional
    2. Translates the reasoning to Spanish
    3. Extracts/confirms the category

    Args:
        vision_output: Raw output from the vision model
        reasoning_model: Model to use for refinement (defaults to CONFIG)

    Returns:
        Tuple of (refined_reasoning_en, reasoning_es, category)

    Example:
        >>> vision_output = "CONSTRUCTION: YES\\nCATEGORY: Painting..."
        >>> refined_en, reasoning_es, category = refine_and_translate(vision_output)
        >>> print(category)
        'Interior painting work in progress'
    """
    if reasoning_model is None:
        reasoning_model = CONFIG['reasoning_model']

    refinement_prompt = f"""You are a bilingual construction verification assistant.
You have received this classification output from a vision model analyzing a photo:

--- VISION MODEL OUTPUT ---
{vision_output}
--- END OUTPUT ---

Your tasks:
1. REFINE the reasoning to be more professional and suitable for a construction foreman
2. TRANSLATE the refined reasoning to Spanish for bilingual workers
3. Extract or confirm the category

Respond in this EXACT format:

CATEGORY: [brief category in English]
REFINED_REASONING_EN: [Professional English reasoning, 2-3 sentences]
REASONING_ES: [Spanish translation of the refined reasoning, 2-3 sentences]

Important:
- Keep the same classification decision (construction or not)
- Make the reasoning clear and actionable for construction supervisors
- The Spanish should be professional and use construction terminology where appropriate"""

    try:
        response = chat(
            model=reasoning_model,
            messages=[{
                'role': 'user',
                'content': refinement_prompt
            }]
        )

        # Extract response content
        if hasattr(response, 'message') and hasattr(response.message, 'content'):
            content = response.message.content
        elif isinstance(response, dict) and 'message' in response:
            content = response['message'].get('content', '')
        else:
            content = str(response)

        # Parse refined reasoning
        refined_en = "Could not parse refined reasoning"
        reasoning_es = "No se pudo analizar el razonamiento"
        category = "Unknown"

        # Extract CATEGORY
        category_match = re.search(
            r'CATEGORY:\s*(.+?)(?:\n|REFINED|$)',
            content,
            re.IGNORECASE
        )
        if category_match:
            category = category_match.group(1).strip()

        # Extract REFINED_REASONING_EN
        refined_match = re.search(
            r'REFINED_REASONING_EN:\s*(.+?)(?:\nREASONING_ES:|$)',
            content,
            re.IGNORECASE | re.DOTALL
        )
        if refined_match:
            refined_en = refined_match.group(1).strip()

        # Extract REASONING_ES
        spanish_match = re.search(
            r'REASONING_ES:\s*(.+?)$',
            content,
            re.IGNORECASE | re.DOTALL
        )
        if spanish_match:
            reasoning_es = spanish_match.group(1).strip()

        return refined_en, reasoning_es, category

    except Exception as e:
        return (
            f"Refinement failed: {str(e)}",
            f"Error en el refinamiento: {str(e)}",
            "Error"
        )


def classify_photo(
    image_path: str,
    vision_model: str = None,
    reasoning_model: str = None
) -> ClassificationResult:
    """
    Classification Gate: Two-stage classification with Spanish translation.

    Stage 1: Vision model determines if photo is construction-related
    Stage 2: Reasoning model refines the output and translates to Spanish

    Args:
        image_path: Path to the photo file
        vision_model: Vision model to use (defaults to CONFIG setting)
        reasoning_model: Reasoning model for refinement (defaults to CONFIG setting)

    Returns:
        ClassificationResult with classification decision and bilingual reasoning

    Example:
        >>> result = classify_photo("photos/IMG_1470.JPG")
        >>> print(f"Construction: {result.is_construction}")
        >>> print(f"Confidence: {result.confidence}%")
        >>> print(f"EN: {result.reasoning_en}")
        >>> print(f"ES: {result.reasoning_es}")
    """
    if vision_model is None:
        vision_model = CONFIG['vision_model']
    if reasoning_model is None:
        reasoning_model = CONFIG['reasoning_model']

    print(f"  Stage 1: Vision model ({vision_model}) analyzing photo...")

    classification_prompt = """You are a construction site photo classifier. Your job is to determine if a photo shows construction work or a construction site.

Analyze this image and determine:
1. Is this a construction-related photo? (YES or NO)
2. What category does this photo fall into?
3. How confident are you in this classification?

Construction-related photos include:
- Active construction work (framing, drywall, painting, electrical, plumbing, etc.)
- Construction sites (homes under construction, renovation projects)
- Construction materials and tools in use
- Workers performing construction tasks
- Completed construction work (finished rooms, installed fixtures)

NOT construction-related:
- Personal photos (selfies, family photos, portraits)
- Food or meals
- Landscapes or scenery without construction
- Office/meeting screenshots
- Random objects unrelated to construction
- Staged/decorated rooms with no visible construction work

Respond in this EXACT format:
CONSTRUCTION: YES or NO
CATEGORY: [brief description of what the photo shows]
CONFIDENCE: [0-100]%
REASONING: [1-2 sentences explaining your decision]"""

    try:
        # Stage 1: Vision model classification
        response = chat(
            model=vision_model,
            messages=[{
                'role': 'user',
                'content': classification_prompt,
                'images': [image_path]
            }]
        )

        # Extract response content
        if hasattr(response, 'message') and hasattr(response.message, 'content'):
            content = response.message.content
        elif isinstance(response, dict) and 'message' in response:
            content = response['message'].get('content', '')
        else:
            content = str(response)

        raw_vision_response = content

        # Parse the vision model response
        is_construction = False
        confidence = 0.0
        category = "Unknown"
        reasoning_en = "Could not parse response"

        # Extract CONSTRUCTION: YES/NO
        construction_match = re.search(
            r'CONSTRUCTION:\s*(YES|NO)',
            content,
            re.IGNORECASE
        )
        if construction_match:
            is_construction = construction_match.group(1).upper() == 'YES'

        # Extract CATEGORY (initial)
        category_match = re.search(
            r'CATEGORY:\s*(.+?)(?:\n|CONFIDENCE:|$)',
            content,
            re.IGNORECASE
        )
        if category_match:
            category = category_match.group(1).strip()

        # Extract CONFIDENCE
        confidence_match = re.search(
            r'CONFIDENCE:\s*(\d+(?:\.\d+)?)\s*%?',
            content,
            re.IGNORECASE
        )
        if confidence_match:
            confidence = float(confidence_match.group(1))

        # Extract REASONING
        reasoning_match = re.search(
            r'REASONING:\s*(.+?)$',
            content,
            re.IGNORECASE | re.DOTALL
        )
        if reasoning_match:
            reasoning_en = reasoning_match.group(1).strip()

        # Stage 2: Refine and translate with reasoning model
        print(f"  Stage 2: Reasoning model ({reasoning_model}) refining and translating...")

        refined_en, reasoning_es, refined_category = refine_and_translate(
            content,
            reasoning_model
        )

        # Use refined category if available
        if refined_category and refined_category != "Unknown" and refined_category != "Error":
            category = refined_category

        # Determine if we should proceed to verification
        # Only proceed if construction-related AND confidence >= threshold
        min_confidence = CONFIG.get('min_gate_confidence', 60.0)
        should_proceed = is_construction and confidence >= min_confidence

        return ClassificationResult(
            is_construction=is_construction,
            confidence=confidence,
            category=category,
            reasoning_en=refined_en,
            reasoning_es=reasoning_es,
            should_proceed=should_proceed,
            raw_vision_response=raw_vision_response,
            refined_reasoning=refined_en
        )

    except Exception as e:
        return create_error_result(str(e))


def batch_classify_photos(photos_dir: Path) -> Dict[str, ClassificationResult]:
    """
    Classify all photos in a directory with two-stage processing.

    Processes all JPG and PNG files in the specified directory through
    the classification gate.

    Args:
        photos_dir: Path to directory containing photos

    Returns:
        Dictionary mapping filename to ClassificationResult

    Example:
        >>> from pathlib import Path
        >>> results = batch_classify_photos(Path("data/photos"))
        >>> for filename, result in results.items():
        ...     print(f"{filename}: {result.is_construction}")
    """
    results = {}
    photos = list(photos_dir.glob('*.[jJpP][pPnN][gG]*'))

    print(f"Classifying {len(photos)} photos (Two-Stage: Vision + Reasoning)...")
    print("=" * 70)

    for i, photo in enumerate(sorted(photos), 1):
        print(f"\n[{i}/{len(photos)}] Processing: {photo.name}")
        result = classify_photo(str(photo))
        results[photo.name] = result

        # Quick bilingual status
        status = "CONSTRUCTION" if result.is_construction else "NOT CONSTRUCTION"
        print(f"  Result: {status} ({result.confidence:.0f}% confidence)")
        print(f"  EN: {result.reasoning_en[:70]}...")
        print(f"  ES: {result.reasoning_es[:70]}...")

    return results


# ==============================================================================
# MODULE TEST
# ==============================================================================

if __name__ == "__main__":
    print("LuxtonPOC Classification Gate Test")
    print("=" * 40)
    print("\nThis module requires Ollama to be running.")
    print("To test, call classify_photo() with an image path.")
    print("\nExample:")
    print("  from src.classification.gate import classify_photo")
    print("  result = classify_photo('data/photos/test.jpg')")
