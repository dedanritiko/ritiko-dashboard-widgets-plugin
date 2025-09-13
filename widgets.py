"""
Dashboard Widgets Plugin - Widget Registrations

This module registers all dashboard widgets provided by this plugin.
"""
from django.db.models import Count
from django.utils import timezone

from announcements.models import Announcement
from core.plugin_widgets import Widget, plugin_widget_registry
from patients.models.people import Patient

# Plugin ID for all widgets from this plugin
PLUGIN_ID = "dashboard_widgets_plugin"


def icon_widget_context(request):
    """Context processor for icon widgets."""
    from django.contrib.auth import get_user_model

    User = get_user_model()

    try:
        # Get counts for different user types
        patient_count = Patient.objects.all().count()

        staff_count = 0
        caregiver_count = 0

        # Check if User model has user_type field before filtering
        if hasattr(User, "NORMAL_USER"):
            staff_count = User.objects.filter(
                is_active=True, user_type=User.NORMAL_USER
            ).count()

        if hasattr(User, "PRIMARY_CAREGIVER") and hasattr(User, "ALTERNATE_CAREGIVER"):
            caregiver_count = User.objects.filter(
                is_active=True,
                user_type__in=[User.PRIMARY_CAREGIVER, User.ALTERNATE_CAREGIVER],
            ).count()

        # Get TODO count (placeholder - implement based on your TODO model)
        todo_count = 0

        return {
            "patient_count": patient_count,
            "staff_count": staff_count,
            "caregiver_count": caregiver_count,
            "todo_count": todo_count,
        }
    except Exception as e:
        print(f"Error in icon_widget_context: {e}")
        return {
            "patient_count": 0,
            "staff_count": 0,
            "caregiver_count": 0,
            "todo_count": 0,
        }


def latest_patients_context(request):
    """Context processor for latest patients widget."""
    try:
        # Get the 5 most recently added patients
        # Check if the Patient model has an is_active field
        filter_kwargs = {}
        if hasattr(Patient, "is_active"):
            filter_kwargs["is_active"] = True

        # Check if created_at field exists, otherwise try alternatives
        if hasattr(Patient, "created_at"):
            latest_patients = Patient.objects.filter(**filter_kwargs).order_by(
                "-created_at"
            )[:5]
        elif hasattr(Patient, "date_joined"):
            latest_patients = Patient.objects.filter(**filter_kwargs).order_by(
                "-date_joined"
            )[:5]
        else:
            # If no appropriate date field is found, just get the first 5
            latest_patients = Patient.objects.filter(**filter_kwargs)[:5]

        return {
            "latest_patients": latest_patients,
        }
    except Exception as e:
        print(f"Error in latest_patients_context: {e}")
        return {
            "latest_patients": [],
        }


def latest_announcements_context(request):
    """Context processor for latest announcements widget."""
    try:
        # Get the 5 most recent active announcements
        filter_kwargs = {}

        # Check if the Announcement model has these fields before filtering
        if hasattr(Announcement, "is_active"):
            filter_kwargs["is_active"] = True

        if hasattr(Announcement, "expires_on"):
            filter_kwargs["expires_on__gte"] = timezone.localdate()

        # Determine sort field
        if hasattr(Announcement, "created_at"):
            latest_announcements = Announcement.objects.filter(
                **filter_kwargs
            ).order_by("-created_at")[:5]
        else:
            # If no created_at field, try to use other date fields or just get the latest
            latest_announcements = Announcement.objects.filter(**filter_kwargs)[:5]

        return {
            "latest_announcements": latest_announcements,
        }
    except Exception as e:
        print(f"Error in latest_announcements_context: {e}")
        return {
            "latest_announcements": [],
        }


def patient_program_chart_context(request):
    """Context processor for patient program chart widget."""
    try:
        # Check if the Patient model has a program field
        # If not, provide sample data for demonstration
        if hasattr(Patient, "program"):
            filter_kwargs = {}
            if hasattr(Patient, "is_active"):
                filter_kwargs["is_active"] = True

            patient_by_program = (
                Patient.objects.filter(**filter_kwargs)
                .values("program")
                .annotate(count=Count("id"))
                .order_by("-count")
            )
        else:
            # If no program field exists, create sample data for demonstration
            patient_by_program = [
                {"program": "Primary Care", "count": 25},
                {"program": "Cardiology", "count": 18},
                {"program": "Pediatrics", "count": 15},
                {"program": "Oncology", "count": 12},
                {"program": "Other", "count": 30},
            ]

        return {
            "patient_by_program": patient_by_program,
        }
    except Exception as e:
        print(f"Error in patient_program_chart_context: {e}")
        # Return sample data in case of error
        return {
            "patient_by_program": [
                {"program": "Sample Program 1", "count": 10},
                {"program": "Sample Program 2", "count": 15},
                {"program": "Sample Program 3", "count": 8},
            ],
        }


# Register the icon widgets - using the correct template path format
plugin_widget_registry.register_widget(
    Widget(
        name="icon_widgets",
        plugin_id=PLUGIN_ID,
        template="widgets/icon_widgets.html",
        context_processor=icon_widget_context,
        zone_compatible=[
            "dashboard_top",
            "dashboard_medium",
            "dashboard_bottom",
            "dashboard_footer",
        ],
        priority=10,
        css_classes="mb-4",
        width_classes="col-12",
    ),
    zones=["dashboard_top"],
)

# Register the latest patients widget
plugin_widget_registry.register_widget(
    Widget(
        name="latest_patients",
        plugin_id=PLUGIN_ID,
        template="widgets/latest_patients.html",
        context_processor=latest_patients_context,
        zone_compatible=["dashboard_top", "dashboard_bottom"],
        priority=20,
        css_classes="mb-4",
    ),
    zones=["dashboard_top"],
)

# Register the latest announcements widget
plugin_widget_registry.register_widget(
    Widget(
        name="latest_announcements",
        plugin_id=PLUGIN_ID,
        template="widgets/latest_announcements.html",
        context_processor=latest_announcements_context,
        zone_compatible=["dashboard_top", "dashboard_bottom"],
        priority=30,
        css_classes="mb-4",
    ),
    zones=["dashboard_top"],
)

# Register the patient program chart widget
plugin_widget_registry.register_widget(
    Widget(
        name="patient_program_chart",
        plugin_id=PLUGIN_ID,
        template="widgets/patient_program_chart.html",
        context_processor=patient_program_chart_context,
        zone_compatible=["dashboard_bottom", "dashboard_footer"],
        priority=40,
        css_classes="mb-4",
        width_classes="col-12",
    ),
    zones=["dashboard_bottom"],
)

print("✅ Dashboard widgets registered successfully")
