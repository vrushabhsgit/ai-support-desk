"""
common/permissions.py - the permission catalogue for the AI Support Desk.

A permission is a ``resource:action`` string ("faq:read", "tickets:manage", ...).
Every user gets a role, and each role has a default set of permissions. An admin
can override the defaults for a single user by storing a custom, space-separated
list in ``users.scopes`` (None means "use the role defaults").

The same catalogue is used by:
  * the FastAPI backend   - to put the scopes inside the JWT at login,
  * the MCP server        - to decide which tools exist for a caller,
  * the Manage users UI   - to render the permission checkboxes.
"""

from __future__ import annotations

# ---------------------------------------------------------------------------
# The full catalogue, in the order the UI should show it.
# Keep this list as the single source of truth: role defaults and custom
# permissions are validated against it.
# ---------------------------------------------------------------------------
ALL_SCOPES: list[str] = [
    # Knowledge base
    "faq:read",
    "faq:write",
    # Courses & own data
    "courses:read",
    "courses:purchase",
    "me:read",
    # Tickets
    "tickets:read",
    "tickets:read_all",
    "tickets:create",
    "tickets:reply",
    "tickets:manage",
    # Learners
    "learners:read",
    # Access management
    "access:extend",
    "access:extend_unlimited",
    "enrollments:remove",
    # Certificates
    "certificates:issue",
    # Reporting & administration
    "stats:read",
    "users:manage",
]

# Human-readable label for each scope (used by the Manage users panel).
SCOPE_LABELS: dict[str, str] = {
    "faq:read": "Search the FAQ knowledge base",
    "faq:write": "Add / publish FAQs",
    "courses:read": "View the course catalogue",
    "courses:purchase": "Buy courses (simulated payment)",
    "me:read": "View own enrollments, payments and certificates",
    "tickets:read": "Open own support tickets",
    "tickets:read_all": "View every support ticket and internal notes",
    "tickets:create": "Raise support tickets",
    "tickets:reply": "Reply to own support tickets",
    "tickets:manage": "Assign, reply to and close any ticket",
    "learners:read": "Search learners and view their details",
    "access:extend": "Extend course access (max 30 days)",
    "access:extend_unlimited": "Extend course access without a day limit",
    "enrollments:remove": "Remove a learner from a course",
    "certificates:issue": "Issue course certificates",
    "stats:read": "View support and payment statistics",
    "users:manage": "Create users and manage roles / permissions",
}

# ---------------------------------------------------------------------------
# Role defaults. These are exactly the scopes documented in the README.
# ---------------------------------------------------------------------------
ROLE_SCOPES: dict[str, list[str]] = {
    "learner": [
        "faq:read",
        "courses:read",
        "courses:purchase",
        "me:read",
        "tickets:read",
        "tickets:create",
        "tickets:reply",
    ],
    "support": [
        "faq:read",
        "courses:read",
        "tickets:read",
        "tickets:read_all",
        "tickets:manage",
        "learners:read",
        "access:extend",
        "enrollments:remove",
    ],
    # Administrators get every permission, including the learner tools, so the
    # "full access" account really can exercise all 26 tools.
    "admin": list(ALL_SCOPES),
}


def effective_scopes(role: str, custom: str | list[str] | None = None) -> list[str]:
    """Return the permissions a user actually has.

    ``custom`` is what is stored in ``users.scopes``:
      * ``None`` -> the role defaults,
      * a space-separated string (or a list) -> exactly those permissions.

    Unknown scope names are ignored so a stale database row can never grant a
    permission that no longer exists in the catalogue.
    """
    if custom is None:
        return list(ROLE_SCOPES.get(role, []))

    if isinstance(custom, str):
        requested = custom.split()
    else:
        requested = list(custom)

    return [scope for scope in ALL_SCOPES if scope in requested]


def has_scope(role: str, custom: str | list[str] | None, scope: str) -> bool:
    """Convenience helper used outside the request cycle (tests, scripts)."""
    return scope in effective_scopes(role, custom)
