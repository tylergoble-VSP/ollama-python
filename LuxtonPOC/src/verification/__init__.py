"""
Task Verification Module
========================

This package provides the complete verification pipeline for construction
task submissions. It analyzes photos against task-specific criteria and
produces approval scores with bilingual reasoning.

Modules:
--------
- photo_description: Vision model photo analysis
- scoring: Approval score extraction
- pipeline: Main verification workflow

Verification Pipeline:
----------------------
1. Classification Gate - Filter non-construction photos
2. Photo Description - Detailed analysis by vision model
3. Verification Reasoning - Analysis against task criteria
4. Spanish Translation - Bilingual output
5. Decision - Based on work-type thresholds

Approval Score System:
----------------------
- 0-49%: REJECTED - Work not complete or major issues
- 50% to threshold-1: NEEDS_REVIEW - Requires human review
- threshold% to 100%: APPROVED - Work complete, payment authorized

Usage:
------
>>> from src.verification import verify_task_submission
>>> from src.models.tasks import get_task_by_id
>>>
>>> task = get_task_by_id("CM-001")
>>> result = verify_task_submission(
...     image_path="data/photos/IMG_1470.JPG",
...     task=task,
...     worker_notes="Completed first coat"
... )
>>> print(f"Decision: {result.decision}")

Author: Victory Square Partners
"""

from .photo_description import describe_photo_for_verification
from .scoring import extract_approval_score
from .pipeline import verify_task_submission

__all__ = [
    'describe_photo_for_verification',
    'extract_approval_score',
    'verify_task_submission',
]
