"""
Verification Pipeline
=====================

This module provides the main verification pipeline that processes
task submissions from start to finish.

The pipeline includes:
1. Classification Gate - Is this a construction photo?
2. Photo Description - Detailed analysis by vision model
3. Verification Reasoning - Analysis by reasoning model with APPROVAL score
4. Spanish Translation - Bilingual output
5. Decision - Based on work-type thresholds

Functions:
----------
- verify_task_submission: Complete verification pipeline

Author: Victory Square Partners
"""

from datetime import datetime
from pathlib import Path
from typing import Optional

from ollama import chat

from ..config import CONFIG
from ..models.tasks import CrossModTask
from ..models.classification import ClassificationResult
from ..models.verification import VerificationResult, create_gate_rejection_result
from ..classification.gate import classify_photo
from .photo_description import describe_photo_for_verification
from .scoring import extract_approval_score


def verify_task_submission(
    image_path: str,
    task: CrossModTask,
    worker_notes: str = "",
    thinking_level: str = None,
    skip_gate: bool = False,
    cached_classification: ClassificationResult = None,
    classification_results: dict = None,
    show_image_callback: callable = None
) -> VerificationResult:
    """
    Complete verification pipeline for a task submission.

    This is the main entry point for verifying a worker's task submission.
    It runs the complete pipeline from classification through payment decision.

    Pipeline Steps:
        1. Classification Gate - Is this a construction photo? (uses cache if available)
        2. Photo Description - Detailed analysis by vision model
        3. Verification Reasoning - Analysis by reasoning model with APPROVAL score
        4. Spanish Translation - Bilingual output
        5. Decision - Based on work-type thresholds

    Args:
        image_path: Path to the submitted photo
        task: The CrossMod task being verified
        worker_notes: Optional notes from the worker about the submission
        thinking_level: Reasoning depth (low/medium/high), defaults to CONFIG
        skip_gate: Skip classification gate (for pre-classified photos)
        cached_classification: Pre-loaded classification result (from cache)
        classification_results: Dictionary of cached classification results by filename
        show_image_callback: Optional callback to display image (for notebooks)

    Returns:
        VerificationResult with complete verification data including:
        - Classification gate results
        - Photo description
        - Bilingual verification reasoning
        - Approval score and decision
        - Payment authorization status

    Example:
        >>> from src.models.tasks import get_task_by_id
        >>> task = get_task_by_id("CM-001")
        >>> result = verify_task_submission(
        ...     image_path="data/photos/IMG_1470.JPG",
        ...     task=task,
        ...     worker_notes="Completed first coat of paint",
        ...     thinking_level="high"
        ... )
        >>> print(f"Decision: {result.decision}")
        >>> print(f"Approval Score: {result.approval_score}%")
        >>> print(f"Payment: {'APPROVED' if result.payment_approved else 'NOT APPROVED'}")
    """
    if thinking_level is None:
        thinking_level = CONFIG['default_thinking_level']

    timestamp = datetime.now().isoformat()
    threshold = task.get_threshold()
    photo_filename = Path(image_path).name

    print(f"\n{'='*70}")
    print(f"TASK VERIFICATION: {task.task_id} - {task.name_en}")
    print(f"{'='*70}")

    # Show the image if callback provided (for notebooks)
    if show_image_callback:
        show_image_callback(image_path, max_width=450, title=f"Task: {task.name_en}")

    # =========================================================================
    # Step 1: Classification Gate
    # =========================================================================
    if not skip_gate:
        print("\n[Step 1/4] Classification Gate...")

        # Check for cached result
        gate_result = None

        if cached_classification:
            gate_result = cached_classification
            print(f"  Using provided cached classification for {photo_filename}")
        elif classification_results and photo_filename in classification_results:
            gate_result = classification_results[photo_filename]
            print(f"  Using cached classification for {photo_filename}")
        else:
            print(f"  Running fresh classification...")
            gate_result = classify_photo(image_path)

        if not gate_result.should_proceed:
            print(f"  REJECTED at gate: {gate_result.category}")
            return create_gate_rejection_result(
                task_id=task.task_id,
                task_name=task.name_en,
                work_type=task.work_type.value,
                gate_confidence=gate_result.confidence,
                reasoning_en=gate_result.reasoning_en,
                reasoning_es=gate_result.reasoning_es,
                payment_amount=task.payment_amount,
                threshold=threshold['approved'],
                timestamp=timestamp
            )

        print(f"  PASSED gate ({gate_result.confidence:.0f}% confidence)")
        gate_confidence = gate_result.confidence
    else:
        print("\n[Step 1/4] Classification Gate... SKIPPED")
        gate_confidence = 100.0

    # =========================================================================
    # Step 2: Detailed Photo Description
    # =========================================================================
    print("\n[Step 2/4] Generating detailed photo description...")
    photo_description = describe_photo_for_verification(image_path, task)
    print(f"  Description generated ({len(photo_description)} chars)")

    # =========================================================================
    # Step 3: Verification Reasoning with APPROVAL Score
    # =========================================================================
    print(f"\n[Step 3/4] Verification reasoning ({thinking_level} thinking)...")

    criteria_list = "\n".join([f"  - {c}" for c in task.verification_criteria])

    verification_prompt = f"""You are a senior construction foreman with 20+ years of experience verifying CrossMod modular home construction for Clayton Homes.

TASK BEING VERIFIED:
- Task ID: {task.task_id}
- Task: {task.name_en}
- Description: {task.description_en}
- Work Type: {task.work_type.value}
- Payment: ${task.payment_amount:.2f}

VERIFICATION CRITERIA (work must meet ALL of these):
{criteria_list}

WORKER NOTES: {worker_notes if worker_notes else "None provided"}

DETAILED PHOTO ANALYSIS:
{photo_description}

Based on this photo analysis, answer these questions:
1. Does the photo show evidence of the claimed work being completed?
2. Does the work meet EACH verification criterion listed above?
3. Is the quality acceptable for professional construction standards?
4. Are there any issues that require correction before approval?

Provide your detailed verification analysis.

CRITICAL - At the end of your response, provide an APPROVAL_SCORE:

APPROVAL_SCORE: [0-100]%

The APPROVAL_SCORE represents whether this work should be APPROVED for payment:
- 0-{threshold['review']-1}% = REJECT - Work is NOT complete, has major issues, or doesn't match the task
- {threshold['review']}-{threshold['approved']-1}% = NEEDS REVIEW - Some concerns, supervisor should review
- {threshold['approved']}-100% = APPROVE - Work is complete and meets professional standards

IMPORTANT:
- If the work is INCOMPLETE or has MAJOR ISSUES, the APPROVAL_SCORE should be LOW (0-30%)
- If you are recommending REJECTION, give a LOW score
- If you are recommending APPROVAL, give a HIGH score
- The score should reflect your APPROVAL recommendation, NOT your confidence in your analysis"""

    try:
        response = chat(
            model=CONFIG['reasoning_model'],
            messages=[{'role': 'user', 'content': verification_prompt}],
            think=thinking_level if thinking_level in ['low', 'medium', 'high'] else True
        )

        if hasattr(response, 'message') and hasattr(response.message, 'content'):
            reasoning_en = response.message.content
        elif isinstance(response, dict) and 'message' in response:
            reasoning_en = response['message'].get('content', '')
        else:
            reasoning_en = str(response)

    except Exception as e:
        reasoning_en = f"Verification error: {str(e)}"

    # Extract APPROVAL score
    approval_score = extract_approval_score(reasoning_en)
    if approval_score is None:
        approval_score = 50.0  # Default to "needs review" if not found
        print(f"  Warning: Could not extract approval score, defaulting to {approval_score}%")
    else:
        print(f"  Approval score: {approval_score:.0f}%")

    # =========================================================================
    # Step 4: Translate to Spanish
    # =========================================================================
    print("\n[Step 4/4] Translating to Spanish...")

    translation_prompt = f"""Translate this construction verification reasoning to Spanish.
Use professional construction terminology. Keep the same meaning and tone.

ENGLISH:
{reasoning_en}

Provide only the Spanish translation, nothing else."""

    try:
        response = chat(
            model=CONFIG['reasoning_model'],
            messages=[{'role': 'user', 'content': translation_prompt}]
        )

        if hasattr(response, 'message') and hasattr(response.message, 'content'):
            reasoning_es = response.message.content
        else:
            reasoning_es = "Traduccion no disponible"
    except:
        reasoning_es = "Error en traduccion"

    print("  Translation complete")

    # =========================================================================
    # Determine Decision
    # =========================================================================
    if approval_score >= threshold['approved']:
        decision = "APPROVED"
        payment_approved = True
    elif approval_score >= threshold['review']:
        decision = "NEEDS_REVIEW"
        payment_approved = False
    else:
        decision = "REJECTED"
        payment_approved = False

    print(f"\n{'='*70}")
    print(f"DECISION: {decision}")
    print(f"  Approval Score: {approval_score:.0f}%")
    print(f"  Threshold for Approval: {threshold['approved']}%")
    print(f"  Threshold for Review: {threshold['review']}%")
    payment_status = f"APPROVED - ${task.payment_amount:.2f}" if payment_approved else "NOT APPROVED"
    print(f"Payment: {payment_status}")
    print(f"{'='*70}")

    return VerificationResult(
        task_id=task.task_id,
        task_name=task.name_en,
        work_type=task.work_type.value,
        passed_gate=True,
        gate_confidence=gate_confidence,
        photo_description=photo_description,
        verification_reasoning_en=reasoning_en,
        verification_reasoning_es=reasoning_es,
        approval_score=approval_score,
        decision=decision,
        threshold_used=threshold['approved'],
        payment_amount=task.payment_amount,
        payment_approved=payment_approved,
        thinking_level=thinking_level,
        timestamp=timestamp
    )


# ==============================================================================
# MODULE TEST
# ==============================================================================

if __name__ == "__main__":
    print("LuxtonPOC Verification Pipeline Test")
    print("=" * 40)
    print("\nThis module requires Ollama to be running.")
    print("To test, call verify_task_submission() with an image path and task.")
    print("\nExample:")
    print("  from src.verification.pipeline import verify_task_submission")
    print("  from src.models.tasks import get_task_by_id")
    print("  task = get_task_by_id('CM-001')")
    print("  result = verify_task_submission('data/photos/test.jpg', task)")
    print("  print(f'Decision: {result.decision}')")
