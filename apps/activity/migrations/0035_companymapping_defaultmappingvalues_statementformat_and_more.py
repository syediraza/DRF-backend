from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ('company', '0031_alter_notificationtag_options_and_more'),
        ('policy', '0016_alter_policy_source'),
        ('broker', '0013_broker_syncstatus_broker_synctimestamp'),
        ('activity', '0034_alter_closedetailvalue_closedreason'),
    ]

    operations = [
        migrations.CreateModel(
            name='CompanyMapping',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('Broker', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.CASCADE, related_name='ActivityBrokerMapping', to='broker.broker')),
                ('Company', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.CASCADE, related_name='ActivityCompanyMapping', to='company.company')),
            ],
            options={
                'verbose_name_plural': 'Company Mappings',
            },
        ),
        migrations.CreateModel(
            name='DefaultMappingValues',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('Value', models.CharField(max_length=30)),
            ],
            options={
                'verbose_name_plural': 'Default Mapping Values',
            },
        ),
        migrations.CreateModel(
            name='StatementFormat',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('Format', models.CharField(blank=True, max_length=30, null=True)),
                ('FileExtension', models.CharField(blank=True, max_length=4, null=True)),
            ],
            options={
                'verbose_name_plural': 'Statement Formats',
            },
        ),
        migrations.CreateModel(
            name='TransactionType',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('FromValue', models.CharField(max_length=60)),
                ('ToValue', models.CharField(max_length=30)),
            ],
            options={
                'verbose_name_plural': 'Transaction Types',
            },
        ),
        migrations.CreateModel(
            name='PolicyActivity',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('ActivityCode', models.CharField(blank=True, max_length=10, null=True)),
                ('PolicyNumber', models.CharField(blank=True, max_length=60, null=True)),
                ('LineType', models.CharField(blank=True, max_length=12, null=True)),
                ('PolicyType', models.CharField(blank=True, max_length=30, null=True)),
                ('EffectiveDate', models.DateField(blank=True, null=True)),
                ('ExpirationDate', models.DateField(blank=True, null=True)),
                ('Premium', models.DecimalField(blank=True, decimal_places=2, max_digits=10, null=True)),
                ('CommissionRate', models.DecimalField(blank=True, decimal_places=2, max_digits=10, null=True)),
                ('CommissionAmount', models.DecimalField(blank=True, decimal_places=2, max_digits=10, null=True)),
                ('BillingType', models.CharField(blank=True, max_length=30, null=True)),
                ('ClientName', models.CharField(blank=True, max_length=120, null=True)),
                ('TransactionType', models.CharField(blank=True, max_length=60, null=True)),
                ('Status', models.CharField(blank=True, max_length=30, null=True)),
                ('TransactionDate', models.DateField(blank=True, null=True)),
                ('TransactionAmount', models.DecimalField(blank=True, decimal_places=2, max_digits=10, null=True)),
                ('AgencyCode', models.CharField(blank=True, max_length=30, null=True)),
                ('ProcessDate', models.DateField(blank=True, null=True)),
                ('ClientID', models.IntegerField(blank=True, null=True)),
                ('PolicyID', models.IntegerField(blank=True, null=True)),
                ('ActionType', models.CharField(blank=True, max_length=60, null=True)),
                ('CompanyLookupCode', models.CharField(blank=True, max_length=12, null=True)),
                ('ImportMessage', models.CharField(blank=True, max_length=120, null=True)),
                ('ImportStatus', models.CharField(blank=True, max_length=120, null=True)),
                ('Policy', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.CASCADE, to='policy.policy')),
            ],
        ),
        migrations.CreateModel(
            name='MappingValue',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('FromValue', models.CharField(blank=True, max_length=30, null=True)),
                ('CompanyMapping', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, to='activity.companymapping')),
                ('ToValue', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.CASCADE, to='activity.defaultmappingvalues')),
            ],
            options={
                'verbose_name_plural': 'Mapping Values',
            },
        ),
        migrations.CreateModel(
            name='MappingRule',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('Field', models.CharField(blank=True, max_length=30, null=True)),
                ('Rule', models.CharField(blank=True, max_length=120, null=True)),
                ('CompanyMapping', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, to='activity.companymapping')),
            ],
            options={
                'verbose_name_plural': 'Mapping Rules',
            },
        ),
        migrations.AddField(
            model_name='companymapping',
            name='Format',
            field=models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, to='activity.statementformat'),
        ),
    ]
