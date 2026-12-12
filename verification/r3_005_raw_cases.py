"""Deterministic raw-text cases shared by the real UI and the evidence checker."""
from verification.r3_005_inputs import parse_json


def raw_json_cases(raw):
    """Yield (case, payload, UI acceptance). None denotes a bytes-only test."""
    view = parse_json(raw)
    assert raw.startswith(b'{')

    def insert(pair):
        return b'{' + pair + b',' + raw[1:]

    for token, field, label in [(b'NaN', b'p', 'nan'), (b'Infinity', b'q', 'infinity'),
                                (b'-Infinity', b'p', 'negative_infinity')]:
        name = b'"' + field + b'"'
        value = str(view[field.decode()]).encode()
        yield 'shadow_' + label, insert(name + b':' + token), False
        yield 'direct_' + label, raw.replace(name + b': ' + value, name + b': ' + token), False
    for key in view:
        # Copy the original scalar token, including the quotes of strings.
        line = next(line.strip().rstrip(b',') for line in raw.splitlines()
                    if line.strip().startswith(b'"' + key.encode() + b'":'))
        yield 'same_' + key, insert(line), True
    yield 'duplicate_key', insert(b'"version":"invalid-gallery"'), True
    yield 'escaped_key', insert(br'"\u0070":-1'), True
    yield 'bad_last', raw.rstrip()[:-1] + b',"p":-1}', False
    yield 'trailing_value', raw + b'{}', False
    yield 'trailing_comma', raw.rstrip()[:-1] + b',}', False
    yield 'comment', b'/* not JSON */' + raw, False
    yield 'bad_escape', raw.replace(b'gallery', br'gal\lery'), False
    yield 'bom', b'\xef\xbb\xbf' + raw, False
    yield 'invalid_utf8', raw.replace(b'gallery', b'gal\xfflery'), None
    yield 'utf16', raw.decode().encode('utf-16-le'), None
