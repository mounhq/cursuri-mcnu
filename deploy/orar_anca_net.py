"""orar-anca: when drept.ase.ro doesn't answer, try again next time instead of failing the unit.
Only if it stays unreachable for 12 hours is there one message (and the unit fails), like any other alert."""
import sys
from pathlib import Path

p = Path(sys.argv[1])
t = p.read_text(encoding='utf-8')


def once(old, new):
    global t
    n = t.count(old)
    if n != 1:
        raise SystemExit(f'expected 1x, found {n}: {old[:80]}')
    t = t.replace(old, new)


once("""    code = check_faculty(state, announce=not healed)  # after a manual copy the change was already announced
    local = sync_local(state)
""", """    try:
        code = check_faculty(state, announce=not healed)  # after a manual copy the change was already announced
    except (urllib.error.URLError, TimeoutError, ConnectionError) as err:
        code = unreachable(state, err)
    else:
        if state.pop('unreachable_since', None) is not None:
            state.pop('unreachable_told', None)
            save_json(STATE, state)
    local = sync_local(state)
""")
once("""

def sync_local(state):""", '''

def unreachable(state, err, hours=12):
    """drept.ase.ro didn't answer (timeout, 5xx): try again on the next run. Tell once if it stays down for half a day."""
    now = dt.datetime.now()
    since = state.setdefault('unreachable_since', now.isoformat(timespec='minutes'))
    save_json(STATE, state)
    print(f'Site-ul ASE nu a răspuns ({err}); încerc data viitoare.', file=sys.stderr)
    if (now - dt.datetime.fromisoformat(since)).total_seconds() < hours * 3600 or state.get('unreachable_told'):
        return 0
    state['unreachable_told'] = True
    save_json(STATE, state)
    return alert(f'{PAGE_URL} nu mai răspunde de pe {since.replace("T", " ")}, așa că orarul nu s-a mai putut verifica. '
                 f'Ultima eroare: {err}')


def sync_local(state):''')
p.write_text(t, encoding='utf-8')
print('ok')
