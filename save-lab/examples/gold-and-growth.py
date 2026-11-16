"""Write an example edit for the first party member in a newly generated save."""
import argparse
import json
from pathlib import Path

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('save', type=Path)
parser.add_argument('patch', type=Path)
args = parser.parse_args()
state = json.loads(args.save.read_text(encoding='utf-8-sig'))['state']
owner = state['selected'][0]
growth = {'xp': 200, 'allocations': {'str': 2, 'int': 0, 'agi': 0}}
with args.patch.open('x', encoding='utf-8') as output:
    json.dump({'gold': 1500, 'characters': {owner: growth}}, output, indent=2)
    output.write('\n')
