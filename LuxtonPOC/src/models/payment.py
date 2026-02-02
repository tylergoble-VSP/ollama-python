"""
Payment Data Structures
=======================

This module defines data structures for the payment workflow:
- Worker: Profile with payment preferences
- PaymentRecord: Record of a payment triggered by task approval

The payment system supports multiple payment methods to accommodate
workers who may not have traditional banking relationships.

Classes:
--------
- Worker: Worker profile with payment preferences
- PaymentRecord: Record of approved payment

Constants:
----------
- SAMPLE_WORKERS: Pre-defined workers for POC demonstration

Author: Victory Square Partners
"""

from dataclasses import dataclass, asdict
from typing import Dict, Any, Optional, List

from .enums import PaymentMethod


@dataclass
class Worker:
    """
    Worker profile with payment preferences.

    Each worker has a preferred payment method and language preference
    for notifications.

    Attributes:
        worker_id: Unique identifier (e.g., "W001")
        name: Worker's full name
        preferred_language: 'en' for English, 'es' for Spanish
        payment_method: Preferred PaymentMethod enum value
        phone: Phone number for notifications
        email: Optional email address

    Example:
        >>> worker = Worker(
        ...     worker_id="W001",
        ...     name="Juan Garcia",
        ...     preferred_language="es",
        ...     payment_method=PaymentMethod.PREPAID_CARD,
        ...     phone="555-0101"
        ... )
    """
    worker_id: str
    name: str
    preferred_language: str         # 'en' or 'es'
    payment_method: PaymentMethod
    phone: str
    email: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization."""
        return {
            'worker_id': self.worker_id,
            'name': self.name,
            'preferred_language': self.preferred_language,
            'payment_method': self.payment_method.value,
            'phone': self.phone,
            'email': self.email
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Worker':
        """Create Worker from dictionary."""
        return cls(
            worker_id=data['worker_id'],
            name=data['name'],
            preferred_language=data['preferred_language'],
            payment_method=PaymentMethod(data['payment_method']),
            phone=data['phone'],
            email=data.get('email')
        )


@dataclass
class PaymentRecord:
    """
    Record of a payment triggered by task approval.

    Created when a task verification is approved and payment is authorized.
    Tracks the payment through its lifecycle.

    Attributes:
        payment_id: Unique payment identifier
        task_id: The approved task ID
        worker_id: Worker receiving payment
        worker_name: Worker's name (for display)
        amount: Payment amount in USD
        payment_method: How the worker will be paid
        status: PENDING, PROCESSING, COMPLETED, or FAILED
        verification_score: The approval score from verification
        approved_by: "AI" or supervisor name who approved
        created_at: ISO timestamp when payment was created
        completed_at: ISO timestamp when payment completed (optional)
        notification_sent_en: Whether English notification was sent
        notification_sent_es: Whether Spanish notification was sent

    Status Flow:
        PENDING -> PROCESSING -> COMPLETED
                             -> FAILED

    Example:
        >>> payment = PaymentRecord(
        ...     payment_id="PAY-20260201-W001",
        ...     task_id="CM-001",
        ...     worker_id="W001",
        ...     worker_name="Juan Garcia",
        ...     amount=350.00,
        ...     payment_method=PaymentMethod.PREPAID_CARD,
        ...     status="PENDING",
        ...     verification_score=78.0,
        ...     approved_by="AI-Verification",
        ...     created_at="2026-02-01T10:30:00"
        ... )
    """
    payment_id: str
    task_id: str
    worker_id: str
    worker_name: str
    amount: float
    payment_method: PaymentMethod
    status: str                         # PENDING, PROCESSING, COMPLETED, FAILED
    verification_score: float
    approved_by: str                    # "AI" or supervisor name
    created_at: str
    completed_at: Optional[str] = None
    notification_sent_en: bool = False
    notification_sent_es: bool = False

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization."""
        return {
            'payment_id': self.payment_id,
            'task_id': self.task_id,
            'worker_id': self.worker_id,
            'worker_name': self.worker_name,
            'amount': self.amount,
            'payment_method': self.payment_method.value,
            'status': self.status,
            'verification_score': self.verification_score,
            'approved_by': self.approved_by,
            'created_at': self.created_at,
            'completed_at': self.completed_at,
            'notification_sent_en': self.notification_sent_en,
            'notification_sent_es': self.notification_sent_es
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'PaymentRecord':
        """Create PaymentRecord from dictionary."""
        return cls(
            payment_id=data['payment_id'],
            task_id=data['task_id'],
            worker_id=data['worker_id'],
            worker_name=data['worker_name'],
            amount=data['amount'],
            payment_method=PaymentMethod(data['payment_method']),
            status=data['status'],
            verification_score=data['verification_score'],
            approved_by=data['approved_by'],
            created_at=data['created_at'],
            completed_at=data.get('completed_at'),
            notification_sent_en=data.get('notification_sent_en', False),
            notification_sent_es=data.get('notification_sent_es', False)
        )

    def is_completed(self) -> bool:
        """Check if payment has been completed."""
        return self.status == "COMPLETED"

    def is_failed(self) -> bool:
        """Check if payment has failed."""
        return self.status == "FAILED"

    def __str__(self) -> str:
        """String representation."""
        return (
            f"PaymentRecord({self.payment_id}: ${self.amount:.2f} to "
            f"{self.worker_name}, status={self.status})"
        )


# ==============================================================================
# SAMPLE WORKERS FOR POC DEMONSTRATION
# ==============================================================================

SAMPLE_WORKERS: List[Worker] = [
    Worker(
        worker_id="W001",
        name="Juan Garcia",
        preferred_language="es",
        payment_method=PaymentMethod.PREPAID_CARD,
        phone="555-0101"
    ),
    Worker(
        worker_id="W002",
        name="Mike Johnson",
        preferred_language="en",
        payment_method=PaymentMethod.ACH_DIRECT_DEPOSIT,
        phone="555-0102",
        email="mike@example.com"
    ),
    Worker(
        worker_id="W003",
        name="Carlos Rodriguez",
        preferred_language="es",
        payment_method=PaymentMethod.CASH_PICKUP,
        phone="555-0103"
    ),
    Worker(
        worker_id="W004",
        name="Sarah Smith",
        preferred_language="en",
        payment_method=PaymentMethod.DIGITAL_WALLET,
        phone="555-0104",
        email="sarah@example.com"
    ),
]


# ==============================================================================
# WORKER LOOKUP FUNCTIONS
# ==============================================================================

def get_worker_by_id(worker_id: str) -> Optional[Worker]:
    """
    Look up a worker by their ID.

    Args:
        worker_id: The worker ID to look up (e.g., "W001")

    Returns:
        Worker if found, None if not found.

    Example:
        >>> worker = get_worker_by_id("W001")
        >>> if worker:
        ...     print(f"Found: {worker.name}")
    """
    for worker in SAMPLE_WORKERS:
        if worker.worker_id == worker_id:
            return worker
    return None


def list_all_workers():
    """Print a summary of all available workers."""
    print("Sample Workers")
    print("=" * 60)

    for worker in SAMPLE_WORKERS:
        print(f"\n{worker.worker_id}: {worker.name}")
        print(f"  Language: {worker.preferred_language}")
        print(f"  Payment: {worker.payment_method.value}")
        print(f"  Phone: {worker.phone}")
        if worker.email:
            print(f"  Email: {worker.email}")


# ==============================================================================
# MODULE TEST
# ==============================================================================

if __name__ == "__main__":
    print("LuxtonPOC Payment Structures Test")
    print("=" * 40)

    # Test worker
    worker = get_worker_by_id("W001")
    if worker:
        print(f"\nWorker found: {worker.name}")
        print(f"  Prefers: {worker.preferred_language}")
        print(f"  Payment: {worker.payment_method.value}")

    # Test payment record
    payment = PaymentRecord(
        payment_id="PAY-20260201-W001",
        task_id="CM-001",
        worker_id="W001",
        worker_name="Juan Garcia",
        amount=350.00,
        payment_method=PaymentMethod.PREPAID_CARD,
        status="PENDING",
        verification_score=78.0,
        approved_by="AI-Verification",
        created_at="2026-02-01T10:30:00"
    )

    print(f"\n{payment}")

    print("\n")
    list_all_workers()
