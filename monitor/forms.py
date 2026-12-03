import math

from django import forms

from models import Moniton


class SubscribeForm(forms.ModelForm):
    """
    Form for subscribing to monitor.
    """
    lat    = forms.FloatField(widget=forms.HiddenInput())
    lng    = forms.FloatField(widget=forms.HiddenInput())
    top    = forms.FloatField(widget=forms.HiddenInput())
    right  = forms.FloatField(widget=forms.HiddenInput())
    bottom = forms.FloatField(widget=forms.HiddenInput())
    left   = forms.FloatField(widget=forms.HiddenInput())
    zoom   = forms.IntegerField(widget=forms.HiddenInput())

    def clean(self):
        data = super(SubscribeForm, self).clean()
        for field, limit in (('lat', 90), ('top', 90), ('bottom', 90),
                             ('lng', 180), ('left', 180), ('right', 180)):
            value = data.get(field)
            if value is not None and (math.isnan(value) or math.isinf(value) or abs(value) > limit):
                raise forms.ValidationError('Choose an area with valid latitude (-90 to 90) and longitude (-180 to 180).')

        if all(field in data for field in ('top', 'bottom', 'left', 'right')):
            if data['bottom'] >= data['top']:
                raise forms.ValidationError('The south boundary must be below the north boundary.')
            if data['left'] >= data['right']:
                raise forms.ValidationError('The west boundary must be left of the east boundary.')

            if 'email' in data and Moniton.objects.filter(
                    email=data['email'], top=data['top'], right=data['right'],
                    bottom=data['bottom'], left=data['left']).exists():
                raise forms.ValidationError('You are already subscribed to this area with this email address.')
        return data

    class Meta(object):
        model = Moniton
        exclude = ['registered', 'uuid', 'created_at', 'updated_at']
