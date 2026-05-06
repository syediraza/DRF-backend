"""Shared user-provisioning helpers (reused by the admin user CRUD and the
invitation-approval onboarding flow)."""

from __future__ import annotations

from rest_framework import serializers

from apps.broker.models import Broker
from apps.core.models import AffiliateUser, Role


def link_affiliate_user(user, affiliate_id=None, role_id=None):
    """Attach (or update) the AffiliateUser row that ties ``user`` to a Broker
    and optional Role.

    Affiliate users are a base ``User`` plus an ``AffiliateUser`` row linking
    them to a Broker (and optionally a Role); admins get no such row. Returns
    the AffiliateUser instance, or None when neither affiliate nor role is
    supplied. Raises ``serializers.ValidationError`` for unknown ids so callers
    in the DRF layer surface field errors consistently.
    """
    if not affiliate_id and not role_id:
        return None

    affiliate = None
    if affiliate_id:
        try:
            affiliate = Broker.objects.get(id=affiliate_id)
        except Broker.DoesNotExist:
            raise serializers.ValidationError({"affiliate": ["Affiliate not found."]})

    role = None
    if role_id:
        try:
            role = Role.objects.get(id=role_id)
        except Role.DoesNotExist:
            raise serializers.ValidationError({"role": ["Role not found."]})

    au, _ = AffiliateUser.objects.get_or_create(User=user)
    au.Affiliate = affiliate
    au.Role = role
    au.save()
    return au
