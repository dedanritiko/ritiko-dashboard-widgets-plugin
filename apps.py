from core.plugin_app_config import PluginAppConfig


class DashboardWidgetsPluginConfig(PluginAppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "plugins.dashboard_widgets_plugin"
    verbose_name = "Dashboard Widgets Plugin"

    def ready(self):
        """Called when the app is ready."""
        super().ready()
        # Import widget registrations
        from . import widgets  # noqa
