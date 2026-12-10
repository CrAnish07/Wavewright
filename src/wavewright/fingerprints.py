"""Compatibility exports; acoustic fingerprinting now lives in duplicates."""

from .duplicates.acoustic import (
    CHROMAPRINT_MAX_ALIGN_OFFSET, CHROMAPRINT_MAX_BIT_ERROR,
    CHROMAPRINT_MIN_FRAMES, CHROMAPRINT_SIMILARITY_THRESHOLD,
    _chromaprint_similarity, _decoded_feature_similarity,
    _decoded_signal_similarity, _read_chromaprint, _read_spectral_fingerprint,
    chromaprint_command,
)
