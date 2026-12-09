"""Explicit Azure Managed Identity credential provider; no developer-credential fallback."""
from __future__ import annotations

import logging
import os
from datetime import datetime, timezone
from typing import Any

from azure.identity import ManagedIdentityCredential

log = logging.getLogger("engineering_ops.identity")
_credential = None
_auth_metadata: dict[str, Any] | None = None


def initialize_managed_identity():
    """Acquire an ARM-scoped token and cache the credential; never expose the token."""
    global _credential, _auth_metadata
    if _credential is not None and _auth_metadata is not None:
        return _credential, dict(_auth_metadata)

    started = datetime.now(timezone.utc)
    client_id = os.getenv("AZURE_CLIENT_ID", "").strip() or None
    identity_type = "User Assigned" if client_id else "System Assigned"
    try:
        credential = (
            ManagedIdentityCredential(client_id=client_id)
            if client_id else ManagedIdentityCredential()
        )
        token = credential.get_token("https://management.azure.com/.default")
        metadata = {
            "authentication_method": "Azure Managed Identity",
            "identity_type": identity_type,
            "execution_environment": os.getenv("EXECUTION_ENVIRONMENT", "Azure VM"),
            "authentication_status": "success",
            "authorization_model": "Azure RBAC",
            "access_mode": "read_only",
            "authentication_checked_at_utc": started.isoformat(),
            "token_expires_at_epoch": int(token.expires_on),
        }
        _credential, _auth_metadata = credential, metadata
        log.info(
            "Azure Managed Identity authentication successful "
            "(identity_type=%s, execution_environment=%s)",
            identity_type, metadata["execution_environment"]
        )
        return credential, dict(metadata)
    except Exception as exc:
        log.exception("Azure Managed Identity authentication failed (error_type=%s)", type(exc).__name__)
        raise RuntimeError(
            "Azure Managed Identity authentication failed. Verify VM identity is enabled "
            "and token acquisition is available."
        ) from exc


def get_managed_identity_credential():
    return initialize_managed_identity()[0]


def get_auth_metadata():
    return initialize_managed_identity()[1]
