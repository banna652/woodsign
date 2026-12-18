from django.db import migrations, models


def to_status(apps, schema_editor):
    Enquiry = apps.get_model("catalog", "Enquiry")
    Enquiry.objects.filter(is_handled=True).update(status="closed")


class Migration(migrations.Migration):
    dependencies = [("catalog", "0002_banner")]

    operations = [
        migrations.AddField("enquiry", "customer_type", models.CharField(choices=[("retail", "Individual customer"), ("shop", "Shop / Dealer"), ("business", "Other business")], default="retail", max_length=10)),
        migrations.AddField("enquiry", "business_name", models.CharField(blank=True, max_length=150)),
        migrations.AddField("enquiry", "city", models.CharField(blank=True, max_length=80)),
        migrations.AddField("enquiry", "quantity", models.PositiveIntegerField(blank=True, null=True)),
        migrations.AddField("enquiry", "status", models.CharField(choices=[("new", "New"), ("contacted", "Contacted"), ("quoted", "Quoted"), ("closed", "Closed")], db_index=True, default="new", max_length=10)),
        migrations.AddField("enquiry", "admin_note", models.TextField(blank=True)),
        migrations.RunPython(to_status, migrations.RunPython.noop),
        migrations.AlterModelOptions("enquiry", options={"ordering": ["-created"], "verbose_name_plural": "Enquiries"}),
        migrations.RemoveField("enquiry", "is_handled"),
    ]
