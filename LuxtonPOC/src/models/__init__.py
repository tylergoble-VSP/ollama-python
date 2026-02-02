"""
Data Models for LuxtonPOC
=========================

This package contains all data structures (dataclasses and enums)
used throughout the CrossMod Task Verification System.

Modules:
--------
- enums: WorkType and PaymentMethod enumerations
- tasks: CrossModTask dataclass and sample tasks
- classification: ClassificationResult dataclass
- verification: VerificationResult dataclass
- payment: PaymentRecord and Worker dataclasses

Usage:
------
>>> from src.models import WorkType, CrossModTask, VerificationResult
>>> from src.models.tasks import get_task_by_id, SAMPLE_TASKS

Author: Victory Square Partners
"""

# Convenience imports for easy access
from .enums import WorkType, PaymentMethod, CONFIDENCE_THRESHOLDS
from .tasks import CrossModTask, SAMPLE_TASKS, get_task_by_id, get_tasks_by_type
from .classification import ClassificationResult
from .verification import VerificationResult
from .payment import PaymentRecord, Worker, SAMPLE_WORKERS

__all__ = [
    # Enums
    'WorkType',
    'PaymentMethod',
    'CONFIDENCE_THRESHOLDS',
    # Tasks
    'CrossModTask',
    'SAMPLE_TASKS',
    'get_task_by_id',
    'get_tasks_by_type',
    # Results
    'ClassificationResult',
    'VerificationResult',
    # Payment
    'PaymentRecord',
    'Worker',
    'SAMPLE_WORKERS',
]
