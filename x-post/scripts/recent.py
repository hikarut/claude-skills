#!/usr/bin/env python3
"""投稿文を作る前に、過去の投稿データ（data/posts.csv）の鮮度と直近の状態を確かめる。

使い方:
  python3 recent.py                     # データの鮮度・直近7日の投稿とテーマの比率
  python3 recent.py --url <URL> [...]   # その記事を過去に投稿したか、再投稿してよいか

出力:
  - 最後の投稿日と、反応（インプレッション）が入っている最後の投稿日。古ければ「更新が必要」と出す
  - 直近7日の投稿（日時・インプレッション・冒頭）と、「データ×AI」の投稿の比率（キーワードによる目安）
  - --url：同じ URL の過去の投稿と反応。直近3か月の中央値を上回っていれば「再投稿してよい」、
    下回っていれば「再投稿しない」と出す
"""
import argparse
import csv
import datetime as dt
import os
import re
import statistics
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CSV = os.path.join(HERE, '..', 'data', 'posts.csv')
STALE_DAYS = 7  # 最後の投稿がこれより古ければ、データの更新が必要とみなす

# 「データ×AI」（このアカウントで一番伸びるテーマ）の目安になる語
DATA_AI = re.compile(r'オントロジー|セマンティック|ナレッジグラフ|Text-to-SQL|SQL|データ分析|分析基盤|データ基盤|データ活用|'
                     r'データカタログ|メタデータ|BI|ダッシュボード|Palantir|FDE|dbt|Snowflake|BigQuery|Databricks|DWH', re.I)
# 伸びにくい出所（ニュースサイト）
NEWS = re.compile(r'itmedia|zdnet|enterprisezine|prtimes|gamebusiness|hashout|nikkei|impress', re.I)
URL = re.compile(r'https?://[^\s　」）)]+')


def parse_date(s):
    m = re.match(r'(\d{4})/(\d{1,2})/(\d{1,2})\D*(\d{1,2}):(\d{2})', s or '')
    return dt.datetime(*map(int, m.groups())) if m else None


def norm(u):
    return re.sub(r'[?#].*$', '', u).rstrip('/').lower()


def imp(r):
    try:
        return int(r['imp'])
    except (ValueError, TypeError):
        return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--url', nargs='*', default=[])
    a = ap.parse_args()
    rows = [r for r in csv.DictReader(open(CSV, encoding='utf-8')) if parse_date(r['date'])]
    for r in rows:
        r['_d'] = parse_date(r['date'])
    rows.sort(key=lambda r: r['_d'])
    now = dt.datetime.now()

    # 1) データの鮮度
    posted = [r for r in rows if r['_d'] <= now]
    last = posted[-1]['_d'] if posted else None
    measured = [r for r in posted if imp(r)]
    last_m = measured[-1]['_d'] if measured else None
    print(f'件数 {len(rows)}（{rows[0]["_d"]:%Y/%m/%d}〜{rows[-1]["_d"]:%Y/%m/%d}。今日より後の予約投稿 {len(rows) - len(posted)} 件）')
    print(f'最後の投稿 {last:%Y/%m/%d %H:%M}、反応が入っている最後の投稿 {last_m:%Y/%m/%d %H:%M}' if last and last_m else '投稿がない')
    if not last or (now - last).days >= STALE_DAYS:
        print(f'→ データが古い（{STALE_DAYS}日以上前）。update_posts.py で更新してから使う')

    # 2) 直近7日の投稿と、データ×AI の比率
    week = [r for r in posted if (now - r['_d']).days < 7]
    print(f'\n直近7日の投稿 {len(week)} 件（imp は計測済みのもの）')
    for r in week:
        tag = 'データ×AI' if DATA_AI.search(r['text']) else 'その他　'
        news = ' ［ニュースサイト］' if NEWS.search(r['text']) else ''
        print(f'  {r["_d"]:%m/%d %H:%M}  imp {imp(r) if imp(r) is not None else "-":>6}  {tag}  {r["text"][:36].replace(chr(10), " ")}{news}')
    if week:
        n = sum(1 for r in week if DATA_AI.search(r['text']))
        ratio = n / len(week)
        print(f'データ×AI の比率（キーワードによる目安）：{n}/{len(week)}（{ratio:.0%}）' + ('　→ 6割未満。次はデータ×AI の記事を優先する' if ratio < 0.6 else ''))
    recent = [imp(r) for r in measured if (now - r['_d']).days <= 90]
    med = statistics.median(recent) if recent else None
    if med is not None:
        print(f'直近3か月のインプレッション中央値：{med:,.0f}')

    # 3) 同じ URL の過去の投稿（再投稿してよいか）
    for u in a.url:
        hits = [r for r in rows if any(norm(x) == norm(u) for x in URL.findall(r['text']))]
        print(f'\n{u}')
        if not hits:
            print('  過去に投稿していない')
            continue
        best = max((imp(r) or 0) for r in hits)
        for r in hits:
            print(f'  {r["_d"]:%Y/%m/%d %H:%M}  imp {imp(r) if imp(r) is not None else "-（未計測）"}')
        if med is None or all(imp(r) is None for r in hits):
            print('  → 反応が未計測。再投稿は、反応が分かってから判断する')
        elif best > med:
            print(f'  → 過去の反応（最大 {best:,}）が直近の中央値（{med:,.0f}）を上回る。再投稿してよい')
        else:
            print(f'  → 過去の反応（最大 {best:,}）が直近の中央値（{med:,.0f}）以下。再投稿しない（別の記事にする）')


if __name__ == '__main__':
    sys.exit(main())
