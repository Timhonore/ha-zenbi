"""Exercise the daily packing blueprint without sending notifications."""
from datetime import datetime
from pathlib import Path
import unittest
import yaml
from test_blueprint import Run, Loader, ZONE

BLUEPRINT = yaml.load((Path(__file__).parents[1] / 'blueprints/automation/zenbi_weekly_reminders.yaml').read_text(), Loader)
A, B = 'sensor.synthetic_freja_reminders', 'sensor.synthetic_oscar_reminders'


def sensor(name, items, date='2026-12-15', state='2', kind='weekly_reminders'):
    return {'state':state, 'attributes':{'barn_navn':name, 'dato':date,'datakilde':kind,
            'items':[{'text':value,'date':date} for value in items]}}


class PackingRun(Run):
    def __init__(self, inputs, data):
        super().__init__(inputs, {}, now=datetime(2026,12,14,18,tzinfo=ZONE), blueprint=BLUEPRINT)
        self.env.globals.update(
            state_attr=lambda entity, key: data.get(entity,{}).get('attributes',{}).get(key),
            states=lambda entity: data.get(entity,{}).get('state','unavailable'))


class WeeklyBlueprintTest(unittest.TestCase):
    def test_multiple_children_phones_and_first_names(self):
        run=PackingRun({'reminder_sensors':[A,A,B], 'notification_devices':['one','two','one']},
                       {A:sensor('Freja Hansen',['Biblioteksbøger','Turtaske','Biblioteksbøger']),
                        B:sensor('Oscar Jensen',['Madpakke'])}).execute()
        self.assertEqual(len(run.calls),2)
        self.assertEqual(run.calls[0]['title'],'Freja – husk til i morgen')
        self.assertEqual(run.calls[0]['device_ids'],['one','two'])
        self.assertEqual(run.calls[0]['message'].count('Biblioteksbøger'),1)
        self.assertEqual(run.updates,[{'entity_id':[A,B]}])

    def test_stale_and_unavailable_data_do_not_notify(self):
        for bad in (sensor('Freja',['Biblioteksbøger'],date='2026-12-14'),
                    sensor('Freja',['Biblioteksbøger'],state='unavailable')):
            run=PackingRun({'reminder_sensors':[A,B], 'notification_devices':['one']},
                           {A:bad,B:sensor('Oscar',['Madpakke'])}).execute()
            self.assertEqual(len(run.calls),1)
            self.assertTrue(run.calls[0]['title'].startswith('Oscar'))

    def test_optional_filters(self):
        run=PackingRun({'reminder_sensors':[A], 'notification_devices':['one'], 'filter_words':'bibliotek, tur taske'},
                       {A:sensor('Freja',['Biblioteksbøger','Turtaske','Idrætstøj'])}).execute()
        self.assertNotIn('Idrætstøj',run.calls[0]['message'])
        self.assertIn('Turtaske',run.calls[0]['message'])

    def test_wrong_sensor_and_missing_recipients_are_explicit_errors(self):
        with self.assertRaisesRegex(ValueError,'Husk i morgen'):
            PackingRun({'reminder_sensors':[A], 'notification_devices':['one']},
                       {A:sensor('Freja',[],kind='homework')}).execute()
        with self.assertRaisesRegex(ValueError,'Vælg mindst'):
            PackingRun({},{}).execute()

    def test_tts_only_and_empty_list(self):
        inputs={'reminder_sensors':[A,B], 'tts_engine':'tts.synthetic','tts_speakers':['media_player.one']}
        run=PackingRun(inputs,{A:sensor('Freja Hansen',['Biblioteksbøger']),B:sensor('Oscar Jensen',['Turtaske'])}).execute()
        self.assertEqual(run.calls,[])
        self.assertEqual(len(run.speech),1)
        self.assertIn('Freja',run.speech[0]['data']['message'])
        self.assertIn('Oscar',run.speech[0]['data']['message'])
        empty=PackingRun(inputs,{A:sensor('Freja',[]),B:sensor('Oscar',[])}).execute()
        self.assertEqual(empty.speech,[])
