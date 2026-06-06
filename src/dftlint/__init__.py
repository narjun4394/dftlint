"""DFTLint public package interface."""

from .analyzer import analyze_design
from .config import Config, load_config
from .model import Finding, Report, Severity

__all__ = [
    "Config",
    "Finding",
    "Report",
    "Severity",
    "analyze_design",
    "load_config",
]

__version__ = "0.1.0"
