# Dangdang crawler v9 - only unfilled categories
import requests, csv, time, re, sys
sys.stdout.reconfigure(encoding='utf-8')
from bs4 import BeautifulSoup

CSV = 'C:/Users/34390/Desktop/dangdang_books.csv'
FIELDS = ['book_name','now_price','original_price','discount','comment_count','authors','publisher','publish_date','category']
SESSION = requests.Session()
SESSION.headers.update({"User-Agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36","Accept-Language":"zh-CN,zh;q=0.9"})

# 先统计每个分类已有多少条
cats = {}
with open(CSV,'r',encoding='utf-8-sig') as f:
    for r in csv.DictReader(f):
        c = r.get('category','?')
        cats[c] = cats.get(c,0)+1
print('当前分布:')
for c,n in sorted(cats.items()): print(f'  {c}: {n}')

# 只爬已有条数<4000的分类，并增加页数
BATCH = [
    # 这些是新发现的，之前可能没数据
    ('meishi',   '01.10.00.00.00.00', 100),
    ('meirong',  '01.11.00.00.00.00', 100),
    ('lvyou',    '01.12.00.00.00.00', 100),
    ('manhua',   '01.09.00.00.00.00', 100),
    ('qinggan',  '01.38.00.00.00.00', 100),
    ('kaoyan',   '01.54.00.00.00.00', 100),
    ('yinxiang', '03.00.00.00.00.00', 100),
    ('jiaofu',   '05.00.00.00.00.00', 100),
]

def clean(t):
    if not t: return ""
    for s in ["。","！","？","——","；"]:
        i=t.find(s)
        if i>5: t=t[:i]
    return t.strip()[:100]

def enum(txt):
    if not txt: return 0
    m=re.search(r'(\d+)',txt.replace(',',''))
    return int(m.group(1)) if m else 0

def eprice(txt):
    if not txt: return 0.0
    m=re.search(r'(\d+\.?\d*)',txt)
    return float(m.group(1)) if m else 0.0

def parse(li, cname):
    ne=li.select_one('a[name="itemlist-title"]')
    if not ne: return None
    raw=ne.get('title','') or ne.get_text(strip=True)
    name=clean(raw)
    if not name: return None
    np_=eprice((li.select_one('span.search_now_price') or type('',(),{'get_text':lambda s:''})()).get_text())
    op_=eprice((li.select_one('span.search_pre_price') or type('',(),{'get_text':lambda s:''})()).get_text())
    de=li.select_one('span.search_discount')
    dm=re.search(r'([\d.]+)折',de.get_text(strip=True) if de else '')
    disc=float(dm.group(1)) if dm else 0.0
    ce=li.select_one('a.search_comment_num')
    comm=enum(ce.get_text() if ce else '')
    al=li.select('a[name="itemlist-author"]')
    auth=', '.join([a.get_text(strip=True) for a in al if a.get_text(strip=True)])
    pue=li.select_one('a[name="P_cbs"]')
    pub=pue.get('title','').strip() if pue else ''
    dt2=''
    ap=li.select_one('p.search_book_author')
    if ap:
        for sp in ap.select('span'):
            t=sp.get_text(strip=True)
            if re.match(r'/\d{4}',t): dt2=t.strip('/'); break
    return {'book_name':name,'now_price':np_,'original_price':op_,'discount':disc,
            'comment_count':comm,'authors':auth,'publisher':pub,'publish_date':dt2,'category':cname}

# dedup
print('\n去重中...')
with open(CSV,'r',encoding='utf-8-sig') as f:
    reader=csv.DictReader(f); fields=reader.fieldnames; rows=list(reader)
seen=set(); unique=[]
for r in rows:
    k=(r['book_name'].strip(),r['now_price'])
    if k not in seen: seen.add(k); unique.append(r)
with open(CSV,'w',encoding='utf-8-sig',newline='') as f:
    w=csv.DictWriter(f,fieldnames=fields); w.writeheader(); w.writerows(unique)
print(f'去重后: {len(unique)}, 还需{max(0,100000-len(unique))}')

total=0
for cname,cpath,maxp in BATCH:
    if len(unique)+total >= 105000: break
    print(f'\n>> {cname} ({cpath})')
    cat_n=0
    for p in range(1,maxp+1):
        url=f'http://search.dangdang.com/?category_path={cpath}&page_index={p}'
        done=False; last_err=''
        for _ in range(3):
            try:
                r=SESSION.get(url,timeout=20)
                soup=BeautifulSoup(r.text,'html.parser')
                items=soup.select('ul.bigimg > li')
                if not items:
                    if p==1: print(f'  p1:0,跳过'); done=True
                    else: print(f'  p{p}:0,结束'); done=True
                    break
                books=[]
                for li in items:
                    b=parse(li,cname)
                    if b:
                        k=(b['book_name'],b['now_price'])
                        if k not in seen:
                            books.append(b); seen.add(k)
                if books:
                    with open(CSV,'a',encoding='utf-8-sig',newline='') as f:
                        w=csv.DictWriter(f,fieldnames=FIELDS); w.writerows(books)
                    cat_n+=len(books)
                    if p%10==0 or len(books)<50:
                        print(f'  p{p}:+{len(books)}={cat_n}')
                time.sleep(0.3)
                done=True; break
            except Exception as err:
                last_err=str(err); time.sleep(2)
        if not done: print(f'  p{p} FAIL: {last_err}'); break
    print(f'  [{cname}] +{cat_n}')
    total+=cat_n

print(f'\n===== 本轮 +{total} =====')
