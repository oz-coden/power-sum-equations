"""Current version 2 reference API; powersum.model retains explicit v1 compatibility."""
from .v2 import Equation, Subject, properties, normal_form

__all__ = ["Equation", "Subject", "properties", "normal_form"]
