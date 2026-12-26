from uuid import uuid1

from django.conf import settings
from django.core.mail import send_mail
from django.http import HttpResponseRedirect
from django.shortcuts import get_object_or_404, redirect, render
from django.template.loader import get_template

from .forms import SubscribeForm
from .models import Moniton


def subscribe(request, form_class=SubscribeForm, template_name='monitor/subscribe.html'):
    """
    Subscribe to monitor an area.
    """
    if request.method == 'POST':
        form = form_class(request.POST)
        if form.is_valid():
            moniton = form.save(commit=False)
            moniton.uuid = uuid1().hex # uuid used for unsubscribe.
            moniton.save()

            # Send notification email.
            try:
                send_mail(
                    'Malaysia Crime Monitor subscription',
                    get_template('monitor/subscribe_email.txt').render({
                        'uuid': moniton.uuid, 'base_url': settings.APP_BASE_URL}),
                    'noreply@malaysiacrime.com', [moniton.email])
            except OSError:
                # OSError covers SMTPException and also a missing or unreachable mail server.
                pass # Email sending is unreliable service anyway, so don't bother handling it.

            return redirect('monitor-subscribe-done')
    elif request.method == 'GET':
        form = form_class()
    else:
        return HttpResponseRedirect(request.path)

    return render(request, template_name, {
        'form': form,
    })

def unsubscribe(request, uuid, template_name='monitor/unsubscribe.html'):
    """
    Process unsubscribe.
    """
    moniton = get_object_or_404(Moniton, uuid=uuid)

    if request.method == 'POST':
        moniton.delete()
        return redirect('monitor-unsubscribe-done')
    elif request.method == 'GET':
        pass
    else:
        return HttpResponseRedirect(request.path)

    return render(request, template_name, {
        'moniton': moniton,
    })

def information(request, uuid, template_name='monitor/information.html'):
    """
    Show the monitoring area.
    """
    if request.method == 'GET':
        moniton = get_object_or_404(Moniton, uuid=uuid)
    else:
        return HttpResponseRedirect(request.path)

    return render(request, template_name, {
        'moniton': moniton,
    })
