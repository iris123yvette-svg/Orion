import csv, re, sys
sys.stdout.reconfigure(encoding='utf-8')

INPUT  = 'C:/Users/34390/Desktop/dangdang_books.csv'
OUTPUT = 'C:/Users/34390/Desktop/dangdang_books_clean_v3.csv'

# 已知出版社黑名单（当出现在作者字段时）
PUB_BLACKLIST = [
    '当当自营','当当独家','当当定制','当当专享','天猫','京东','亚马逊',
    '磨铁图书','磨铁','酷威文化','酷威','酷威文','酷威出版',
    '博集天卷','中南博集','博集新媒','白马时光','魅丽文化',
    '文通天下','华文天下','华文出版社','北京日报出版社',
    '凤凰联动','读客','读客图书','果麦','果麦文化','青豆',
    '时代华语','时代华语书局','天助图书','天助','汇智博元',
    '华章图文','华章','文轩','新经典','新星出版社','世纪天华',
    '春凤文艺','春风','北京联合','北京联合出版','浙江文艺'
]
PUB_BLACKLIST_RE = re.compile('|'.join(re.escape(p) for p in PUB_BLACKLIST if len(p)>=2))

def clean_name(s):
    if not s: return ''
    s = re.sub(r'[（\(【\[]((?!.*?(?:版|册|卷|部|集|上中下))[^\)）\]\)]*?当当[^）\)\]】]*)', '', s)
    s = re.sub(r'[【】\[\]（）\(\)《》<>""''""'']+', '', s)
    s = re.sub(r'^(当当定制|当当专享|当当自营)', '', s)
    s = re.sub(r'\s+', ' ', s).strip()
    return s[:120]

def clean_price(s):
    try:
        p = float(s)
        return str(round(p, 2)) if p > 0 else ''
    except:
        return ''

def clean_discount(s):
    try:
        d = float(s)
        return str(round(d, 1)) if d > 0 else ''
    except:
        return ''

def clean_comm(s):
    try: return str(int(s))
    except: return '0'

def clean_date(s):
    if not s: return ''
    m = re.search(r'(20[012]\d)[-/\s年]?(\d{0,2})[-/\s月]?(\d{0,2})', s)
    if m:
        y, mo, d = m.group(1), m.group(2).zfill(2), m.group(3).zfill(2)
        if mo == '00': mo = '01'
        if d == '00': d = '01'
        if mo: return f'{y}-{mo}-{d}' if d != '01' or mo != '01' else f'{y}'
        return y
    return ''

def clean_author(s):
    if not s: return ''
    s = s.strip()
    s = re.sub(r'^(著|作者：?|编著|编写|译者)', '', s).strip()
    s = re.sub(r'^[，,\s]+|[，,\s]+$', '', s)
    # 用黑名单先清理（匹配publisher或子品牌）
    s = PUB_BLACKLIST_RE.sub('', s)
    s = re.sub(r'^[，,\s]+|[，,\s]+$', '', s)
    # 逗号拆开
    parts = [p.strip() for p in re.split(r'[,，、]', s)]
    pub_suffixes = r'(出版社|文化|图书|书局|传媒|工作室|出版|发行|书系|书业|旗舰店)$'
    cleaned = []
    for p in parts:
        if not p or len(p) < 2: continue
        p2 = re.sub(pub_suffixes, '', p)
        if p2 and len(p2) >= 2:
            cleaned.append(p2)
    return ','.join(cleaned)[:100]

FIELDS = ['book_name','now_price','original_price','discount','comment_count','authors','publisher','publish_date','category']

with open(INPUT,'r',encoding='utf-8-sig') as f:
    raw = list(csv.DictReader(f))

print(f'原始: {len(raw)} 条')
before = len(raw)

kept, dropped = [], 0
for r in raw:
    name = clean_name(r['book_name'])
    price = clean_price(r['now_price'])
    if len(name) < 3 or not price:
        dropped += 1; continue
    date_val = clean_date(r['publish_date'])
    # 过滤日期解析失败的垃圾数据（如 ########### ）
    if re.search(r'#{3,}|\(.*\)\d', r['publish_date'] or ''):
        dropped += 1; continue
    if date_val:
        try:
            year = int(date_val[:4])
            if year < 1990: dropped += 1; continue
        except: pass
    if not r['category'].strip():
        dropped += 1; continue

    r['book_name']      = name
    r['now_price']      = price
    r['original_price'] = clean_price(r['original_price'])
    r['discount']        = clean_discount(r['discount'])
    r['comment_count']  = clean_comm(r['comment_count'])
    r['authors']        = clean_author(r['authors'])
    r['publisher']      = r['publisher'].strip()[:80]
    r['publish_date']   = date_val
    r['category']       = r['category'].strip()
    # 过滤作者、出版社、出版日期全部为空的记录
    if not r['authors'] and not r['publisher'] and not r['publish_date']:
        dropped += 1; continue
    kept.append(r)

print(f'清洗后: {len(kept)} 条，丢弃: {dropped} 条 ({(dropped/before)*100:.1f}%)')

# 去重
seen=set(); unique=[]
for r in kept:
    k=(r['book_name'],r['now_price'])
    if k not in seen: seen.add(k); unique.append(r)
print(f'最终去重: {len(unique)} 条')

with open(OUTPUT,'w',encoding='utf-8-sig',newline='') as f:
    w=csv.DictWriter(f,fieldnames=FIELDS); w.writeheader(); w.writerows(unique)
print(f'已写入: {OUTPUT}')

# 验证
print()
print('=== 分类分布 ===')
cats={}
for r in unique: cats[r['category']]=cats.get(r['category'],0)+1
for c,n in sorted(cats.items(),key=lambda x:-x[1]): print(f'  {c}: {n}')

comm0=sum(1 for r in unique if r['comment_count']=='0')
auth0=sum(1 for r in unique if not r['authors'])
print(f'\n空作者: {auth0} ({auth0/len(unique)*100:.1f}%)')
print(f'评论数=0: {comm0} ({comm0/len(unique)*100:.1f}%)')

print()
print('=== 样例（前15条）===')
for i,r in enumerate(unique[:15]):
    print(f'{i+1}. {r["book_name"][:45]} | {r["now_price"]} | {r["discount"]}折 | {r["comment_count"]}评 | {r["authors"][:15]} | {r["publish_date"]} | {r["category"]}')
