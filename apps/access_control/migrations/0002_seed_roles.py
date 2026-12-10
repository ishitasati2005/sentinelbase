"""Create the three application roles and their permission Groups.

Run as a data migration so every environment (dev, test, production)
starts with the same Administrator / IT Technician / Viewer rows.
"""

from django.db import migrations

ROLE_DEFS = (
    {
        "code": "ADMINISTRATOR",
        "name": "Administrator",
        "description": "Manages IAM configuration, users, departments, and roles.",
        "permissions": (
            ("accounts", "add_user"),
            ("accounts", "change_user"),
            ("accounts", "view_user"),
            ("departments", "add_department"),
            ("departments", "change_department"),
            ("departments", "view_department"),
            ("access_control", "view_role"),
            ("access_control", "change_role"),
        ),
    },
    {
        "code": "IT_TECHNICIAN",
        "name": "IT Technician",
        "description": "Can view users and departments; cannot administer IAM.",
        "permissions": (
            ("accounts", "view_user"),
            ("departments", "view_department"),
        ),
    },
    {
        "code": "VIEWER",
        "name": "Viewer",
        "description": "Read-only access to permitted department information.",
        "permissions": (("departments", "view_department"),),
    },
)


def seed_roles(apps, schema_editor):
    Group = apps.get_model("auth", "Group")
    Permission = apps.get_model("auth", "Permission")
    Role = apps.get_model("access_control", "Role")

    for spec in ROLE_DEFS:
        group, _created = Group.objects.get_or_create(name=spec["code"])
        perms = []
        for app_label, codename in spec["permissions"]:
            perm = Permission.objects.get(content_type__app_label=app_label, codename=codename)
            perms.append(perm)
        group.permissions.set(perms)
        Role.objects.get_or_create(
            code=spec["code"],
            defaults={
                "name": spec["name"],
                "description": spec["description"],
                "is_active": True,
                "group": group,
            },
        )


def unseed_roles(apps, schema_editor):
    Role = apps.get_model("access_control", "Role")
    Group = apps.get_model("auth", "Group")
    Role.objects.filter(code__in=[item["code"] for item in ROLE_DEFS]).delete()
    Group.objects.filter(name__in=[item["code"] for item in ROLE_DEFS]).delete()


class Migration(migrations.Migration):
    dependencies = [
        ("access_control", "0001_initial"),
        ("accounts", "0001_initial"),
        ("departments", "0001_initial"),
        ("auth", "0012_alter_user_first_name_max_length"),
    ]

    operations = [
        migrations.RunPython(seed_roles, unseed_roles),
    ]
