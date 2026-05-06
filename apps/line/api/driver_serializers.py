from rest_framework import serializers

from apps.line.models import Driver


class DriverListSerializer(serializers.ModelSerializer):
    DateOfBirth = serializers.DateTimeField(format="%m/%d/%Y", allow_null=True)
    HireDate = serializers.DateTimeField(format="%m/%d/%Y", allow_null=True)

    class Meta:
        model = Driver
        fields = [
            "id",
            "DriverID",
            "DriverNumber",
            "Name",
            "DriverTypeCode",
            "GenderCode",
            "StateLicensed",
            "DriverLicenseNumber",
            "DateOfBirth",
            "HireDate",
            "YearsExperience",
            "YearLicensed",
            "Timestamp",
            "BroadenedNoFault",
            "CompanyDriverNumber",
            "DriveOtherCar",
            "IsReadOnly",
            "LineID",
            "MaritalStatusCode",
            "SocialSecurityNumber",
            "UseVehicleID",
            "VehicleUsagePercentage",
            "CarrierSubmissionID",
            "MarketingLineID",
        ]


class DriverWriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Driver
        fields = [
            "Name",
            "DriverID",
            "DriverNumber",
            "DriverTypeCode",
            "GenderCode",
            "StateLicensed",
            "DriverLicenseNumber",
            "DateOfBirth",
            "HireDate",
            "YearsExperience",
            "YearLicensed",
            "BroadenedNoFault",
            "CompanyDriverNumber",
            "DriveOtherCar",
            "IsReadOnly",
            "LineID",
            "MaritalStatusCode",
            "SocialSecurityNumber",
            "UseVehicleID",
            "VehicleUsagePercentage",
            "CarrierSubmissionID",
            "MarketingLineID",
        ]
