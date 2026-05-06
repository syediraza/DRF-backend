"""Resolve a user request's display identity (name / email / role).

For *add* requests the identity comes straight from the submitted form fields.
For *edit*/*remove* requests the form only carries ``AffiliateUserEmail`` (the
existing user), so name and role are derived from that user — the single source
of truth. Shared by the serializer (table display) and the email helpers.
"""

from __future__ import annotations

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group

User = get_user_model()


# Short label (as shown on the affiliate request form) -> Django Group name
# (seeded in arc/core/migrations/0038_add_groups.py).
ROLE_GROUP_ALIASES = {
    "Principal": "Affiliate Principal",
    "Accounting": "Affiliate Accounting User",
    "Producer Unrestricted": "Affiliate Producer/Agent Unrestricted",
    "Producer Restricted": "Affiliate Producer/Agent Restricted",
    "CSR": "Affiliate Unlicensed CSR/Data Entry",
}

# Reverse, keyed by lowercased group name -> short label (for display).
_GROUP_NAME_TO_LABEL = {
    group.lower(): label for label, group in ROLE_GROUP_ALIASES.items()
}
# Set of known affiliate-role group names (lowercased), to filter a user's
# groups down to their affiliate role(s) only.
_AFFILIATE_GROUP_NAMES = set(_GROUP_NAME_TO_LABEL)


def resolve_role_group(role_value):
    """Resolve a request's Role value to its Django Group.

    Accepts either the exact Group name (e.g. "Affiliate Principal") or the
    short label used by the affiliate request form (e.g. "Principal").
    """
    if not role_value:
        return None
    key = role_value.strip()
    group = Group.objects.filter(name__iexact=key).first()
    if group:
        return group
    alias = ROLE_GROUP_ALIASES.get(key.title()) or ROLE_GROUP_ALIASES.get(key)
    if alias:
        return Group.objects.filter(name__iexact=alias).first()
    return None


def group_display_label(group_name):
    """Short label for a Group name, falling back to the name itself."""
    return _GROUP_NAME_TO_LABEL.get((group_name or "").lower(), group_name)


def _user_full_name(user):
    name = f"{user.first_name} {user.last_name}".strip()
    return name or user.username


def _user_role_label(user):
    """The user's role(s) for display, joined (or '').

    Resolution order so the column is never wrongly blank:
      1. standard affiliate-role groups (short labels), then
      2. portal Admin Roles (AccessRole) — used for staff users, then
      3. any other Django group the user belongs to.
    """
    names = list(user.groups.values_list("name", flat=True))
    affiliate = [group_display_label(n) for n in names if n.lower() in _AFFILIATE_GROUP_NAMES]
    if affiliate:
        return ", ".join(affiliate)
    access = [
        name for name in user.access_roles.values_list("role__name", flat=True) if name
    ]
    if access:
        return ", ".join(access)
    return ", ".join(group_display_label(n) for n in names)


def _user_type_value(user):
    """Machine value for the user-type badge: superuser / staff / affiliate."""
    if user is None:
        return "affiliate"
    if user.is_superuser:
        return "superuser"
    if user.is_staff:
        return "staff"
    return "affiliate"


def resolve_request_identity(user_request, *, target_user=None):
    """Return {"name", "email", "role", "user_type"} for display.

    ``target_user`` may be supplied (e.g. from a batched lookup) to avoid a
    per-call query for edit/remove requests. Values fall back to "".
    """
    if user_request.RequestType == "add":
        name = f"{user_request.FirstName or ''} {user_request.LastName or ''}".strip()
        created = user_request.CreatedUser
        # Use the affiliate form's role string; for admin-created users (no form
        # role) fall back to the created user's actual role(s) — e.g. a staff
        # user's assigned Admin Role.
        role = (user_request.Role or "").strip()
        if not role and created is not None:
            role = _user_role_label(created)
        return {
            "name": name,
            "email": (user_request.Email or "").strip(),
            "role": role,
            "user_type": _user_type_value(created),
        }

    email = (user_request.AffiliateUserEmail or user_request.Email or "").strip()
    target = target_user
    if target is None and email:
        target = User.objects.filter(email__iexact=email).first()

    if target is None:
        return {"name": "", "email": email, "role": "", "user_type": "affiliate"}

    return {
        "name": _user_full_name(target),
        "email": email,
        "role": _user_role_label(target),
        "user_type": _user_type_value(target),
    }
