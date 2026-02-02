"""
Approval Score Extraction
=========================

This module provides functions for extracting and interpreting approval
scores from verification reasoning.

The APPROVAL_SCORE represents the likelihood that the submitted work
should be approved for payment:
- 0% = Definitely reject (work not done or major issues)
- 50% = Uncertain, needs human review
- 100% = Definitely approve (work completed to standards)

This is intentionally the opposite of a "confidence score" - it represents
the recommendation for approval, not confidence in the analysis.

Functions:
----------
- extract_approval_score: Extract APPROVAL_SCORE from reasoning text

Author: Victory Square Partners
"""

import re
from typing import Optional


def extract_approval_score(reasoning: str) -> Optional[float]:
    """
    Extract APPROVAL_SCORE from verification reasoning response.

    The APPROVAL_SCORE represents the likelihood that the work should be
    APPROVED for payment:
    - 0% = Definitely reject (work not done or major issues)
    - 50% = Uncertain, needs human review
    - 100% = Definitely approve (work completed to standards)

    IMPORTANT: This is NOT a confidence score. If the AI recommends
    rejection, the score should be LOW. If it recommends approval,
    the score should be HIGH.

    Args:
        reasoning: The verification reasoning text from the model

    Returns:
        Float between 0-100 if score found, None if not found

    Patterns Recognized:
        - APPROVAL_SCORE: 85%
        - Approval Score: 85%
        - WORK_APPROVAL_SCORE: 85%
        - APPROVAL_SCORE: 85 (without percent sign)

    Example:
        >>> reasoning = "Work is complete. APPROVAL_SCORE: 85%"
        >>> score = extract_approval_score(reasoning)
        >>> print(score)
        85.0
    """
    # Multiple patterns to handle different formats
    patterns = [
        r'APPROVAL_SCORE:\s*(\d+(?:\.\d+)?)\s*%?',
        r'Approval\s*[Ss]core:\s*(\d+(?:\.\d+)?)\s*%?',
        r'WORK_APPROVAL_SCORE:\s*(\d+(?:\.\d+)?)\s*%?',
    ]

    for pattern in patterns:
        match = re.search(pattern, reasoning, re.IGNORECASE)
        if match:
            try:
                score = float(match.group(1))
                # Validate range
                if 0 <= score <= 100:
                    return score
            except ValueError:
                continue

    return None


def interpret_score(
    score: float,
    approved_threshold: int,
    review_threshold: int = None
) -> str:
    """
    Interpret an approval score into a decision.

    Args:
        score: The approval score (0-100)
        approved_threshold: Minimum score for APPROVED decision
        review_threshold: Minimum score for NEEDS_REVIEW (defaults to approved_threshold - 15)

    Returns:
        Decision string: "APPROVED", "NEEDS_REVIEW", or "REJECTED"

    Example:
        >>> decision = interpret_score(78.0, 65)
        >>> print(decision)
        'APPROVED'
    """
    if review_threshold is None:
        review_threshold = max(50, approved_threshold - 15)

    if score >= approved_threshold:
        return "APPROVED"
    elif score >= review_threshold:
        return "NEEDS_REVIEW"
    else:
        return "REJECTED"


def get_score_color(score: float, approved_threshold: int) -> str:
    """
    Get a color code for displaying the score.

    Args:
        score: The approval score (0-100)
        approved_threshold: Minimum score for approval

    Returns:
        Hex color code string

    Example:
        >>> color = get_score_color(78.0, 65)
        >>> print(color)
        '#28a745'  # Green for approved
    """
    if score >= approved_threshold:
        return "#28a745"  # Green
    elif score >= 50:
        return "#ffc107"  # Yellow
    else:
        return "#dc3545"  # Red


def format_score_display(
    score: float,
    approved_threshold: int,
    review_threshold: int = None
) -> str:
    """
    Format score for display with interpretation.

    Args:
        score: The approval score (0-100)
        approved_threshold: Minimum score for APPROVED
        review_threshold: Minimum score for NEEDS_REVIEW

    Returns:
        Formatted string for display

    Example:
        >>> text = format_score_display(78.0, 65, 50)
        >>> print(text)
        '78% (APPROVED - threshold: 65%)'
    """
    if review_threshold is None:
        review_threshold = max(50, approved_threshold - 15)

    decision = interpret_score(score, approved_threshold, review_threshold)

    return f"{score:.0f}% ({decision} - threshold: {approved_threshold}%)"


# ==============================================================================
# MODULE TEST
# ==============================================================================

if __name__ == "__main__":
    print("LuxtonPOC Approval Score Test")
    print("=" * 40)

    # Test extraction
    test_cases = [
        "Work is complete. APPROVAL_SCORE: 85%",
        "Some issues found. Approval Score: 45",
        "Excellent work. WORK_APPROVAL_SCORE: 92%",
        "No score in this text",
    ]

    print("\nExtraction tests:")
    for text in test_cases:
        score = extract_approval_score(text)
        print(f"  '{text[:40]}...' -> {score}")

    # Test interpretation
    print("\nInterpretation tests (threshold=65):")
    scores = [0, 25, 50, 60, 65, 80, 100]
    for score in scores:
        decision = interpret_score(score, 65)
        color = get_score_color(score, 65)
        print(f"  {score:3}% -> {decision:<12} ({color})")

    # Test display formatting
    print("\nDisplay format:")
    print(f"  {format_score_display(78.0, 65, 50)}")
    print(f"  {format_score_display(55.0, 65, 50)}")
    print(f"  {format_score_display(30.0, 65, 50)}")
