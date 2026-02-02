"""
Payment Workflow
================

This module provides payment processing functions for creating payments
and generating bilingual notifications when tasks are approved.

Payment Flow:
-------------
1. Task verification is APPROVED
2. create_payment() creates a PaymentRecord
3. generate_notification() creates bilingual notifications
4. process_payment() updates payment status (in production, integrates with payment provider)

Functions:
----------
- create_payment: Create a payment record from approved verification
- generate_notification: Generate bilingual payment notifications
- process_payment: Process the payment (update status)

Author: Victory Square Partners
"""

from datetime import datetime
from typing import Optional, Tuple

from ..models.enums import PaymentMethod
from ..models.verification import VerificationResult
from ..models.payment import PaymentRecord, Worker


def create_payment(
    verification_result: VerificationResult,
    worker: Worker
) -> Optional[PaymentRecord]:
    """
    Create a payment record from an approved verification.

    Only creates a payment if the verification was approved for payment.
    Returns None if the verification was not approved.

    Args:
        verification_result: The verification result (must be approved)
        worker: The worker to pay

    Returns:
        PaymentRecord if approved, None if not approved

    Example:
        >>> payment = create_payment(result, worker)
        >>> if payment:
        ...     print(f"Payment created: ${payment.amount:.2f}")
        ... else:
        ...     print("Verification not approved for payment")
    """
    if not verification_result.payment_approved:
        print(f"Payment NOT created - verification not approved")
        print(f"  Approval Score: {verification_result.approval_score:.0f}%")
        print(f"  Required: {verification_result.threshold_used}%")
        return None

    # Generate unique payment ID
    timestamp_str = datetime.now().strftime('%Y%m%d%H%M%S')
    payment_id = f"PAY-{timestamp_str}-{worker.worker_id}"

    payment = PaymentRecord(
        payment_id=payment_id,
        task_id=verification_result.task_id,
        worker_id=worker.worker_id,
        worker_name=worker.name,
        amount=verification_result.payment_amount,
        payment_method=worker.payment_method,
        status="PENDING",
        verification_score=verification_result.approval_score,
        approved_by="AI-Verification",
        created_at=datetime.now().isoformat()
    )

    print(f"Payment created: {payment.payment_id}")
    print(f"  Amount: ${payment.amount:.2f}")
    print(f"  Worker: {payment.worker_name}")
    print(f"  Method: {payment.payment_method.value}")

    return payment


def generate_notification(
    payment: PaymentRecord,
    worker: Worker
) -> Tuple[str, str]:
    """
    Generate bilingual payment notifications.

    Creates notification messages in both English and Spanish for the worker.

    Args:
        payment: The payment record
        worker: The worker receiving payment

    Returns:
        Tuple of (english_message, spanish_message)

    Example:
        >>> notification_en, notification_es = generate_notification(payment, worker)
        >>> if worker.preferred_language == 'es':
        ...     send_sms(worker.phone, notification_es)
        ... else:
        ...     send_sms(worker.phone, notification_en)
    """
    # Payment method names in both languages
    method_names_en = {
        PaymentMethod.ACH_DIRECT_DEPOSIT: "direct deposit",
        PaymentMethod.PREPAID_CARD: "prepaid card",
        PaymentMethod.CASH_PICKUP: "cash pickup",
        PaymentMethod.DIGITAL_WALLET: "digital wallet"
    }

    method_names_es = {
        PaymentMethod.ACH_DIRECT_DEPOSIT: "deposito directo",
        PaymentMethod.PREPAID_CARD: "tarjeta prepagada",
        PaymentMethod.CASH_PICKUP: "retiro de efectivo",
        PaymentMethod.DIGITAL_WALLET: "billetera digital"
    }

    english = f"""
PAYMENT NOTIFICATION - Clayton Homes / Luxton Capital
=====================================================
Worker: {worker.name}
Task: {payment.task_id}
Amount: ${payment.amount:.2f}
Payment Method: {method_names_en[payment.payment_method]}
Status: {payment.status}

Your work has been verified and approved!
Approval Score: {payment.verification_score:.0f}%
Payment will be processed today via {method_names_en[payment.payment_method]}.

Thank you for your work.
"""

    spanish = f"""
NOTIFICACION DE PAGO - Clayton Homes / Luxton Capital
=====================================================
Trabajador: {worker.name}
Tarea: {payment.task_id}
Monto: ${payment.amount:.2f}
Metodo de Pago: {method_names_es[payment.payment_method]}
Estado: {payment.status}

Su trabajo ha sido verificado y aprobado!
Puntuacion de Aprobacion: {payment.verification_score:.0f}%
El pago se procesara hoy via {method_names_es[payment.payment_method]}.

Gracias por su trabajo.
"""

    return english.strip(), spanish.strip()


def process_payment(payment: PaymentRecord) -> PaymentRecord:
    """
    Process a payment (update status).

    In production, this would integrate with the payment provider (Stripe Connect,
    etc.) to actually process the payment. For the POC, it just updates the status.

    Args:
        payment: The payment record to process

    Returns:
        Updated payment record with new status

    Example:
        >>> payment = create_payment(result, worker)
        >>> processed = process_payment(payment)
        >>> print(f"Status: {processed.status}")
    """
    # In production, this would:
    # 1. Call Stripe Connect API to initiate transfer
    # 2. Handle different payment methods appropriately
    # 3. Update status based on API response
    # 4. Handle errors and retries

    print(f"Processing payment: {payment.payment_id}")
    print(f"  Method: {payment.payment_method.value}")
    print(f"  Amount: ${payment.amount:.2f}")

    # For POC, just update status
    payment.status = "PROCESSING"
    print(f"  Status updated to: {payment.status}")

    # Simulate completion
    payment.status = "COMPLETED"
    payment.completed_at = datetime.now().isoformat()
    print(f"  Payment completed at: {payment.completed_at}")

    return payment


def get_payment_summary(payment: PaymentRecord) -> str:
    """
    Get a brief summary of a payment.

    Args:
        payment: The payment record

    Returns:
        Summary string

    Example:
        >>> summary = get_payment_summary(payment)
        >>> print(summary)
    """
    return (
        f"Payment {payment.payment_id}: "
        f"${payment.amount:.2f} to {payment.worker_name} "
        f"via {payment.payment_method.value} - {payment.status}"
    )


# ==============================================================================
# MODULE TEST
# ==============================================================================

if __name__ == "__main__":
    print("LuxtonPOC Payment Workflow Test")
    print("=" * 40)

    # Create mock data for testing
    from ..models.verification import VerificationResult
    from ..models.payment import Worker

    # Create a mock approved verification
    mock_result = VerificationResult(
        task_id="CM-001",
        task_name="Interior Wall Painting",
        work_type="painting",
        passed_gate=True,
        gate_confidence=95.0,
        photo_description="Test description",
        verification_reasoning_en="Work verified and approved.",
        verification_reasoning_es="Trabajo verificado y aprobado.",
        approval_score=78.0,
        decision="APPROVED",
        threshold_used=65,
        payment_amount=350.00,
        payment_approved=True,
        thinking_level="medium",
        timestamp=datetime.now().isoformat()
    )

    # Create a mock worker
    mock_worker = Worker(
        worker_id="W001",
        name="Juan Garcia",
        preferred_language="es",
        payment_method=PaymentMethod.PREPAID_CARD,
        phone="555-0101"
    )

    print("\nCreating payment...")
    payment = create_payment(mock_result, mock_worker)

    if payment:
        print(f"\n{get_payment_summary(payment)}")

        print("\nGenerating notifications...")
        en, es = generate_notification(payment, mock_worker)
        print("\nEnglish notification:")
        print(en)
        print("\nSpanish notification:")
        print(es)

        print("\nProcessing payment...")
        processed = process_payment(payment)
        print(f"\nFinal status: {processed.status}")
