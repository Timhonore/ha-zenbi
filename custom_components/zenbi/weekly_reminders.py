"""Read dated packing instructions from weekly plans without external AI calls."""
from dataclasses import dataclass
from datetime import date, timedelta
import json
import re

from .models import SchemaError, parse_dt, text

DAYS = ('mandag', 'tirsdag', 'onsdag', 'torsdag', 'fredag', 'lørdag', 'søndag')
DAY_WORD = r'(?:mandag|tirsdag|onsdag|torsdag|fredag|lørdag|søndag)'
DAY_START = re.compile(rf'^(?:på\s+)?({DAY_WORD})\b', re.I)
EXPLICIT_DATE = re.compile(r'\b(\d{1,2})\s*[/.-]\s*(\d{1,2})(?:\s*[/.-]\s*(\d{4}))?\b')
TODO = re.compile(r'^(?:to\s*do\s*[/:-]?\s*husk|husk\s*[/:-]?\s*to\s*do|to\s*do|husk(?:eliste|eseddel)?|pakkeliste|medbring)\s*[:!]?$')
GEAR = {
    'biblioteksbøger': r'bibliotek(?:s)?[\s-]*b(?:og|øger)|biblioteks?b(?:og|oger)',
    'bogstavsark': r'bogstavs?ark',
    'turtaske': r'tur[\s-]*task(?:e|er)|rygsæk|rygsaek',
    'madpakke': r'madpakk(?:e|er)|\b(?:10|12)[ -]*mad\b',
    'drikkedunk': r'drikkedunk|vandflask(?:e|er)',
    'idrætstøj': r'idræts?[\s-]*tøj|idraets?[\s-]*toej|gymnastiktøj|sportstøj',
    'varmt tøj': r'varmt\s+(?:over)?tøj|varm(?:e)?\s+jakke|vanter|vintertøj',
    'skiftetøj': r'skifte[\s-]*tøj|skifte[\s-]*toej',
    'regntøj': r'regn[\s-]*tøj|gummistøvler',
    'legetøj': r'lege[\s-]*tøj|lege[\s-]*toej',
    'materialer': r'skotøjsæske|penalhus|lommelygte|sovepose|håndklæde|haandklaede|indesko|futter|læseregnskab\w*|læse[ -]*(?:bog|bøger|mappe)',
}
GEAR_RE = {name: re.compile(pattern, re.I) for name, pattern in GEAR.items()}
BRING = re.compile(r'\b(?:medbring\w*|husk\w*|tag\w*\s+.+med|skal\s+.+med|skal\s+have|sørg\s+for|samler\s+.+ind|aflever\w*)\b', re.I)
FOOTER = re.compile(r'^(?:rigtig\s+god|god\s+(?:weekend|ferie)|vi\s+glæder|venlig|kærlig|team\b)', re.I)


@dataclass
class Line:
    value: str
    heading: bool = False
    table: bool = False


def plan_lines(description):
    """Preserve Quill day headings; ignore tables of other pupils/rotas."""
    if isinstance(description, str):
        if len(description) > 200000:
            raise SchemaError('Weekly plan exceeds reminder text limit')
        try:
            description = json.loads(description)
        except (ValueError, TypeError):
            return [Line(line.strip()) for line in text(description).splitlines()]
    ops = description.get('ops') if isinstance(description, dict) else description
    if not isinstance(ops, list):
        return [Line(line.strip()) for line in text(description).splitlines()]
    result, parts, styles = [], [], []
    for op in ops:
        if not isinstance(op, dict) or not isinstance(op.get('insert'), str):
            continue
        attrs = op.get('attributes') or {}
        for piece in re.split('(\n)', op['insert']):
            if piece == '\n':
                result.append(Line(''.join(parts).strip(), bool(styles) and all(styles), bool(attrs.get('table'))))
                parts, styles = [], []
            elif piece:
                parts.append(piece)
                if piece.strip():
                    styles.append(bool(attrs.get('bold') or attrs.get('underline') or attrs.get('header')))
    if parts:
        result.append(Line(''.join(parts).strip(), bool(styles) and all(styles)))
    return result


def _negative(value, start, end):
    before, after = value[max(0,start-45):start], value[end:end+40]
    return (re.search(r'\b(?:ikke|ingen|uden)\b[^,.!?;]{0,35}$', before, re.I)
            or re.search(r'^[^,.!?;]{0,22}\b(?:ikke|aflyst|udgår)\b', after, re.I))


def _tags(value):
    return {name for name, pattern in GEAR_RE.items()
            if any(not _negative(value, match.start(), match.end()) for match in pattern.finditer(value))}


def _dated_day(value, anchor, start, end):
    """Only a weekday/date at the start of a line changes the current day."""
    weekday = DAY_START.match(value)
    exact = EXPLICIT_DATE.search(value[:70]) if weekday else EXPLICIT_DATE.match(value)
    if not weekday and not exact:
        return None
    if exact:
        day, month, year = exact.groups()
        years = [int(year)] if year else [anchor.year-1,anchor.year,anchor.year+1]
        candidates = []
        for candidate_year in years:
            try:
                candidate = date(candidate_year,int(month),int(day))
                if start <= candidate < end:
                    candidates.append(candidate)
            except ValueError:
                pass
        if len(candidates) != 1:
            return (None, '')
        chosen = candidates[0]
        # Conflicting date/weekday is ambiguous; do not guess.
        if weekday and chosen.weekday() != DAYS.index(weekday.group(1).casefold()):
            return (None, '')
        rest = value[exact.end():].lstrip(' :.-')
    else:
        if (end-start).days > 8:
            return (None, '')
        chosen = anchor + timedelta(days=DAYS.index(weekday.group(1).casefold()))
        rest = value[weekday.end():].lstrip(' :.-')
        if not start <= chosen < end or re.match(r'^(?:var|havde|besøgte)\b',rest,re.I):
            return (None, '')
    return chosen, value if rest else ''


def extract_reminders(row, target, zone):
    """Return exact teacher instructions for one date, not a whole-week keyword alert."""
    start = parse_dt(row.get('start') or row.get('date'), zone).date()
    end = parse_dt(row['end'], zone).date() if row.get('end') else start + timedelta(days=1)
    if end <= start:
        end = start + timedelta(days=1)
    if not start <= target < end:
        return []
    anchor = start - timedelta(days=start.weekday())
    current = start if (end-start).days == 1 else None
    todo = False
    found = []
    for line in plan_lines(row.get('description')):
        value = line.value.strip(' \t•*-')
        if line.table:
            current, todo = None, False
            continue
        if not value:
            continue
        if TODO.fullmatch(value.casefold()):
            current, todo = None, True
            continue
        dated = _dated_day(value,anchor,start,end)
        if dated:
            current, value = dated
        elif line.heading:
            current, todo = None, False
            continue
        if FOOTER.match(value):
            current, todo = None, False
            continue
        if current is None or not value:
            continue
        # A sentence explicitly mentioning another weekday belongs to that day.
        for sentence in re.split(r'(?<=[.!?])\s+(?=[A-ZÆØÅ])', value):
            sentence = sentence.strip()
            if not sentence:
                continue
            mentions = set(re.findall(rf'\b{DAY_WORD}\b', sentence.casefold()))
            relevant = current
            if len(mentions) == 1:
                relevant = anchor + timedelta(days=DAYS.index(next(iter(mentions))))
            elif len(mentions) > 1:
                continue
            if relevant != target:
                continue
            tags = _tags(sentence)
            if not tags:
                continue
            # Plain noun lists are instructions under Husk/To do or in a daily plan.
            bare = bool(re.match(r'^(?:en\s+lille\s+|et\s+|en\s+)?(?:tur[\s-]*taske|bibliotek|idrætstøj|madpakke|drikkedunk|varmt\s+tøj)',sentence,re.I))
            if not (todo or (end-start).days == 1 or BRING.search(sentence) or bare):
                continue
            found.append({'text':sentence, 'tags':sorted(tags), 'summary':todo})
    # Prefer the short Husk list; keep narrative instructions that add equipment.
    found.sort(key=lambda item:not item['summary'])
    result, seen, covered = [], set(), set()
    for entry in found:
        key = re.sub(r'\W+','',entry['text'].casefold())
        if key in seen or (not entry['summary'] and set(entry['tags']).issubset(covered)):
            continue
        seen.add(key)
        covered.update(entry['tags'])
        result.append({'date':target.isoformat(), 'text':entry['text'], 'tags':entry['tags'],
                       'source_id':row.get('id',''), 'source':'ugeplan'})
    return result
