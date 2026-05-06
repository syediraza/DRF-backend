from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('core', '0062_changelogversion_audience'),
    ]

    operations = [
        migrations.AddField(
            model_name='useractionlog',
            name='entity_id',
            field=models.CharField(blank=True, max_length=80, null=True),
        ),
        migrations.AddField(
            model_name='useractionlog',
            name='entity_type',
            field=models.CharField(blank=True, max_length=60, null=True),
        ),
        migrations.AddField(
            model_name='useractionlog',
            name='ip_address',
            field=models.GenericIPAddressField(blank=True, null=True),
        ),
        migrations.AddField(
            model_name='useractionlog',
            name='method',
            field=models.CharField(blank=True, max_length=10, null=True),
        ),
        migrations.AddField(
            model_name='useractionlog',
            name='query_string',
            field=models.TextField(blank=True, null=True),
        ),
        migrations.AddField(
            model_name='useractionlog',
            name='referrer',
            field=models.CharField(blank=True, max_length=500, null=True),
        ),
        migrations.AddField(
            model_name='useractionlog',
            name='status_code',
            field=models.PositiveSmallIntegerField(blank=True, null=True),
        ),
        migrations.AddField(
            model_name='useractionlog',
            name='url_name',
            field=models.CharField(blank=True, max_length=120, null=True),
        ),
    ]
