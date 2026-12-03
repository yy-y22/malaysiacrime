# encoding: utf-8
from south.db import db
from south.v2 import SchemaMigration
from django.db.models import Count

class Migration(SchemaMigration):

    def forwards(self, orm):

        duplicates = (orm['monitor.Moniton'].objects
                      .values('email', 'top', 'right', 'bottom', 'left')
                      .annotate(total=Count('id')).filter(total__gt=1))
        if duplicates.exists():
            raise RuntimeError(
                'Duplicate subscriptions exist. Back up the database and review '
                'them before retrying migrate monitor. No subscriptions were deleted. '
                'See README: Subscription validation and existing databases.')

        # Adding unique constraint on 'Moniton', fields ['email', 'top', 'right', 'bottom', 'left']
        db.create_unique('monitor_moniton', ['email', 'top', 'right', 'bottom', 'left'])


    def backwards(self, orm):

        # Removing unique constraint on 'Moniton', fields ['email', 'top', 'right', 'bottom', 'left']
        db.delete_unique('monitor_moniton', ['email', 'top', 'right', 'bottom', 'left'])


    models = {
        'monitor.moniton': {
            'Meta': {'unique_together': "(('email', 'top', 'right', 'bottom', 'left'),)", 'object_name': 'Moniton'},
            'bottom': ('django.db.models.fields.FloatField', [], {}),
            'created_at': ('django.db.models.fields.DateTimeField', [], {'blank': 'True', 'auto_now_add': 'True'}),
            'email': ('django.db.models.fields.EmailField', [], {'max_length': '75'}),
            'id': ('django.db.models.fields.AutoField', [], {'primary_key': 'True'}),
            'lat': ('django.db.models.fields.FloatField', [], {}),
            'left': ('django.db.models.fields.FloatField', [], {}),
            'lng': ('django.db.models.fields.FloatField', [], {}),
            'right': ('django.db.models.fields.FloatField', [], {}),
            'top': ('django.db.models.fields.FloatField', [], {}),
            'updated_at': ('django.db.models.fields.DateTimeField', [], {'blank': 'True', 'auto_now': 'True'}),
            'uuid': ('django.db.models.fields.CharField', [], {'blank': 'True', 'max_length': '32', 'default': "''"}),
            'zoom': ('django.db.models.fields.IntegerField', [], {})
        }
    }

    complete_apps = ['monitor']
