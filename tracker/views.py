import math

from django.conf import settings
from django.http import HttpResponse
from django.shortcuts import render

from tracker.dashboard import LABELS, Dashboard


dashboards = {}   # keeps each loaded dataset so we do not reload it on every click


def get_dashboard(dataset):
    if dataset not in dashboards:
        dashboards[dataset] = Dashboard(settings.BASE_DIR, dataset)
    return dashboards[dataset]


def _dataset(request):
    return "all" if request.GET.get("dataset") == "all" else "notable"


def _int(request, key):
    value = request.GET.get(key, "")
    return int(value) if value.isdigit() else None


def _page(request, template, context):
    context.update(dataset=_dataset(request), labels=LABELS)
    return render(request, f"tracker/{template}.html", context)


def overview(request):
    return _page(request, "overview", get_dashboard(_dataset(request)).overview())


def _filters(request):
    return dict(year_from=_int(request, "year_from"), year_to=_int(request, "year_to"),
                company=request.GET.get("company", ""), country=request.GET.get("country", ""))


def explore(request):
    filters = _filters(request)
    context = get_dashboard(_dataset(request)).explore(**filters)
    context.update(chosen=filters, query=request.GET.urlencode())
    return _page(request, "explore", context)


def export_csv(request):
    data = get_dashboard(_dataset(request)).filter(**_filters(request))
    response = HttpResponse(data.to_csv(index=False), content_type="text/csv")
    response["Content-Disposition"] = 'attachment; filename="filtered_models.csv"'
    return response


def forecast(request):
    column = request.GET.get("column", "compute")
    column = column if column in LABELS else "compute"
    end_year = _int(request, "end_year") or 2030
    context = get_dashboard(_dataset(request)).forecast(column, min(max(end_year, 2028), 2035))
    context.update(column=column, end_year=end_year)
    return _page(request, "forecast", context)


def milestones(request):
    try:
        speed = float(request.GET.get("speed", 1))
    except ValueError:
        speed = 1.0
    speed = min(max(speed, 0.25), 2.0)
    level_text = request.GET.get("level", "").strip()
    level, level_error = None, ""
    if level_text:
        try:
            level = float(level_text)
        except ValueError:
            level = None
        if level is None or not math.isfinite(level) or level <= 0:
            level, level_error = None, "Type a positive number, for example 1e27."
    context = get_dashboard(_dataset(request)).milestones(speed, level)
    context.update(speed=speed, level_text=level_text, level_error=level_error)
    return _page(request, "milestones", context)


def road(request):
    return _page(request, "road", get_dashboard(_dataset(request)).road())


def risks(request):
    return _page(request, "risks", {})


def about(request):
    return _page(request, "about", {"quality": get_dashboard(_dataset(request)).quality()})
