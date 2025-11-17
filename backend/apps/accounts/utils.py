"""
Utility functions for accounts app.
"""
from django.contrib.auth import get_user_model

User = get_user_model()


def get_client_ip(request):
    """
    Extract client IP address from request.
    Handles proxy headers (X-Forwarded-For).
    """
    x_forwarded_for = request.META.get("HTTP_X_FORWARDED_FOR")
    if x_forwarded_for:
        ip = x_forwarded_for.split(",")[0].strip()
    else:
        ip = request.META.get("REMOTE_ADDR")
    return ip


def validate_file_size(file, max_size_mb=10):
    """
    Validate file size.
    Args:
        file: File object
        max_size_mb: Maximum size in MB
    Returns:
        tuple: (is_valid, error_message)
    """
    max_size_bytes = max_size_mb * 1024 * 1024
    if file.size > max_size_bytes:
        return False, f"File size exceeds {max_size_mb}MB limit"
    return True, None


def validate_file_type(file, allowed_types=None):
    """
    Validate file type based on extension.
    Args:
        file: File object
        allowed_types: List of allowed extensions (e.g., ['.pdf', '.jpg'])
    Returns:
        tuple: (is_valid, error_message)
    """
    if allowed_types is None:
        allowed_types = [".pdf", ".jpg", ".jpeg", ".png", ".doc", ".docx"]

    file_ext = "." + file.name.split(".")[-1].lower() if "." in file.name else ""
    if file_ext not in allowed_types:
        return False, f"File type not allowed. Allowed types: {', '.join(allowed_types)}"
    return True, None

