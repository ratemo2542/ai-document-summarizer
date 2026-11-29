"""Application-specific exceptions."""


class DocsumError(Exception):
    """Base exception for expected application errors."""


class UnsupportedFileTypeError(DocsumError):
    """Raised when a file extension is not supported."""


class DocumentLimitError(DocsumError):
    """Raised when a document exceeds configured safety limits."""


class DocumentReadError(DocsumError):
    """Raised when a supported document cannot be read safely."""
