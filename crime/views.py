from datetime import datetime

from django.shortcuts import get_object_or_404, redirect, render

from .forms import CrimeCreateForm, CrimeUpdateForm
from .models import Crime


def show(request, id, template_name='crime/show.html'):
    """
    Show a reported crime.
    """
    if request.method == 'GET':
        crime = get_object_or_404(Crime, pk=id)
        return redirect(crime, permanent=True)
    return redirect(request.path)

def title(request, slug, template_name='crime/show.html'):
    """
    Show a reported crime by it's slug.
    """
    if request.method == 'GET':
        crime = get_object_or_404(Crime, is_removed=False, slug=slug)
    else:
        return redirect(request.path)

    context = {
        'crime': crime,
        'now': datetime.now(),
    }
    return render(request, template_name, context)

def create(request, form_class=CrimeCreateForm, template_name='crime/create.html'):
    """
    Report a crime.
    """
    if request.method == 'POST':
        form = form_class(request.POST)
        if form.is_valid():
            crime = form.save(commit=False)
            crime.remote_address = request.META['REMOTE_ADDR']
            crime.save()
            return redirect(crime)
    elif request.method == 'GET':
        form = form_class()
    else:
        return redirect(request.path)

    context = {
        'form': form,
    }
    return render(request, template_name, context)

def update(request, id, form_class=CrimeUpdateForm, template_name='crime/update.html'):
    """
    Update an existing crime report.
    """
    crime = get_object_or_404(Crime, pk=id, is_removed=False)

    if request.method == 'POST':
        form = form_class(request.POST, instance=crime)
        if form.is_valid():
            crime = form.save()
            return redirect(crime)
    elif request.method == 'GET':
        crime.password = ""
        form = form_class(instance=crime)
    else:
        return redirect(request.path)

    context = {
        'crime': crime,
        'form': form,
    }
    return render(request, template_name, context)
