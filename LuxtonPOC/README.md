# LuxtonPOC - CrossMod Task Verification System

**Proof of Concept for Luxton Capital & Clayton Homes**
**Vendor: Victory Square Partners**
**Date: February 2026**

## Executive Summary

This repository contains a proof-of-concept AI-powered construction task verification system designed for CrossMod modular home construction. The system enables:

1. **Photo-based task verification** - Workers submit photos of completed work
2. **AI-assisted review** - Vision and reasoning models analyze submissions
3. **Approval scoring** - Automated scores for supervisor review
4. **Same-day payment triggers** - Approved tasks can initiate instant payment
5. **Bilingual support** - English and Spanish output

## System Architecture

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                        CROSSMOD TASK VERIFICATION SYSTEM                     │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│  ┌──────────────┐    ┌──────────────────┐    ┌──────────────────────────┐  │
│  │   WORKER     │    │  CLASSIFICATION  │    │    VERIFICATION          │  │
│  │  SUBMISSION  │───▶│      GATE        │───▶│      PIPELINE            │  │
│  │              │    │                  │    │                          │  │
│  │ - Photo      │    │ Is this a        │    │ Stage 1: Vision Model    │  │
│  │ - Task ID    │    │ construction     │    │   (qwen3-vl:32b)         │  │
│  │ - Notes      │    │ photo?           │    │   → Photo Description    │  │
│  └──────────────┘    │                  │    │                          │  │
│                      │ YES ✓  /  NO ✗   │    │ Stage 2: Reasoning Model │  │
│                      └──────────────────┘    │   (gpt-oss:120b)         │  │
│                             │                │   → Verification + Score │  │
│                             │ NO             └──────────────────────────┘  │
│                             ▼                            │                  │
│                      ┌──────────────┐                    ▼                  │
│                      │   REJECTED   │         ┌──────────────────────┐     │
│                      │  Invalid     │         │   DECISION ENGINE    │     │
│                      │  Submission  │         │                      │     │
│                      └──────────────┘         │ Score >= threshold:  │     │
│                                               │   APPROVE            │     │
│                                               │ Score 50-threshold:  │     │
│                                               │   NEEDS REVIEW       │     │
│                                               │ Score < 50%: REJECT  │     │
│                                               └──────────────────────┘     │
│                                                          │                  │
│                                                          ▼                  │
│                                               ┌──────────────────────┐     │
│                                               │   PAYMENT TRIGGER    │     │
│                                               │   (Same-Day Pay)     │     │
│                                               └──────────────────────┘     │
└─────────────────────────────────────────────────────────────────────────────┘
```

## Quick Start

### Prerequisites

1. **Python 3.10+** installed
2. **Ollama** installed and running locally (https://ollama.ai/download)
3. Required Ollama models pulled:
   ```bash
   ollama pull qwen3-vl:32b    # Vision model
   ollama pull gpt-oss:120b    # Reasoning model
   ```

### Installation

```bash
# Clone or copy this repository
cd LuxtonPOC

# Create virtual environment
python -m venv .venv

# Activate virtual environment
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### Running the Demo

```bash
# Start Jupyter
jupyter notebook

# Open notebooks/demo.ipynb
```

Or run the verification directly:

```python
from src.config import CONFIG
from src.models.tasks import SAMPLE_TASKS, get_task_by_id
from src.verification.pipeline import verify_task_submission

# Verify a task
task = get_task_by_id("CM-001")
result = verify_task_submission(
    image_path="data/photos/IMG_1470.JPG",
    task=task,
    worker_notes="Completed first coat of paint"
)

print(f"Decision: {result.decision}")
print(f"Approval Score: {result.approval_score}%")
```

## Project Structure

```
LuxtonPOC/
├── README.md                 # This file
├── requirements.txt          # Python dependencies
├── setup.py                  # Package setup (optional)
├── .gitignore               # Git ignore rules
│
├── src/                     # Source code
│   ├── __init__.py
│   ├── config.py            # Configuration settings
│   │
│   ├── models/              # Data structures
│   │   ├── __init__.py
│   │   ├── enums.py         # WorkType, PaymentMethod enums
│   │   ├── tasks.py         # CrossModTask dataclass
│   │   ├── classification.py # ClassificationResult dataclass
│   │   ├── verification.py  # VerificationResult dataclass
│   │   └── payment.py       # PaymentRecord, Worker dataclasses
│   │
│   ├── classification/      # Photo classification gate
│   │   ├── __init__.py
│   │   ├── gate.py          # classify_photo, refine_and_translate
│   │   └── cache.py         # Classification caching system
│   │
│   ├── verification/        # Task verification pipeline
│   │   ├── __init__.py
│   │   ├── photo_description.py  # Vision model analysis
│   │   ├── scoring.py       # Approval score extraction
│   │   └── pipeline.py      # Main verification workflow
│   │
│   ├── payment/             # Payment processing
│   │   ├── __init__.py
│   │   └── workflow.py      # Payment creation and notifications
│   │
│   └── display/             # Display and formatting
│       ├── __init__.py
│       └── formatters.py    # HTML display functions
│
├── notebooks/               # Jupyter notebooks
│   └── demo.ipynb           # Interactive demonstration
│
├── data/                    # Data files
│   ├── photos/              # Sample construction photos
│   └── cache/               # Classification cache
│
├── tests/                   # Unit tests
│   └── __init__.py
│
└── docs/                    # Additional documentation
    └── api.md               # API reference (future)
```

## Key Components

### 1. Classification Gate (`src/classification/`)

The classification gate determines if a submitted photo is construction-related before running full verification. This:

- **Saves resources** - Non-construction photos rejected immediately
- **Improves accuracy** - Verification focuses on relevant content
- **Catches fraud** - Workers can't submit random photos for payment

Two-stage process:
1. Vision model (qwen3-vl:32b) classifies the photo
2. Reasoning model (gpt-oss:120b) refines and translates to Spanish

### 2. Verification Pipeline (`src/verification/`)

For photos that pass the gate:

1. **Photo Description** - Vision model creates detailed documentation
2. **Verification Reasoning** - Reasoning model analyzes against task criteria
3. **Approval Scoring** - 0-100% score where:
   - 0% = Definitely reject (work not complete)
   - 50% = Uncertain, needs human review
   - 100% = Definitely approve (work complete)
4. **Spanish Translation** - Bilingual output for diverse workforce

### 3. Work-Type Thresholds

Different work types have different approval thresholds based on safety criticality:

| Work Type  | Approval Threshold | Description |
|------------|-------------------|-------------|
| Structural | 85% | Safety-critical structural work |
| Electrical | 80% | Code compliance required |
| Plumbing   | 75% | Water damage risk |
| HVAC       | 75% | System functionality critical |
| Drywall    | 70% | Quality finish required |
| Painting   | 65% | Primarily aesthetic |
| Flooring   | 70% | Installation quality |
| Finishing  | 70% | Detail work |
| Exterior   | 75% | Weather protection |
| Site Work  | 70% | Drainage and access |

### 4. Payment Workflow (`src/payment/`)

When a task is approved, the system can trigger same-day payment:

- **ACH Direct Deposit** - Traditional bank transfer
- **Prepaid Card** - Instant card load
- **Cash Pickup** - Cash available at pickup location
- **Digital Wallet** - Mobile payment

## Configuration

Edit `src/config.py` to customize:

```python
CONFIG = {
    'vision_model': 'qwen3-vl:32b',      # Vision model for photo analysis
    'reasoning_model': 'gpt-oss:120b',    # Reasoning model for verification
    'photos_dir': Path('data/photos'),    # Photo directory
    'cache_dir': Path('data/cache'),      # Cache directory
    'default_thinking_level': 'medium',   # Reasoning depth (low/medium/high)
}
```

## API Usage

### Classify a Photo

```python
from src.classification.gate import classify_photo

result = classify_photo("path/to/photo.jpg")
print(f"Is Construction: {result.is_construction}")
print(f"Confidence: {result.confidence}%")
print(f"English: {result.reasoning_en}")
print(f"Spanish: {result.reasoning_es}")
```

### Verify a Task Submission

```python
from src.verification.pipeline import verify_task_submission
from src.models.tasks import get_task_by_id

task = get_task_by_id("CM-001")
result = verify_task_submission(
    image_path="path/to/photo.jpg",
    task=task,
    worker_notes="Completed the work",
    thinking_level="high"
)

print(f"Decision: {result.decision}")
print(f"Approval Score: {result.approval_score}%")
print(f"Payment Approved: {result.payment_approved}")
```

### Create a Payment

```python
from src.payment.workflow import create_payment, generate_notification
from src.models.payment import Worker, PaymentMethod

worker = Worker(
    worker_id="W001",
    name="Juan Garcia",
    preferred_language="es",
    payment_method=PaymentMethod.PREPAID_CARD,
    phone="555-0101"
)

payment = create_payment(verification_result, worker)
notification_en, notification_es = generate_notification(payment, worker)
```

## Testing

```bash
# Run all tests
pytest tests/

# Run with coverage
pytest tests/ --cov=src
```

## License

Proprietary - Victory Square Partners for Luxton Capital & Clayton Homes

## Contact

Victory Square Partners
*Prepared for Luxton Capital and Clayton Homes*
