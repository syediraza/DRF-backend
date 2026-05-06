from django.db import models
from django.db.models.signals import pre_save, post_delete

from apps.broker.models import BrokerAvatar
from apps.core.models import CorporateContact, User


def _delete_old_file_on_change(sender, instance, **kwargs):
    if not instance.pk:
        return
    try:
        old = sender.objects.get(pk=instance.pk)
    except sender.DoesNotExist:
        return
    for field in sender._meta.fields:
        if not isinstance(field, models.FileField):
            continue
        old_file = getattr(old, field.name, None)
        new_file = getattr(instance, field.name, None)
        if old_file and old_file != new_file:
            old_file.delete(save=False)


def _delete_file_on_delete(sender, instance, **kwargs):
    for field in sender._meta.fields:
        if not isinstance(field, models.FileField):
            continue
        file = getattr(instance, field.name, None)
        if file:
            file.delete(save=False)


for model in [User, CorporateContact, BrokerAvatar]:
    pre_save.connect(_delete_old_file_on_change, sender=model, weak=False)
    post_delete.connect(_delete_file_on_delete, sender=model, weak=False)
