from django.apps import AppConfig
from django.contrib import admin





class CoreConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'core'
    def ready(self):
        # You can safely import signals here, if needed
        pass
class TeachersConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'teachers'

    def ready(self):
        import core.teachsignals