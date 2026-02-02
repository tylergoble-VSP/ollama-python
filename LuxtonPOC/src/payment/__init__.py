"""
Payment Processing Module
=========================

This package provides payment workflow functionality for triggering
same-day payments when tasks are approved.

The payment system supports multiple payment methods to accommodate
workers who may not have traditional banking relationships:
- ACH Direct Deposit
- Prepaid Card (instant load)
- Cash Pickup
- Digital Wallet

Modules:
--------
- workflow: Payment creation and notification functions

Usage:
------
>>> from src.payment import create_payment, generate_notification
>>> from src.models.payment import Worker, PaymentMethod
>>>
>>> worker = Worker(
...     worker_id="W001",
...     name="Juan Garcia",
...     preferred_language="es",
...     payment_method=PaymentMethod.PREPAID_CARD,
...     phone="555-0101"
... )
>>>
>>> payment = create_payment(verification_result, worker)
>>> notification_en, notification_es = generate_notification(payment, worker)

Author: Victory Square Partners
"""

from .workflow import create_payment, generate_notification, process_payment

__all__ = [
    'create_payment',
    'generate_notification',
    'process_payment',
]
