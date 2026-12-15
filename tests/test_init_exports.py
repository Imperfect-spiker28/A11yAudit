import importlib


def test_init_has_version() -> None:
    if 'a11yaudit':
        mod = importlib.import_module('a11yaudit')
        assert hasattr(mod, '__version__')
