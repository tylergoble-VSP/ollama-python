"""
Display Formatters
==================

This module provides HTML formatting functions for displaying results
in Jupyter notebooks.

All formatters produce HTML with:
- Black bold text for readability
- Color-coded borders based on status (green=approved, yellow=review, red=rejected)
- Bilingual content (English/Spanish)

Functions:
----------
- show_image: Display an image with optional title
- display_classification: Display classification result with image
- display_verification_result: Display complete verification result
- display_payment: Display payment record with notifications
- show_photo_gallery: Display all photos in a grid

Author: Victory Square Partners
"""

from pathlib import Path
from typing import Tuple

from IPython.display import display, Image, HTML

from ..models.classification import ClassificationResult
from ..models.verification import VerificationResult
from ..models.payment import PaymentRecord, Worker, PaymentMethod
from ..payment.workflow import generate_notification


def show_image(image_path: str, max_width: int = 400, title: str = None):
    """
    Display an image in the notebook with optional title.

    Args:
        image_path: Path to the image file
        max_width: Maximum width in pixels (default 400)
        title: Optional title to display above the image

    Example:
        >>> show_image("data/photos/IMG_1470.JPG", title="Construction Photo")
    """
    path = Path(image_path)
    if not path.exists():
        print(f"Image not found: {image_path}")
        return

    # Display title if provided
    if title:
        display(HTML(
            f"<h3 style='margin-bottom:5px; color: black; font-weight: bold;'>{title}</h3>"
        ))

    # Display filename
    display(HTML(
        f"<p style='color: black; margin:0;'><b>File:</b> {path.name}</p>"
    ))

    # Display the image with max width
    display(Image(filename=str(path), width=max_width))


def display_classification(
    image_path: str,
    result: ClassificationResult,
    show_photo: bool = True
):
    """
    Display classification result with image, English and Spanish reasoning.

    Args:
        image_path: Path to the classified image
        result: ClassificationResult from classification gate
        show_photo: Whether to show the photo (default True)

    Example:
        >>> display_classification("data/photos/test.jpg", classification_result)
    """
    status_icon = "CONSTRUCTION" if result.is_construction else "NOT CONSTRUCTION"
    status_color = "#28a745" if result.is_construction else "#dc3545"
    proceed_icon = "-> PROCEED TO VERIFICATION" if result.should_proceed else "X REJECTED AT GATE"
    proceed_color = "#28a745" if result.should_proceed else "#fd7e14"

    # Show the image first
    if show_photo:
        show_image(image_path, max_width=400, title="Photo Under Review / Foto en Revision")

    # Display results with HTML formatting - BLACK BOLD TEXT
    html_output = f"""
    <div style='border: 3px solid {status_color}; padding: 15px; margin: 10px 0; border-radius: 8px; background: white;'>
        <h3 style='color: black; font-weight: bold; margin-top:0;'>Classification: {status_icon}</h3>
        <p style='color: black;'><b>Category:</b> {result.category}</p>
        <p style='color: black;'><b>Confidence:</b> {result.confidence:.1f}%</p>
        <p style='color: black;'><b>Decision:</b> {proceed_icon}</p>
        <hr>
        <p style='color: black; font-weight: bold;'>REASONING (English):</p>
        <p style='margin-left: 20px; color: black;'>{result.reasoning_en}</p>
        <hr>
        <p style='color: black; font-weight: bold;'>RAZONAMIENTO (Espanol):</p>
        <p style='margin-left: 20px; color: black;'>{result.reasoning_es}</p>
    </div>
    """
    display(HTML(html_output))


def display_verification_result(result: VerificationResult):
    """
    Display complete verification result with bilingual support.

    Args:
        result: VerificationResult from verification pipeline

    Example:
        >>> display_verification_result(verification_result)
    """
    # Color coding for borders based on decision
    border_colors = {
        "APPROVED": "#28a745",
        "NEEDS_REVIEW": "#ffc107",
        "REJECTED": "#dc3545"
    }
    border_color = border_colors.get(result.decision, "#6c757d")

    payment_status = f"${result.payment_amount:.2f} APPROVED" if result.payment_approved else "NOT APPROVED"
    payment_color = "#28a745" if result.payment_approved else "#dc3545"

    # Score color based on approval likelihood
    if result.approval_score >= result.threshold_used:
        score_color = "#28a745"  # Green for approved
    elif result.approval_score >= 50:
        score_color = "#ffc107"  # Yellow for review
    else:
        score_color = "#dc3545"  # Red for reject

    # Truncate long text
    max_desc = 1500
    max_reasoning = 2000

    photo_desc = result.photo_description[:max_desc]
    if len(result.photo_description) > max_desc:
        photo_desc += "..."

    reasoning_en = result.verification_reasoning_en[:max_reasoning]
    if len(result.verification_reasoning_en) > max_reasoning:
        reasoning_en += "..."

    reasoning_es = result.verification_reasoning_es[:max_reasoning]
    if len(result.verification_reasoning_es) > max_reasoning:
        reasoning_es += "..."

    html = f"""
    <div style='border: 4px solid {border_color}; padding: 20px; margin: 15px 0; border-radius: 10px; background: white;'>
        <h2 style='color: black; font-weight: bold; margin-top: 0;'>
            VERIFICATION RESULT: {result.decision}
        </h2>

        <div style='display: grid; grid-template-columns: 1fr 1fr; gap: 20px;'>
            <div>
                <h4 style='color: black; font-weight: bold;'>Task Information</h4>
                <p style='color: black;'><b>Task ID:</b> {result.task_id}</p>
                <p style='color: black;'><b>Task:</b> {result.task_name}</p>
                <p style='color: black;'><b>Work Type:</b> {result.work_type}</p>
                <p style='color: black;'><b>Approval Threshold:</b> {result.threshold_used}%</p>
            </div>
            <div>
                <h4 style='color: black; font-weight: bold;'>Scores</h4>
                <p style='color: black;'><b>Gate Confidence:</b> {result.gate_confidence:.0f}%</p>
                <p style='color: black;'><b>APPROVAL SCORE:</b> <span style='font-size: 1.5em; font-weight: bold; color: {score_color};'>{result.approval_score:.0f}%</span></p>
                <p style='color: black;'><b>Payment:</b> <span style='color: {payment_color}; font-weight: bold;'>{payment_status}</span></p>
            </div>
        </div>

        <div style='background: #f0f0f0; padding: 10px; border-radius: 5px; margin: 10px 0;'>
            <p style='color: black; margin: 0;'><b>Score Interpretation:</b>
            0% = Definitely Reject | {result.threshold_used}%+ = Approve | 100% = Perfect</p>
        </div>

        <hr>

        <h4 style='color: black; font-weight: bold;'>Photo Description (Vision Model)</h4>
        <div style='background: #f8f9fa; padding: 10px; border-radius: 5px; max-height: 200px; overflow-y: auto;'>
            <pre style='white-space: pre-wrap; margin: 0; color: black;'>{photo_desc}</pre>
        </div>

        <hr>

        <h4 style='color: black; font-weight: bold;'>Verification Reasoning (English)</h4>
        <div style='background: #e8f4e8; padding: 10px; border-radius: 5px; max-height: 200px; overflow-y: auto;'>
            <pre style='white-space: pre-wrap; margin: 0; color: black;'>{reasoning_en}</pre>
        </div>

        <hr>

        <h4 style='color: black; font-weight: bold;'>Razonamiento de Verificacion (Espanol)</h4>
        <div style='background: #fff3e0; padding: 10px; border-radius: 5px; max-height: 200px; overflow-y: auto;'>
            <pre style='white-space: pre-wrap; margin: 0; color: black;'>{reasoning_es}</pre>
        </div>

        <hr>
        <p style='color: black; font-size: 0.9em;'><b>Timestamp:</b> {result.timestamp} | <b>Thinking Level:</b> {result.thinking_level}</p>
    </div>
    """
    display(HTML(html))


def display_payment(payment: PaymentRecord, worker: Worker):
    """
    Display payment record with bilingual notifications.

    Args:
        payment: The payment record to display
        worker: The worker receiving the payment

    Example:
        >>> display_payment(payment, worker)
    """
    notification_en, notification_es = generate_notification(payment, worker)

    html = f"""
    <div style='border: 3px solid #28a745; padding: 20px; margin: 15px 0; border-radius: 10px; background: white;'>
        <h2 style='color: black; font-weight: bold; margin-top: 0;'>PAYMENT INITIATED / PAGO INICIADO</h2>

        <div style='display: grid; grid-template-columns: 1fr 1fr; gap: 20px;'>
            <div>
                <h4 style='color: black; font-weight: bold;'>Payment Details</h4>
                <p style='color: black;'><b>Payment ID:</b> {payment.payment_id}</p>
                <p style='color: black;'><b>Worker:</b> {payment.worker_name}</p>
                <p style='color: black;'><b>Amount:</b> <span style='font-size: 1.3em; color: #28a745;'>${payment.amount:.2f}</span></p>
                <p style='color: black;'><b>Method:</b> {payment.payment_method.value}</p>
                <p style='color: black;'><b>Status:</b> {payment.status}</p>
            </div>
            <div>
                <h4 style='color: black; font-weight: bold;'>Verification Info</h4>
                <p style='color: black;'><b>Task ID:</b> {payment.task_id}</p>
                <p style='color: black;'><b>Approval Score:</b> {payment.verification_score:.0f}%</p>
                <p style='color: black;'><b>Approved By:</b> {payment.approved_by}</p>
                <p style='color: black;'><b>Created:</b> {payment.created_at}</p>
            </div>
        </div>

        <hr>

        <h4 style='color: black; font-weight: bold;'>Worker Notification (English)</h4>
        <div style='background: #e8f4e8; padding: 10px; border-radius: 5px;'>
            <pre style='white-space: pre-wrap; margin: 0; color: black;'>{notification_en}</pre>
        </div>

        <hr>

        <h4 style='color: black; font-weight: bold;'>Notificacion al Trabajador (Espanol)</h4>
        <div style='background: #fff3e0; padding: 10px; border-radius: 5px;'>
            <pre style='white-space: pre-wrap; margin: 0; color: black;'>{notification_es}</pre>
        </div>
    </div>
    """
    display(HTML(html))


def show_photo_gallery(photos_dir: Path, max_width: int = 250):
    """
    Display all photos in a gallery format.

    Args:
        photos_dir: Path to directory containing photos
        max_width: Maximum width for each thumbnail (default 250)

    Example:
        >>> from pathlib import Path
        >>> show_photo_gallery(Path("data/photos"))
    """
    photos = sorted(photos_dir.glob('*.[jJpP][pPnN][gG]*'))

    display(HTML(f"<h2>Photo Gallery / Galeria de Fotos ({len(photos)} photos)</h2>"))
    display(HTML("<p>These are the photos that will be processed by the verification system:</p>"))

    # Create a grid layout
    html_grid = "<div style='display: flex; flex-wrap: wrap; gap: 15px;'>"

    for photo in photos:
        html_grid += f"""
        <div style='border: 1px solid #ccc; padding: 10px; border-radius: 5px; text-align: center; max-width: {max_width + 20}px;'>
            <img src='{photo}' style='max-width: {max_width}px; max-height: {max_width}px; object-fit: contain;'>
            <p style='margin: 5px 0 0 0; font-size: 12px; word-wrap: break-word;'><b>{photo.name}</b></p>
        </div>
        """

    html_grid += "</div>"
    display(HTML(html_grid))


# ==============================================================================
# MODULE TEST
# ==============================================================================

if __name__ == "__main__":
    print("LuxtonPOC Display Formatters")
    print("=" * 40)
    print("\nThese functions are designed for Jupyter notebooks.")
    print("Import and use them in a notebook environment.")
    print("\nAvailable functions:")
    print("  - show_image(image_path, max_width, title)")
    print("  - display_classification(image_path, result)")
    print("  - display_verification_result(result)")
    print("  - display_payment(payment, worker)")
    print("  - show_photo_gallery(photos_dir)")
