# © 2026 Hiroshi Chitose + Interscale Inc. All rights reserved
"""Make one-fault variants of the sample data and check that the builder catches each one."""
import json, copy, sys, subprocess, pathlib, tempfile
repo = pathlib.Path(sys.argv[1]); builder = sys.argv[2]; out = pathlib.Path(sys.argv[3]); out.mkdir(parents=True, exist_ok=True)
ja = json.load(open(repo/'sample/map_data.ja.json', encoding='utf-8'))
cx = json.load(open(repo/'sample/context_map.ja.json', encoding='utf-8'))
ms = str(repo/'sample/manuscript.ja.txt')
def node(d, i): return next(n for n in d['nodes'] if n['id'] == i)
V = {}
def v(name, base, f, expect):
    d = copy.deepcopy(base); f(d); p = out/f'{name}.json'; json.dump(d, open(p,'w',encoding='utf-8'), ensure_ascii=False); V[name] = (str(p), expect)
# earlier checks
v('01_number_altered', ja, lambda d: node(d,'r_light').update(description=node(d,'r_light')['description'].replace('1.8','2.8')), 'R')
v('02_invented_quote', ja, lambda d: node(d,'q')['quotes'].append({'section':'1','text':'光は座席より強い。'}), 'R')
v('03_invented_reference', ja, lambda d: d['references'].update({'9':'[9] 架空Z. 存在しない文献. 2020.'}), 'R')
v('04_invented_relation', ja, lambda d: d['links'].append({'from':'q','to':'d_limits','quote':{'section':'1','text':'光は座席より強い。'}}), 'R')
v('05_structure_one_quote', ja, lambda d: d['links'].append({'from':'q','to':'d_design','kind':'structure','quotes':[node(d,'q')['quotes'][0]]}), 'R')
v('06_structure_bad_pair', ja, lambda d: d['links'].append({'from':'court','to':'d_limits','kind':'structure','quotes':[node(d,'court')['quotes'][0], node(d,'d_limits')['quotes'][0]]}), 'R')
v('07_duplicate_relation', ja, lambda d: d['links'].append(copy.deepcopy(d['links'][0])), 'R')
v('08_wrong_kind', ja, lambda d: d['links'][0].update(kind='inferred'), 'R')
# new checks ported from analysis/
v('09_uncovered_sentence', ja, lambda d: node(d,'r_cloud')['quotes'].pop(0), 'R')
v('10_excluded_not_in_ms', ja, lambda d: d.update(excluded=['この文は原稿にない。']), 'R')
v('11_excluded_valid', ja, lambda d: d.update(excluded=['この論文は架空のものである。']), 'Y')
v('12_cited_ref_missing', ja, lambda d: node(d,'patch').update(refs=[]), 'Y')
v('13_link_quote_no_words', ja, lambda d: d['links'].append({'from':'r_light','to':'site','quote':{'section':'3','text':'1.8'}}), 'R')
v('14_structure_same_quote', ja, lambda d: d['links'].append({'from':'q','to':'d_design','kind':'structure','quotes':[node(d,'d_design')['quotes'][0], node(d,'d_design')['quotes'][0]]}), 'R')
v('15_all_lines_minor', cx, lambda d: [l.update(minor=True) for l in d['links'] if 'seating' in (l['from'], l['to'])], 'Y')
def dup_reading(d):
    l = next(l for l in d['links'] if l.get('reading_flow')); q = l['reading_flow']['quotes']; q[1] = dict(q[0])
v('16_reading_same_quote', cx, dup_reading, 'R')
def nonunique(d):
    l = next(l for l in d['links'] if l.get('reading_flow') and l['from']=='frequency')
    q = l['reading_flow']['quotes'][0]; q['text'] = '1.8倍の頻度で座った。'
v('17_reading_quote_two_places', cx, nonunique, 'R')
args = [f'{ms}::{p}::ja' for p,_ in V.values()] + [f'{ms}::{repo}/sample/map_data.ja.json::ja', f'{ms}::{repo}/sample/context_map.ja.json::ja']
res = json.loads(subprocess.run([sys.executable, str(pathlib.Path(__file__).with_name('run_builder_20261214.py')), builder, *args], capture_output=True, text=True).stdout)
base = {r['js']: r for r in res['results']}
bj, bc = base[f'{repo}/sample/map_data.ja.json'], base[f'{repo}/sample/context_map.ja.json']
print('page errors', res['errors'])
rows = []
for name,(p,expect) in V.items():
    r = base[p]; b = bc if name in ('15_all_lines_minor','16_reading_same_quote','17_reading_quote_two_places') else bj
    newR = [x for x in r['R'] if x not in b['R']]; newY = [x for x in r['Y'] if x not in b['Y']]
    got = 'R' if newR else ('Y' if newY else '-')
    msg = (newR or newY or [{'msg':''}])[0]['msg'][:70]
    rows.append((name, expect, got, 'OK' if got==expect else 'NG', msg)); print(*rows[-1], sep=' | ')
json.dump(rows, open(out/'fault_results.json','w',encoding='utf-8'), ensure_ascii=False, indent=1)
