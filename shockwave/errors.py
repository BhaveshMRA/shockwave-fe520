"""The one error type ShockWave raises.

Every module turns low-level problems (bad dates, missing tickers, network
failures, too little data) into a ShockwaveError with a plain-English message,
so users see *what went wrong and how to fix it* instead of a long traceback.
"""


class ShockwaveError(Exception):
    """A user-facing error with a friendly explanation."""
