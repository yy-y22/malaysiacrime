from django.db import models

class Moniton(models.Model):
    """
    A monitoring unit. Consist of the monitored area and email.
    """
    email      = models.EmailField()
    lat        = models.FloatField()
    lng        = models.FloatField()
    top        = models.FloatField()
    right      = models.FloatField()
    bottom     = models.FloatField()
    left       = models.FloatField()
    zoom       = models.IntegerField()
    uuid       = models.CharField(max_length=32, default='', blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        # Centre and zoom describe the map view, not the subscribed area.
        unique_together = (('email', 'top', 'right', 'bottom', 'left'),)

    def unique_error_message(self, model_class, unique_check):
        if unique_check == ('email', 'top', 'right', 'bottom', 'left'):
            return 'You are already subscribed to this area with this email address.'
        return super(Moniton, self).unique_error_message(model_class, unique_check)

    def __unicode__(self):
        return self.email
