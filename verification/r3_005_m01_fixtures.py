"""Deterministic saved-view mutations; some valid views fail only slot binding."""
import copy


def mutations(valid, other):
    """Yield (name, mutated view, accepted by the standalone UI contract)."""
    replacements = [
        ('input_hash', 'input_hash', '0' * 64),
        ('version', 'version', 'invalid-gallery'),
        ('origin', 'origin', 'incorrect origin'),
        ('generation_sha', 'generation_sha', '0' * 40),
        ('string_modulus', 'P', str(valid['P'])),
        ('string_degree', 'm', str(valid['m'])),
        ('boolean_positive', 'p', True),
        ('boolean_negative', 'q', False),
        ('fraction_positive', 'p', 0.5),
        ('null_family', 'family_id', None),
        ('wrong_modulus', 'P', 127 if valid['P'] == 37 else 37),
        ('wrong_degree', 'm', valid['m'] + 1),
        ('wrong_family', 'family_id', other['family_id']),
        ('negative_positive', 'p', -1),
        ('out_of_bounds_negative', 'q', valid['P']),
    ]
    for name, key, value in replacements:
        bad = copy.deepcopy(valid);bad[key] = value
        yield name, bad, False
    for key in valid:
        bad = copy.deepcopy(valid);del bad[key]
        yield 'missing_' + key, bad, False
    bad = copy.deepcopy(valid);bad['unexpected'] = 0
    yield 'unknown_field', bad, False
    # These are valid UI settings, but cannot replace a different saved slot/CSV.
    yield 'other_valid_observation', copy.deepcopy(other), True
    bad = copy.deepcopy(valid);bad['p'] -= 1
    yield 'different_positive_budget', bad, True
    bad = copy.deepcopy(valid);bad['q'] -= 1
    yield 'different_negative_budget', bad, True
