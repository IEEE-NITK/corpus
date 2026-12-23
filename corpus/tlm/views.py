from datetime import datetime
from zoneinfo import ZoneInfo

from config.models import DATETIME_FORMAT
from config.models import ModuleConfiguration
from django.shortcuts import render
from django.utils import timezone

def home(request):
    return render(request, "tlm/home.html")

def landing(request):
    config = ModuleConfiguration.objects.get(
        module_name="tlm"
    ).module_config


    tz = ZoneInfo("Asia/Kolkata")

    start_time = datetime.strptime(
        config["event_start_datetime"],
        DATETIME_FORMAT
    ).replace(tzinfo=tz)
    end_time = datetime.strptime(
        config["event_end_datetime"],
        DATETIME_FORMAT
    ).replace(tzinfo=tz)

    now = timezone.now()


    context = {"message": "Event access restricted"}

    if now < start_time:
        return render(request, "tlm/403.html", context, status=403)

    if now > end_time:
        return render(request, "tlm/403_end.html", context, status=403)

    context = {
        "countdown_target": int(end_time.timestamp() * 1000),
    }

    return render(request, "tlm/landing.html", context)
