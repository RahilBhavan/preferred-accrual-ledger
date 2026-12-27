"""Standalone per-share declaration ledger. No inference of payment or shares."""
import json
from datetime import date, datetime
from decimal import Decimal
from pathlib import Path
from .events import Event


def day(text):
    month_day = text.split(',')[0]
    year = 2027 if month_day.startswith(('January','February')) else 2026
    return datetime.strptime(f'{month_day} {year}', '%B %d %Y').date()


def declarations():
    rows = []
    tables = json.loads((Path(__file__).resolve().parents[1]/'provenance/daily-tables.json').read_text())
    for table in tables:
        def add(ticker, record, pay, amount):
            currency = 'EUR' if ticker == 'STRE' else 'USD'
            if not amount.startswith('€' if currency == 'EUR' else '$'):
                raise ValueError('currency mismatch')
            rows.append(Event(f'declaration-{ticker}-{record}', 'declaration', ticker,
                              date.fromisoformat(table['declared']), table['url'], table['filed'],
                              f'{currency} per share. Settlement unverified.',
                              record_date=record, pay_date=pay, per_share=Decimal(amount[1:].split()[0])))
        for line in table['rows']:
            fields = line.split(' | ')
            if 'Quarter ending' in line:
                add(fields[1], date(2026,12,15), date(2026,12,31), fields[3])
            elif line.startswith('January'):
                for ticker, amount in zip(('STRF','STRC','STRK','STRD'), fields[2:], strict=True):
                    add(ticker, day(fields[0]), day(fields[1]), amount)
            else:
                for i in range(0,len(fields),3):
                    add('STRC',day(fields[i]),day(fields[i+1]),fields[i+2])
    if len({e.id for e in rows}) != 189 or len(rows) != 189:
        raise ValueError('Incomplete or repeated record dates')
    return sorted(rows, key=lambda e: (e.record_date, e.ticker))


if __name__ == '__main__':
    for event in declarations():
        print(event.to_json())
