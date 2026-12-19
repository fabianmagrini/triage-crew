"""Triage Crew: a three-Bot PR review team for OpenBot."""

from importlib.metadata import PackageNotFoundError, version

try:
    __version__ = version("triage-crew")
except PackageNotFoundError:  # running from a source tree without an install
    __version__ = "0.0.0+local"
