from django import template
import os

register = template.Library()

@register.filter
def status_color(status):
    return {
        'pending': 'secondary',
        'demo_scheduled': 'purple',
        'for_interview': 'primary',
        'psych_test': 'info',
        'hired': 'success',
        'failed': 'danger',
    }.get(status, 'dark')

@register.filter
def basename(value):
    return os.path.basename(value)