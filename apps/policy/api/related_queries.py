from django.db.models import Q

from apps.activity.models import Activity
from apps.attachments.models import Attachment


def activities_for_policy(policy):
    if not policy.PolicyID:
        return Activity.objects.none()
    return Activity.objects.filter(
        AssociatedToType__icontains="Policy",
        AssociatedToID=policy.PolicyID,
    ).distinct()


def attachments_for_policy(policy):
    if not policy.PolicyID:
        return Attachment.objects.none()
    return Attachment.objects.filter(
        attachedtos__attachedtoitem__AttachedToType__icontains="Policy",
        attachedtos__attachedtoitem__AttachedToID=policy.PolicyID,
    ).distinct()


def attachments_for_activity(activity):
    if not activity.ActivityID:
        return Attachment.objects.none()
    return Attachment.objects.filter(
        attachedtos__attachedtoitem__AttachedToType__icontains="Activity",
        attachedtos__attachedtoitem__AttachedToID=activity.ActivityID,
    ).distinct()


def activities_for_account(account_type_code, account_id):
    if not account_id:
        return Activity.objects.none()
    return Activity.objects.filter(
        AccountTypeCode=account_type_code,
        AccountID=account_id,
    ).distinct()


def attachments_for_account(account_type_code, account_id):
    if not account_id:
        return Attachment.objects.none()
    return Attachment.objects.filter(
        AccountTypeCode=account_type_code,
        AccountID=account_id,
    ).distinct()
