from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('activity', '0055_plaffiliatesubmission_is_draft_and_more'),
    ]

    operations = [
        migrations.CreateModel(
            name='PLAffiliateFormConfig',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('coverage_type', models.CharField(help_text='Example: Homeowners, Personal Auto, Both Home and Personal Auto, or Default', max_length=255, unique=True)),
                ('activity_code', models.CharField(blank=True, max_length=50, null=True)),
                ('who_owner_code', models.CharField(blank=True, max_length=50, null=True)),
                ('owner_type', models.CharField(blank=True, help_text='Employee or WorkGroup', max_length=100, null=True)),
                ('is_active', models.BooleanField(default=True, help_text='Enable or disable this coverage configuration')),
            ],
            options={
                'verbose_name': 'PL Affiliate Form Configuration',
                'verbose_name_plural': 'PL Affiliate Form Configurations',
                'ordering': ['coverage_type'],
            },
        ),
    ]
