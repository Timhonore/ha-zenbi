"""Synthetic plans only: dated packing lists, not actual school content."""
from datetime import date
import importlib
import json
import unittest
from test_core import CHILD, GROUP, models

parser = importlib.import_module('zenbi.weekly_reminders')


def plan(body, start='2026-12-14T00:00:00+01:00', end='2026-12-21T00:00:00+01:00'):
    return {'id':'synthetic-plan','start':start,'end':end,'description':body,'participantIds':[GROUP]}


def quill(*lines):
    ops=[]
    for value, heading in lines:
        ops.append({'insert':value, 'attributes':{'bold':True} if heading else {}})
        ops.append({'insert':'\n'})
    return json.dumps({'ops':ops},ensure_ascii=False)


class WeeklyReminderTest(unittest.TestCase):
    def extract(self, body, day=15, **kwargs):
        return parser.extract_reminders(plan(body,**kwargs),date(2026,12,day),'Europe/Copenhagen')

    def test_todo_weekday_is_not_applied_to_the_whole_week(self):
        body=quill(('Husk/to do:',True),('Tirsdag:',True),('Bogstavsark og biblioteksbog',False),
                   ('Onsdag:',True),('Idrætstøj',False))
        self.assertEqual(self.extract(body,14),[])
        self.assertEqual(self.extract(body)[0]['tags'],['biblioteksbøger','bogstavsark'])
        self.assertEqual(self.extract(body,16)[0]['tags'],['idrætstøj'])

    def test_tour_narrative_adds_equipment_not_in_short_summary(self):
        body=quill(('Tur',True),('Onsdag den 16/12 skal vi på tur.',False),
                   ('Børnene skal medbringe en lille rygsæk med madpakke og drikkedunk.',False),
                   ('To do/Husk:',True),('Onsdag:',True),('Idrætstøj',False))
        result=self.extract(body,16)
        tags={tag for item in result for tag in item['tags']}
        self.assertEqual(tags,{'turtaske','madpakke','drikkedunk','idrætstøj'})
        self.assertEqual(self.extract(body,15),[])

    def test_other_day_in_sentence_overrides_day_context(self):
        body='Tirsdag:\nHusk biblioteksbøger torsdag.\nEn lille turtaske skal også med.'
        self.assertEqual({tag for r in self.extract(body,15) for tag in r['tags']},{'turtaske'})
        self.assertEqual(self.extract(body,17)[0]['tags'],['biblioteksbøger'])

    def test_unscoped_keyword_or_historical_description_does_not_notify(self):
        for body in ['Vi havde biblioteksbøger med på tur i sidste uge.',
                     'Husk biblioteksbøger og turtaske.',
                     'Tirsdag havde vi turtaske med.']:
            self.assertEqual(self.extract(body),[])

    def test_negation_and_cancellation(self):
        for instruction in ['Ingen biblioteksbøger med.', 'Biblioteksbøger skal ikke med.',
                            'Biblioteksbogen udgår.', 'Husk ikke biblioteksbøger.']:
            self.assertEqual(self.extract('To do/Husk:\nTirsdag:\n'+instruction),[])

    def test_unrelated_negative_food_clause_does_not_suppress_tour_bag(self):
        result=self.extract('To do/Husk:\nTirsdag:\nVarmt tøj, turtaske og madpakke (ingen yoghurt).')
        self.assertEqual(set(result[0]['tags']),{'varmt tøj','turtaske','madpakke'})

    def test_tables_and_other_headings_end_day_context(self):
        body=json.dumps({'ops':[{'insert':'Husk/to do:\nTirsdag:\nBogstavsark og biblioteksbog\n'},
                               {'insert':'Onsdag 16/12 Biblioteksbøger'},
                               {'insert':'\n','attributes':{'table':'row-1'}},
                               {'insert':'Turtaske'}, {'insert':'\n','attributes':{'table':'row-1'}}]})
        self.assertEqual(len(self.extract(body)),1)
        self.assertEqual(self.extract(body,16),[])
        body=quill(('Tirsdag',True),('Husk turtaske.',False),('Tilbageblik',True),('Husk biblioteksbøger.',False))
        self.assertEqual(len(self.extract(body)),1)

    def test_expired_week_end_is_exclusive_and_new_week_starts_monday(self):
        old=plan('Husk:\nMandag:\nBiblioteksbog',start='2026-12-07',end='2026-12-14')
        self.assertEqual(parser.extract_reminders(old,date(2026,12,14),'Europe/Copenhagen'),[])
        self.assertEqual(self.extract('Husk:\nMandag:\nBiblioteksbog',14)[0]['date'],'2026-12-14')

    def test_deduplicate_narrative_against_summary(self):
        body=quill(('Tirsdag',True),('Medbring biblioteksbøger.',False),
                   ('Husk:',True),('Tirsdag',True),('Biblioteksbøger',False),('Biblioteksbøger',False))
        result=self.extract(body)
        self.assertEqual(len(result),1)
        self.assertEqual(result[0]['text'],'Biblioteksbøger')

    def test_daily_plan_can_use_its_date_without_a_weekday_heading(self):
        result=self.extract('Husk biblioteksbøger.',start='2026-12-15',end='2026-12-16')
        self.assertEqual(len(result),1)

    def test_date_and_weekday_conflict_is_not_guessed(self):
        self.assertEqual(self.extract('Onsdag 15/12: Husk biblioteksbøger.'),[])

    def test_cross_year_explicit_dates(self):
        row=plan('Husk:\nFredag 1/1:\nTurtaske',start='2026-12-28',end='2027-01-04')
        result=parser.extract_reminders(row,date(2027,1,1),'Europe/Copenhagen')
        self.assertEqual(result[0]['date'],'2027-01-01')

    def test_full_plan_is_read_past_card_text_limit(self):
        body=('Indledning uden pakkebeskeder.\n'*200)+'Husk:\nTirsdag:\nBiblioteksbog'
        self.assertGreater(len(body),4000)
        self.assertEqual(self.extract(body)[0]['tags'],['biblioteksbøger'])

    def test_very_large_or_malformed_dates_fail_explicitly(self):
        with self.assertRaises(models.SchemaError):self.extract('x'*200001)
        with self.assertRaises(models.SchemaError):self.extract('Husk turtaske',start='invalid')

    def test_prose_teacher_style_with_friday_packing_sentence(self):
        body=quill(('Den sidste uge',True),
                   ('Børnene får torsdag deres opgaver med hjem.',False),
                   ('Fredag rydder vi op. Børnene skal medbringe 10- og 12-mad og drikkedunk.',False),
                   ('Generelt',True),('Husk at tjekke penalhuset.',False))
        result=self.extract(body,18)
        self.assertEqual(len(result),1)
        self.assertEqual(set(result[0]['tags']),{'madpakke','drikkedunk'})
        self.assertEqual(self.extract(body,17),[])
        self.assertEqual(self.extract(body,14),[])

    def test_dated_collection_of_reading_record(self):
        result=self.extract('Mandag samler jeg læseregnskaberne ind.',14)
        self.assertEqual(result[0]['text'],'Mandag samler jeg læseregnskaberne ind.')
        self.assertEqual(result[0]['tags'],['materialer'])
