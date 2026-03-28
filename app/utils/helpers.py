from datetime import datetime


def format_datetime(dt):
    if dt is None:
        return ''
    return dt.strftime('%Y-%m-%d %H:%M')


def truncate_text(text, length=100):
    if len(text) <= length:
        return text
    return text[:length] + '...'
