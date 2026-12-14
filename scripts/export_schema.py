import json
from pathlib import Path

if __name__ == '__main__':
    print(json.dumps({'repo': 'A11yAudit', 'files': len(list(Path('.').rglob('*.py')))}, indent=2))
