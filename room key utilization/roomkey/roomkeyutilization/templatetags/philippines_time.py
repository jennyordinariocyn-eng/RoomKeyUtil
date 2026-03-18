from django import template
from django.utils import timezone
import pytz

register = template.Library()

@register.filter
def philippines_time(value):
    """Convert UTC datetime to Philippines time"""
    if value:
        philippines_tz = pytz.timezone('Asia/Manila')
        return value.astimezone(philippines_tz)
    return value

@register.filter
def phil_datetime(value):
    """Format datetime in Philippines time with custom format"""
    if value:
        philippines_tz = pytz.timezone('Asia/Manila')
        phil_time = value.astimezone(philippines_tz)
        return phil_time.strftime('%Y-%m-%d %I:%M %p')
    return 'N/A'

@register.filter  
def phil_date(value):
    """Format date in Philippines time"""
    if value:
        philippines_tz = pytz.timezone('Asia/Manila')
        phil_time = value.astimezone(philippines_tz)
        return phil_time.strftime('%B %d, %Y')
    return 'N/A'

@register.filter
def phil_time_only(value):
    """Format time only in Philippines time"""
    if value:
        philippines_tz = pytz.timezone('Asia/Manila')
        phil_time = value.astimezone(philippines_tz)
        return phil_time.strftime('%I:%M %p')
    return 'N/A'