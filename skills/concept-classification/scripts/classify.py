# /// script
# requires-python = ">=3.10"
# dependencies = ["pyyaml>=6", "pydantic>=2.11", "linkml-runtime>=1.8"]
# ///
"""Classify the classes of a LinkML model under an ontological framework.

Origin: `meaningfy-ws/vaultsmith-meaningfy-tenant`, commit `b6052aaf`, imported and adapted.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from classifier.entrypoints.cli import main

if __name__ == "__main__":
    sys.exit(main())
