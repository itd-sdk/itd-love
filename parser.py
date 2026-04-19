import re

from logger import get_logger

l = get_logger()

def parse_form(message: str) -> tuple[str, int, str, str | None] | None:
    try:
        contents = message.splitlines()
        parsed = []
        for name, content in zip(['name', 'age', 'bio', 'town'], contents):
            content = re.split(r'\d\. ', content)[1]
            if name in ('name', 'town'):
                assert len(content) < 128
            if name == 'age':
                assert 5 < int(content) < 100
            parsed.append(content)

        if len(parsed) == 3:
            parsed.append(None)

        return tuple(parsed)

    except Exception as e:
        l.error('failed to parse - %s: %s', e.__class__.__name__, e)
        return None