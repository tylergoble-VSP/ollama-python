# LuxtonPOC Documentation

This directory contains additional documentation for the CrossMod Task Verification System.

## Contents

- **api.md** (future): API reference documentation
- **deployment.md** (future): Deployment guide
- **user-guide.md** (future): User guide for supervisors and workers

## Quick Links

- [Main README](../README.md): Overview and quick start
- [Source Code](../src/): Python source modules
- [Demo Notebook](../notebooks/demo.ipynb): Interactive demonstration

## Architecture Overview

The system consists of four main components:

1. **Classification Gate** (`src/classification/`)
   - Filters construction photos from non-construction
   - Two-stage: Vision model + Reasoning model
   - Bilingual output (English/Spanish)

2. **Verification Pipeline** (`src/verification/`)
   - Task-focused photo analysis
   - Approval scoring (0-100%)
   - Work-type-specific thresholds

3. **Payment Workflow** (`src/payment/`)
   - Same-day payment triggers
   - Multiple payment methods
   - Bilingual notifications

4. **Display Formatters** (`src/display/`)
   - Jupyter notebook HTML output
   - Color-coded status indicators
   - Bilingual content display
