from django.conf import settings
from storages.backends.gcloud import GoogleCloudStorage


class PublicMediaStorage(GoogleCloudStorage):
    bucket_name = settings.GS_PUBLIC_BUCKET_NAME
    default_acl = 'publicRead'


class PrivateMediaStorage(GoogleCloudStorage):
    bucket_name = settings.GS_PRIVATE_BUCKET_NAME
    default_acl = None
