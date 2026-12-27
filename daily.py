"""Create an offline iron ore research note from a dated market snapshot."""
import argparse
import json
from datetime import date
from pathlib import Path
from math import isfinite
from contracts import get_contracts_for_month, get_main_contract
from news import deduplicate_news

def render(data, asof):
    if date.fromisoformat(data['date']) != asof:
        raise ValueError("行情日期与报告日期不符")
    codes = get_contracts_for_month(asof.year, asof.month)
    near = get_main_contract(codes, asof.month)
    bars = data['bars']
    lines = [f"# 铁矿石日报 · {asof}", "",f"近月参考合约 {near}（按交割月份选取）","",
             "|合约|收盘|涨跌幅|持仓变化|","|---|---:|---:|---:|"]
    for code in sorted(codes.values()):
        b = bars[code]
        if not all(isfinite(b[k]) and b[k]>0 for k in ('close','previous')):
            raise ValueError(code)
        lines.append(f"|{code}|{b['close']:.2f}|{b['close']/b['previous']-1:+.2%}|{b['oi_change']:+d}|")
    lines.extend(['','## 跨期价差（元/吨）',''])
    ordered = sorted(codes.values())
    for a,b in zip(ordered,ordered[1:]):
        lines.append(f"- {a} − {b}  {bars[a]['close']-bars[b]['close']:+.2f}")
    lines.extend(['','## 新闻去重',''])
    for item in deduplicate_news(data.get('news',[])):
        lines.append('- '+item['title'])
    return '\n'.join(lines)+'\n'

if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--input',type=Path)
    p.add_argument('--date',type=date.fromisoformat, default=date.today())
    args = p.parse_args()
    sample = args.input is None
    source = args.input or Path(__file__).with_name('example.json')
    data = json.loads(source.read_text(encoding='utf8'))
    day = date.fromisoformat(data['date']) if sample else args.date
    note = render(data,day)
    dest = Path('reports')
    dest.mkdir(exist_ok=True)
    file = dest / (('demo-' if sample else '')+day.isoformat()+'.md')
    file.write_text(('> 合成数据示例\n\n' if sample else '')+note,encoding='utf8')
    print(file)
