# -*- coding: utf-8 -*-
"""Reads the Commerce Control List (Supp. 1 to Part 774), the Country Chart
(Supp. 1 to Part 738) and the Country Groups (Supp. 1 to Part 740) and answers,
for every item of product groups A, B, C and every chart destination, whether
the list requires a license.

Called by check_readings.py.

Everything general code cannot read is in second_reader_by_hand.json. Each by-hand record
quotes the original sentence; the program stops if the quote is not in the
regulation text, if a wording is neither handled by code nor by hand, or if a
by-hand record is not used.
"""
import json
import os
import re
import sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
REGS = ''   # set by main()
SEC = chr(0xA7)
PROBLEMS = []
LOG = {'scopes': [], 'dests': [], 'conj': [], 'excl': [], 'reserved': [], 'empty_parent': [],
       'cut': [], 'no_parent_line': []}


def problem(*a):
    PROBLEMS.append(' '.join(str(x) for x in a))


def norm(s):
    s = re.sub(SEC + r'+\s*', 'sec. ', s)
    return re.sub(r'\s+', ' ', s).strip()


def text_of(e):
    return norm(''.join(e.itertext()))


def load(part):
    return ET.parse(os.path.join(REGS, 'eCFR_15CFR%s_2026-08-28.xml' % part)).getroot()


def supplement1(root):
    return [d for d in root.iter('DIV9') if d.get('N', '').startswith('Supplement No. 1 ')][0]


# ---------------------------------------------------------------- the chart
COLUMNS = ['CB1', 'CB2', 'CB3', 'NP1', 'NP2', 'NS1', 'NS2', 'MT1', 'RS1', 'RS2',
           'FC1', 'CC1', 'CC2', 'CC3', 'AT1', 'AT2']


def read_chart():
    sup = supplement1(load('738'))
    names, chart, footnotes = [], {c: {} for c in COLUMNS}, {}
    for tr in sup.find('.//TBODY').iter('TR'):
        cells = tr.findall('TD')
        first = ''.join(cells[0].itertext())
        marks = ''.join(s.text or '' for s in cells[0].iter('sup'))
        notes = re.findall(r'\d+', ' '.join(s.text or '' for s in cells[0].iter('sup')))
        name = re.sub(r'[\s\d]+$', '', norm(first))
        names.append(name)
        footnotes[name] = notes
        if len(cells) == 17:
            for col, c in zip(COLUMNS, cells[1:]):
                v = text_of(c)
                if v not in ('X', ''):
                    problem('chart cell', name, col, v)
                chart[col][name] = 'y' if v == 'X' else 'n'
        elif len(cells) == 2:
            for col in COLUMNS:
                chart[col][name] = 'u'
        else:
            problem('chart row', name, len(cells), marks)
    if len(names) != 200 or len(set(names)) != 200:
        problem('chart has', len(names), 'rows')
    return names, chart, footnotes, norm(''.join(sup.itertext()))


# --------------------------------------------------------- the country groups
GROUP_NAME = {}      # filled from by_hand.json: name in Part 740 -> name in chart


def read_groups(names):
    sup = supplement1(load('740'))
    groups = {}
    for table in sup.iter('TABLE'):
        keys = None
        for tr in table.iter('TR'):
            cells = [text_of(x) for x in tr]
            if cells and any(re.match(r'\[[A-E]\s*:\s*\d\]', c) for c in cells):
                keys = [re.match(r'\[([A-E])\s*:\s*(\d)\]', c) for c in cells[1:]]
                keys = ['%s:%s' % m.groups() if m else None for m in keys]
                for k in keys:
                    groups.setdefault(k, set())
                continue
            if keys and len(cells) == len(keys) + 1:
                name = re.sub(r'[\s\d]+$', '', cells[0])
                name = GROUP_NAME.get(name, name)
                if name is None:                  # the United States: not a destination in the chart
                    continue
                for k, v in zip(keys, cells[1:]):
                    if v == 'X':
                        if name in names:
                            groups[k].add(name)
                        else:
                            problem('group country not in chart:', name, k)
                    elif v:
                        problem('group cell', name, k, v)
    return groups, norm(''.join(sup.itertext()))


# ------------------------------------------------------------------ the list
def flatten(e, in_note, out):
    for c in e:
        t = c.tag
        if t in ('P', 'FP', 'FP-1', 'FP-2', 'HD1', 'HD2', 'HD3', 'HED', 'HEAD', 'FP1-2'):
            out.append((t, in_note, text_of(c)))
        elif t == 'TABLE':
            for tr in c.iter('TR'):
                cells = [text_of(x) for x in tr if x.tag in ('TD', 'TH')]
                out.append(('TR' if tr.find('TD') is not None else 'TRH', in_note, cells))
        elif t in ('NOTE', 'EDNOTE', 'EXTRACT', 'DIV', 'FTNT', 'SCOL2'):
            flatten(c, in_note or t in ('NOTE', 'EDNOTE', 'FTNT'), out)
        else:
            out.append(('?' + t, in_note, text_of(c)))
    return out


END_LR = re.compile(r'(List[- ]Based License Exceptions|List of Items Controlled|'
                    r'Special Conditions for STA|License Exceptions\b|LVS:|Items:)', re.I)


def read_entries():
    lines = flatten(supplement1(load('774')), False, [])
    heads = [k for k, (t, n, s) in enumerate(lines)
             if t in ('FP-1', 'FP-2') and isinstance(s, str)
             and (re.match(r'\d[A-E]\d{3}\b', s) or s.startswith('EAR99 Items'))]
    entries = {}
    for a, b in zip(heads, heads[1:] + [len(lines)]):
        s = lines[a][2]
        if not re.match(r'\d[ABC]\d{3}', s):
            continue
        if s[:5] in entries:
            problem('entry twice', s[:5])
        body = lines[a + 1:b]
        for k, (t, n, x) in enumerate(body):       # stop at the next section heading
            if t in ('HD1', 'HD2', 'HD3', 'HEAD') and not END_LR.match(x):
                LOG['cut'].append('%s %s' % (s[:5], x))
                body = body[:k]
                break
        entries[s[:5]] = (norm(s[5:]), body)
    return entries, norm(' '.join(x if isinstance(x, str) else ' | '.join(x) for _, _, x in lines))


def split_lr(body):
    """rows of the control table, other lines of the License Requirements
    section, and the rest of the entry"""
    rows, other, k = [], [], 0
    started = False
    for k, (t, n, x) in enumerate(body):
        if isinstance(x, list):
            started = True
            if t == 'TR':
                rows.append(x)
            continue
        if END_LR.match(x):
            break
        if x == 'License Requirements':
            started = True
            continue
        other.append(x)
    return rows, other, body[k:], started


# ----------------------------------------------------------------- the items
MARK = re.compile(r'^([a-z]{1,2}(?:\.(?:\d{1,2}|[a-z]{1,2}))*)(\.|(?=\s))\s*')
RESERVED = re.compile(r'^(?:(?:through|to|and|-|–|,)?\s*\.?[a-z0-9.]{0,8}\s*){0,3}[\[(]\s*reserved|^reserved\b', re.I)
CONJ = re.compile(r'\b(all|both)\s+(?:of\s+)?(?:the\s+)?following\b', re.I)
CONJ_HEAD = re.compile(r'\b(all|both) of the characteristics\b', re.I)
EXCL = re.compile(r'\b(that are NOT|except)\s*:\s*$', re.I)


def successor(tok):
    if tok.isdigit():
        return str(int(tok) + 1)
    if tok == 'z':
        return 'aa'
    return tok[:-1] + chr(ord(tok[-1]) + 1)


def legal(prev, cur):
    if prev is None:
        return cur == ['a']
    if len(cur) == len(prev) + 1 and cur[:-1] == prev and cur[-1] in ('a', '1'):
        return True
    n = len(cur)
    return n <= len(prev) and cur[:-1] == prev[:n - 1] and cur[-1] == successor(prev[n - 1])


def read_items(ecc, heading, rest, hand):
    misplaced = hand['paragraph_in_note'].get(ecc, {})
    not_items = hand['not_a_paragraph'].get(ecc, {})
    jumps = hand['order'].get(ecc, {})
    if ecc in hand['no_list']:
        hand['no_list'][ecc]['used'] = True
        return [''], {}, []
    start = None
    for k, (t, n, x) in enumerate(rest):
        if isinstance(x, str) and re.match(r'Items\s*:', x):
            start = k
            break
    if start is None:
        first = hand['items_start'].get(ecc)
        for k, (t, n, x) in enumerate(rest):
            if first and isinstance(x, str) and x.startswith(first['original']):
                start = k
                first['used'] = True
        if start is None:
            for k, (t, n, x) in enumerate(rest):
                if isinstance(x, str) and re.match(r'The list of items controlled i[sn]', x, re.I):
                    start = k
    if start is None:
        problem(ecc, 'no list of items found')
        return [], {}, []
    para, order, prev, reserved = {}, [], None, []
    for t, n, x in rest[start:]:
        if not isinstance(x, str):
            continue
        x = re.sub(r'^(Items\s*:|List of Items Controlled(?= a\.))\s*', '', x)
        if not x:
            continue
        hit = [r for o, r in misplaced.items() if x.startswith(o)]
        if hit:
            hit[0]['used'] = True
        elif n:
            continue
        hit = [r for o, r in not_items.items() if x.startswith(o)]
        if hit:
            hit[0]['used'] = True
            continue
        m = MARK.match(x)
        if not m:
            if not re.match(r'The list of items controlled i[sn]|Note|N\.B\.|Technical', x, re.I):
                problem(ecc, 'unmarked paragraph:', x[:120])
            continue
        q, body = m.group(1), x[m.end():]
        toks = q.split('.')
        if not legal(prev, toks) and len(toks) > 1 and toks[-1] in ('a', '1') and legal(prev, toks[:-1]):
            # the parent has no line of its own (3A001.z.1.a directly after z)
            LOG['no_parent_line'].append('%s %s' % (ecc, x[:100]))
        elif not legal(prev, toks):
            hit = [r for o, r in jumps.items() if x.startswith(o)]
            if hit:
                hit[0]['used'] = True
            else:
                problem(ecc, 'paragraph order', prev and '.'.join(prev), '->', x[:100])
        prev = toks
        if RESERVED.match(body):
            last = re.match(r'^(?:through|to|and|-|–)\s*\.?([a-z0-9]+(?:\.[a-z0-9]+)*)', body)
            if last:
                prev = last.group(1).split('.')
            reserved.append(q)
            LOG['reserved'].append('%s %s' % (ecc, x[:120]))
            continue
        if q in para:
            problem(ecc, 'paragraph twice', q)
        para[q] = body
        order.append(q)
    # leaves, conditions, exclusion lists
    children = {}
    for q in order + reserved:
        p = q
        while '.' in p:
            p = p.rpartition('.')[0]
            children.setdefault(p, []).append(q)
    conj_hand = hand['conditions'].get(ecc, {})
    group = {}
    if order and (CONJ.search(heading) or CONJ_HEAD.search(heading)):
        group[''] = 'heading: ' + heading
    if '' in conj_hand:
        group[''] = 'by hand: ' + heading
        conj_hand['']['used'] = True
    for q in order:
        if q in children:
            if CONJ.search(para[q]):
                group[q] = 'phrase: ' + para[q]
            if EXCL.search(para[q]):
                group[q] = 'excl: ' + para[q]
                LOG['excl'].append('%s %s: %s' % (ecc, q, para[q][-140:]))
            if q in conj_hand:
                conj_hand[q]['used'] = True
                group[q] = 'by hand: ' + para[q]
    items = []
    for q in order:
        live = [c for c in children.get(q, []) if c in para]
        if live:
            continue
        if q in children:
            LOG['empty_parent'].append('%s %s: %s' % (ecc, q, para[q][:160]))
            continue
        toks = q.split('.')
        chain = [''] + ['.'.join(toks[:k]) for k in range(1, len(toks))]
        top = next((c for c in chain if c in group), None)
        item = q if top is None else top
        if item not in items:
            items.append(item)
            if top is not None:
                LOG['conj'].append('%s [%s] %s' % (ecc, top, group[top][:60] + ' ... ' + group[top][-110:]))
    if not order and not reserved:
        items = ['']
    if ecc in hand['also_item']:
        hand['also_item'][ecc]['used'] = True
        items = [''] + items
    return items, para, reserved


# ------------------------------------------------------- scopes of the rows
REF = r'(?:%s)?\.?[a-z]{1,2}(?:\.(?:\d{1,2}|[a-z]))*\.?'


def parse_refs(ecc, s):
    """'.a, .b.1 and .d through .f' -> list of refs, or None"""
    s = s.strip().rstrip('.')
    s = re.sub(r'\s+(?:only|of this entry)$', '', s)
    if not s:
        return None
    s = re.sub(r'^(?:paragraphs?|commodities in|items in|items controlled (?:by|in|under))\s+', '', s)
    parts = re.split(r'\s*(?:,\s*and\s+|,\s*or\s+|,|;|\s+and\s+|\s+or\s+|\s*&\s*)\s*', s)
    out = []
    one = re.compile(r'^(?:' + ecc + r')?(\.?)([a-z]{1,2}(?:\.(?:\d{1,2}|[a-z]))*)$')
    for p in parts:
        p = p.strip()
        if not p:
            continue
        r = re.split(r'\s+(?:through|to|thru)\s+|\s*[-–]\s*', p)
        ms = [one.match(x) for x in r]
        if not all(ms) or len(ms) > 2:
            return None
        if len(ms) == 1:
            out.append(ms[0].group(2))
        else:
            a, b = ms[0].group(2).split('.'), ms[1].group(2).split('.')
            if len(b) == 1 and len(a) > 1:
                b = a[:-1] + b
            if a[:-1] != b[:-1]:
                return None
            k = a[-1]
            out.append('.'.join(a))
            for _ in range(200):
                if k == b[-1]:
                    break
                k = successor(k)
                out.append('.'.join(a[:-1] + [k]))
            else:
                return None
    return out or None


def parse_scope(ecc, s):
    """general code: returns {ref: 'y'|'u'|'n'}, '*' is the default, or None"""
    s = s.strip()
    m = re.match(r'^(?:the )?entire entry\.?$', s, re.I)
    if m:
        return {'*': 'y'}
    m = re.match(r'^entire entry,?\s*except(?:\s+for)?\s+(.*)$', s, re.I)
    if m:
        refs = parse_refs(ecc, m.group(1))
        return None if refs is None else dict([('*', 'y')] + [(r, 'n') for r in refs])
    refs = parse_refs(ecc, s)
    return None if refs is None else dict([('*', 'n')] + [(r, 'y') for r in refs])


def under(q, ref):
    return ref == '*' or q == ref or q.startswith(ref + '.')


def cover(item, reading, heading_only=False):
    """how a scope reading covers an item: most specific ref wins; an item that
    lies above a differently read ref is covered in part. heading_only: the item
    '' stands next to lettered items (4A005) and is judged by '*' alone"""
    if item == '' and heading_only:
        return reading['*']
    if item in reading:
        value = reading[item]
    else:
        best = max((r for r in reading if r != '' and under(item, r)),
                   key=lambda r: -1 if r == '*' else len(r), default=None)
        value = reading[best] if best is not None else 'n'
    below = {v for r, v in reading.items()
             if r not in ('*', '') and r != item and (item == '' or r.startswith(item + '.'))}
    if below - {value}:
        return 'u'
    return value


# ------------------------------------------------------------- destinations
class World:
    def __init__(self, names, chart, groups, notes):
        self.names, self.chart, self.groups, self.notes = names, chart, groups, notes

    def members(self, words):
        out = set()
        for w in words:
            if w == 'ALL':
                out |= set(self.names)
            elif w in self.groups:
                out |= self.groups[w]
            elif w.startswith('footnote '):
                out |= {n for n in self.names if w[9:] in self.notes[n]}
            elif w in self.names:
                out.add(w)
            else:
                problem('unknown destination word', w)
        return out

    def dest(self, d):
        """d: {'column': 'NS1'} or {'yes': [...], 'yes_minus': [...],
        'yes_plus': [...], 'unclear': [...]}; words are country names, Country
        Groups ('D:5'), 'ALL', or 'footnote N' of the chart"""
        res = dict.fromkeys(self.names, 'n')
        for col in d.get('columns', [d['column']] if 'column' in d else []):
            for n in self.names:
                if RANK[self.chart[col][n]] > RANK[res[n]]:
                    res[n] = self.chart[col][n]
        yes = (self.members(d.get('yes', [])) - self.members(d.get('yes_minus', []))) \
            | self.members(d.get('yes_plus', []))
        for n in yes:
            res[n] = 'y'
        for n in self.members(d.get('unclear', [])):
            res[n] = 'u'
        for n in self.members(d.get('unclear_where_yes', [])):
            if res[n] == 'y':
                res[n] = 'u'
        for n in self.members(d.get('no', [])):
            res[n] = 'n'
        return ''.join(res[n] for n in self.names)


# lines of a License Requirements section that state nothing by themselves
SHORT = re.compile(
    r'^(Reasons? for Control\s*:?\s*[A-Za-z, ]{0,60}|Control\(s\):?|Reporting Requirements\b.*|'
    r'License Requirements?( Notes?)?\s*:?|Notes?\s*:?|(Technical|Heading) Notes?\s*:?|'
    r'(See|see) sec\. 743\.\d of the EAR for (reporting|thermal camera reporting).*|'
    r'Note to mixtures:.*|(\d\. )?MIXTURES:|Calculation of concentrations of [A-Z]+-controlled chemicals:|'
    r'[aA]\. (Chemicals Not Eligible|\[Reserved\])|)$', re.I)
COLUMN = re.compile(r'^(CB|NP|NS|MT|RS|FC|CC|AT)[\s:]*Col(?:umn|\.)?\s*(\d)\s*[.,;]?$', re.I)
RANK = {'n': 0, 'u': 1, 'y': 2}


def meet(a, b):
    return a if RANK[a] <= RANK[b] else b


def main(folder):
    global REGS
    REGS = str(folder)
    with open(os.path.join(HERE, 'second_reader_by_hand.json'), encoding='utf-8') as f:
        hand_raw = json.load(f)
    GROUP_NAME.update({r['original']: r['chart_name'] for r in hand_raw['country_names']})
    for r in hand_raw['chart_footnotes']:
        r['original'] = norm(r['original'])

    names, chart, footnotes, t738 = read_chart()
    groups, t740 = read_groups(names)
    entries, t774 = read_entries()
    full = {'774': t774, '738': t738, '740': t740}
    for r in hand_raw['country_follows']:
        if norm(r['original']) not in t738:
            problem('by-hand quote not in the text:', r['original'])
        for col in COLUMNS:
            if chart[col][r['country']] != chart[col][r['follows']]:
                LOG['cut'].append('chart: %s set to %s in %s' % (r['country'], r['follows'], col))
            chart[col][r['country']] = chart[col][r['follows']]
        footnotes[r['country']] = footnotes[r['country']] + footnotes[r['follows']]
    world = World(names, chart, groups, footnotes)

    # index the by-hand records and check every quote
    records = []

    def index(section):
        out = {}
        for r in hand_raw[section]:
            r['used'] = False
            records.append((section, r))
            for q in ([r['original']] + r.get('also_original', [])):
                if norm(q) not in full[r.get('part', '774')]:
                    problem('by-hand quote not in the text:', section, r.get('eccn'), q[:90])
            out.setdefault(r.get('eccn', '*'), {})[r.get('paragraph', norm(r['original']))] = r
        return out

    hand = {k: index(k) for k in ('paragraph_in_note', 'not_a_paragraph', 'order', 'conditions',
                                  'scopes', 'destinations', 'text_requirements', 'changes')}
    for k in ('items_start', 'also_item', 'no_list', 'no_requirement'):
        hand[k] = {e: list(v.values())[0] for e, v in index(k).items()}
    ignore = {}
    for r in hand_raw['read_and_no_effect']:
        r['used'] = False
        records.append(('read_and_no_effect', r))
        ignore.setdefault(r['eccn'], []).append(r)

    answers, meta = {}, {'entries_without_requirement': [], 'text_form': []}
    for ecc, (heading, body) in entries.items():
        rows, other, rest, started = split_lr(body)
        reqs = []                                     # (label, scope reading, dest string)
        hs = hand['scopes'].get(ecc, {})
        for cells in rows:
            left, right = cells[0], ' | '.join(cells[1:])
            if len(cells) == 1 or not right:
                other.append(left)                    # read together with the other lines
                continue
            m = re.match(r'^(CB|NP|NS|MT|RS|FC|CC|AT|UN|CW|SS|EI|SL|SI)\s+(?:applies|apply)\s+(?:to\s+)?(.*)$', left)
            scope = parse_scope(ecc, m.group(2)) if m else None
            how = 'code'
            if left in hs:
                scope, how = hs[left]['reading'], 'hand'
                hs[left]['used'] = True
            if scope is None:
                problem(ecc, 'scope not handled:', left)
                scope = {'*': 'u'}
            c = COLUMN.match(right)
            dh = 'code'
            if c:
                dest = world.dest({'column': c.group(1).upper() + c.group(2)})
            else:
                r = hand['destinations'].get(ecc, {}).get(right) or hand['destinations'].get('*', {}).get(right)
                if r is None:
                    problem(ecc, 'destination not handled:', right)
                    dest = 'u' * 200
                else:
                    r['used'] = True
                    dh = 'hand'
                    dest = world.dest(r['reading'])
            reqs.append([left + ' | ' + right, scope, dest])
            LOG['scopes'].append('%s\t%s\t%s\t%s' % (how, ecc, left, json.dumps(scope)))
            LOG['dests'].append('%s\t%s\t%s' % (dh, right, ecc))
        for r in hand['text_requirements'].get(ecc, {}).values():
            r['used'] = True
            reqs.append(['text: ' + r['original'], r['scope'], world.dest(r['destination'])])
            meta['text_form'].append(ecc)
        # every other line of the section must be known
        for x in other:
            if SHORT.match(x):
                continue
            hit = [r for r in ignore.get(ecc, []) + ignore.get('*', []) if x.startswith(norm(r['original']))]
            hit += [r for r in hand['text_requirements'].get(ecc, {}).values()
                    if norm(r['original']) in x or x in norm(r['original'])]
            hit += [r for r in hand['changes'].get(ecc, {}).values()
                    if norm(r['original']) in x or x in norm(r['original'])]
            if not hit:
                problem(ecc, 'line in License Requirements not read:', x[:300])
            for r in hit:
                r['used'] = True
        if not reqs:
            meta['entries_without_requirement'].append(ecc)
            if ecc in hand['no_requirement']:
                hand['no_requirement'][ecc]['used'] = True
            else:
                problem(ecc, 'no license requirement:', heading[:200])
            continue
        items, para, reserved = read_items(ecc, heading, rest, hand)
        for lab, scope, dest in reqs:
            for ref in scope:
                if ref not in ('*', '') and ref not in para and ref not in reserved \
                        and not any(p.startswith(ref + '.') for p in para):
                    problem(ecc, 'scope names a paragraph that is not in the list:', ref, '|', lab[:120])
        if not items:
            meta['entries_without_requirement'].append(ecc + ' (all paragraphs Reserved)')
            continue
        res = {}
        for item in items:
            mine = reqs
            for r in hand['changes'].get(ecc, {}).values():
                r['used'] = True
                v = cover(item, r['scope'])
                if v == 'n':
                    continue
                if r['kind'] == 'add':
                    mine = mine + [[r['original'], r['scope'], world.dest(r['destination'])]]
                elif v == 'u':
                    problem(ecc, item, 'change covers part of an item', r['original'][:80])
                elif r['kind'] == 'replace':
                    mine = [[r['original'], {'*': 'y'}, world.dest(r['destination'])]]
                elif r['kind'] == 'make_unclear':
                    who = world.members(r['countries'])
                    mine = [[lab, sc, ''.join('u' if n in who and d == 'y' else d for n, d in zip(names, de))]
                            if lab.startswith(r['rows']) else [lab, sc, de] for lab, sc, de in mine]
                else:
                    problem('unknown kind of change', r['kind'])
            cov = {id(sc): cover(item, sc, ecc in hand['also_item']) for _, sc, _ in mine}
            line = []
            for k in range(200):
                best = 'n'
                for lab, scope, dest in mine:
                    v = meet(cov[id(scope)], dest[k])
                    if RANK[v] > RANK[best]:
                        best = v
                line.append(best)
            res[item] = ''.join(line)
        answers[ecc] = res

    for sec, r in records:
        if not r['used']:
            problem('by-hand record not used:', sec, r.get('eccn'), r['original'][:90])
    if PROBLEMS:
        raise SystemExit('\n'.join(PROBLEMS[:20]))
    return {'countries': names, 'answers': answers}
