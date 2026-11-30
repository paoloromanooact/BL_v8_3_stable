"""BQ-HMI forward-only comparison (draft rev. 5.1 §6, rules of Codex 30 Nov): blocks and masks.

Kept apart from bq_cv.py, whose hash the running CV jobs check at their end. Synthetic use only until the freeze.
"""
from __future__ import annotations

import numpy as np

from . import bq_core as B
from .bq_cv import cv_blocks

FORWARD_FIRST = 6                     # blocks 6-9 of cv_blocks are the four forward verification blocks


def forward_blocks(n_t):
    """The ten contiguous intervals of cv_blocks (remainder to the first ones); the first six are the initial training,
    the last four (b = 0-3 -> cv_blocks 6-9) are verified in order."""
    return cv_blocks(n_t)[FORWARD_FIRST:]


def forward_masks(d: B.Design, block):
    """Verification = the CRs of the block; training = every record with CR before its start (buffer 0; earlier forward
    blocks become training after their score), minus every record of a family present in the verification."""
    lo, hi = block
    ver = (d.t >= lo) & (d.t <= hi)
    train = (d.t < lo) & ~np.isin(d.fam, d.fam[ver])
    return train, ver
