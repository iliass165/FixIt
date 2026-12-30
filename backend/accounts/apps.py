from django.apps import AppConfig


from django.apps import AppConfig


class AccountsConfig(AppConfig):
    default_auto_field = "django.db.models.AutoField"
    name = "accounts"

    def ready(self):
        import accounts.openapi  # noqa: F401
