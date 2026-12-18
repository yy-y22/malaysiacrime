from datetime import datetime

from django.core.paginator import InvalidPage, Paginator
from django.db.models import Q
from django.http import Http404, HttpResponseRedirect
from django.shortcuts import render

from crime.models import Crime, recently_commented


def index(request, template_name='main/index.html'):
    """
    Index page.
    """
    if request.method == 'GET':
        paginator = Paginator(Crime.objects.filter(is_removed=False).order_by('-created_at', '-id'), 20)
        try:
            page = paginator.page(request.GET.get('page', 1))
        except InvalidPage:
            raise Http404
    else:
        return HttpResponseRedirect(request.path)

    context = {
        'crimes': page.object_list,
        'page': page,
        'crime_total': paginator.count,
        'now': datetime.now(),
    }
    return render(request, template_name, context)

def recent_updated(request, template_name='main/recent_updated.html'):
    """
    Return crime reports sort by recent updated.
    """
    if request.method == 'GET':
        crimes = Crime.objects.filter(is_removed=False).order_by('-updated_at')[:200]
    else:
        return HttpResponseRedirect(request.path)

    context = {
        'crimes': crimes,
        'crime_total': Crime.objects.count(),
        'now': datetime.now(),
    }
    return render(request, template_name, context)

def recent_commented(request, template_name='main/recent_commented.html'):
    """
    Return crime reports sort by recent commented.
    """
    if request.method == 'GET':
        crimes = recently_commented(500, 200)
    else:
        return HttpResponseRedirect(request.path)

    context = {
        'crimes': crimes,
        'crime_total': Crime.objects.count(),
        'now': datetime.now(),
    }
    return render(request, template_name, context)

def search(request, template_name='main/search.html'):
    """
    Search active crime reports by headline, location, details, or author.
    """
    query = request.GET.get('q', '').strip()
    crimes = []
    page = None
    crime_total = 0

    if query:
        results = Crime.objects.filter(is_removed=False).filter(
            Q(headline__icontains=query)
            | Q(location__icontains=query)
            | Q(details__icontains=query)
            | Q(author__icontains=query)
        ).order_by('-created_at', '-id')
        paginator = Paginator(results, 20)
        try:
            page = paginator.page(request.GET.get('page', 1))
        except InvalidPage:
            raise Http404
        crimes = page.object_list
        crime_total = paginator.count

    context = {
        'query': query,
        'crimes': crimes,
        'page': page,
        'crime_total': crime_total,
    }
    return render(request, template_name, context)
