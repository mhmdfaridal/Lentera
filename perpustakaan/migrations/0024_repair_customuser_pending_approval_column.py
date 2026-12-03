from django.db import migrations


def add_missing_pending_approval_column(apps, schema_editor):
    CustomUser = apps.get_model("perpustakaan", "CustomUser")
    field = CustomUser._meta.get_field("menunggu_persetujuan")

    with schema_editor.connection.cursor() as cursor:
        columns = {
            column.name
            for column in schema_editor.connection.introspection.get_table_description(
                cursor, CustomUser._meta.db_table
            )
        }

    if field.column not in columns:
        schema_editor.add_field(CustomUser, field)


class Migration(migrations.Migration):

    dependencies = [
        ("perpustakaan", "0023_seed_default_achievements"),
    ]

    operations = [
        migrations.RunPython(
            add_missing_pending_approval_column,
            migrations.RunPython.noop,
        ),
    ]
