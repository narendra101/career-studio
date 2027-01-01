"""Adapt confirmed values to explicit field units without inventing personal facts."""
import re

UNIT = r'days?|weeks?|months?|years?'
DURATION_FIELD = re.compile(r'\b(?:notice\s+period|notice\s+duration|availability\s+period|duration)\b', re.I)
REQUESTED_UNIT = re.compile(r'\(\s*(days?|weeks?|months?|years?)\s*\)|\b(?:in|number\s+of)\s+(days?|weeks?|months?|years?)\b', re.I)
VALUE = re.compile(r'^\s*(\d+(?:\.\d+)?)\s*(' + UNIT + r')\s*$', re.I)

def unit_name(value):
    return value.lower().rstrip('s')

def adapt(question, result, options=None, field_type=None):
    """Only format explicit duration units. Calendar conversions need confirmation."""
    if not DURATION_FIELD.search(question):
        # Removing valid grouping separators preserves the exact numeric value.
        if field_type == 'number' and not options and result.get('answers') and not result.get('choices'):
            value = str(result['answers'][0]).strip()
            grouped = r'[+-]?(?:\d{1,3}(?:,\d{3})+|\d{1,2}(?:,\d{2})*,\d{3})(?:\.\d+)?'
            if re.fullmatch(grouped, value):
                return {**result, 'answers': [value.replace(',', '')]}
        return result
    match = REQUESTED_UNIT.search(question)
    if not match:
        return result
    target = unit_name(match.group(1) or match.group(2))
    answers = result.get('answers', [])
    if not answers or result.get('choices'):
        return result
    parsed = VALUE.fullmatch(str(answers[0]))
    if not parsed:
        return result
    amount, source = parsed.group(1), unit_name(parsed.group(2))
    if source == target:
        # Same unit, just remove its suffix for a numeric entry.
        value = amount
        if options:
            value = next((o for o in options if o.strip().lower() in
                          (amount, amount + ' ' + target, amount + ' ' + target + 's')), None)
            if not value:
                return {**result, 'answers': [], 'needs_input': True,
                        'followup': 'Choose the matching duration from the listed options.'}
        return {**result, 'answers': [value]}
    # A month/year is calendar dependent. This is a proposed convention only.
    if source not in ('month', 'year') or target != 'day' or not amount.isdigit():
        return {**result, 'answers': [], 'needs_input': True,
                'followup': 'Your saved duration uses a different unit. Enter the exact value in ' + target + 's.'}
    from decimal import Decimal
    days = str(int(Decimal(amount) * (30 if source == 'month' else 365)))
    value = days
    if options:
        value = next((o for o in options if o.strip().lower() in (days, days + ' days', days + ' day')), None)
        if not value:
            return {**result, 'answers': [], 'needs_input': True,
                    'followup': 'Confirm the exact duration in days and choose a listed option.'}
    convention = '30 days per month' if source == 'month' else '365 days per year'
    return {**result, 'answers': [], 'needs_input': False, 'choice_kind': 'format_confirmation',
            'choices': [{'answer': value, 'detail': 'Proposed from ' + str(answers[0]) +
                         ' using ' + convention + '. Confirm only if this is correct.'}],
            'followup': 'Confirm the number of days, or enter your exact value.'}
