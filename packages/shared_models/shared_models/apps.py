from django.apps import AppConfig


class SharedModelsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'shared_models'
    verbose_name = '共通モデル'
