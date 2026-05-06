from rest_framework import serializers

from apps.core.models import AffiliateUser


class AffiliateUserListSerializer(serializers.ModelSerializer):
    user_id = serializers.IntegerField(source="User.id", read_only=True)
    username = serializers.CharField(source="User.username", read_only=True)
    email = serializers.CharField(source="User.email", read_only=True)
    first_name = serializers.CharField(source="User.first_name", read_only=True)
    last_name = serializers.CharField(source="User.last_name", read_only=True)
    is_active = serializers.BooleanField(source="User.is_active", read_only=True)
    affiliate_id = serializers.IntegerField(source="Affiliate.id", read_only=True, allow_null=True)
    affiliate_name = serializers.CharField(source="Affiliate.AccountName", read_only=True, allow_null=True)
    affiliate_lookup_code = serializers.CharField(source="Affiliate.LookupCode", read_only=True, allow_null=True)
    role_id = serializers.IntegerField(source="Role.id", read_only=True, allow_null=True)
    role_name = serializers.CharField(source="Role.Name", read_only=True, allow_null=True)

    class Meta:
        model = AffiliateUser
        fields = [
            "id",
            "user_id",
            "username",
            "email",
            "first_name",
            "last_name",
            "is_active",
            "affiliate_id",
            "affiliate_name",
            "affiliate_lookup_code",
            "role_id",
            "role_name",
        ]
