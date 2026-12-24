from django.db.models import F
from django.http import HttpResponseRedirect
from django.shortcuts import get_object_or_404
from django.views.decorators.http import require_safe
from rest_framework import viewsets

from .models import URL
from .serializers import URLShortenerSerializer


class URLShortenerView(viewsets.ModelViewSet):
    queryset = URL.objects.order_by("id")
    serializer_class = URLShortenerSerializer
    lookup_field = "shortCode"


@require_safe
def follow(request, code):
    link = get_object_or_404(URL, shortCode=code)
    # The database adds the visit, so two visits at once are never one.
    URL.objects.filter(pk=link.pk).update(accessCount=F("accessCount") + 1)
    return HttpResponseRedirect(link.url)
