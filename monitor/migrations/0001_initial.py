# encoding: utf-8
from south.db import db
from south.v2 import SchemaMigration
from django.db import connection

class Migration(SchemaMigration):

    def forwards(self, orm):
        # Older installations created this table with syncdb before South.
        if 'monitor_moniton' in connection.introspection.table_names():
            return

        # Adding model 'Moniton'
        db.create_table('monitor_moniton', (
            ('id', self.gf('django.db.models.fields.AutoField')(primary_key=True)),
            ('email', self.gf('django.db.models.fields.EmailField')(max_length=75)),
            ('lat', self.gf('django.db.models.fields.FloatField')()),
            ('lng', self.gf('django.db.models.fields.FloatField')()),
            ('top', self.gf('django.db.models.fields.FloatField')()),
            ('right', self.gf('django.db.models.fields.FloatField')()),
            ('bottom', self.gf('django.db.models.fields.FloatField')()),
            ('left', self.gf('django.db.models.fields.FloatField')()),
            ('zoom', self.gf('django.db.models.fields.IntegerField')()),
            ('uuid', self.gf('django.db.models.fields.CharField')(blank=True, max_length=32, default='')),
            ('created_at', self.gf('django.db.models.fields.DateTimeField')(blank=True, auto_now_add=True)),
            ('updated_at', self.gf('django.db.models.fields.DateTimeField')(blank=True, auto_now=True)),
        ))
        db.send_create_signal('monitor', ['Moniton'])


    def backwards(self, orm):

        # Deleting model 'Moniton'
        db.delete_table('monitor_moniton')


    models = {
        'monitor.moniton': {
            'Meta': {'object_name': 'Moniton'},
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
