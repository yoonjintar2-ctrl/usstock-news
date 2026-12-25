"""자막 표기 변환 (12/13 발행인: 내레이션은 한글로 읽어도 자막은 숫자·영문으로)
 '육 점 육 퍼센트' → '6.6%', '이천이십칠 년' → '2027년', '삼천칠백만 달러' → '3,700만 달러', '네 곳' → '4곳',
 '오후 여섯 시' → '오후 6시', '삼분의 이' → '3분의 2', '에이치비엠' → 'HBM'. 타이밍은 원래 내레이션 기준 그대로."""
import re
D = dict(zip('영공일이삼사오육칠팔구', [0, 0, 1, 2, 3, 4, 5, 6, 7, 8, 9]))
NUM = '[일이삼사오육칠팔구십백천만억조]+'
def small(s):                      # 0~9999
    v = 0; cur = 0
    for ch in s:
        if ch in D: cur = D[ch]
        elif ch in '십백천':
            v += (cur or 1) * {'십': 10, '백': 100, '천': 1000}[ch]; cur = 0
        else: return None
    return v + cur
def sino(s):
    """'삼천칠백만' → (3700만 형태 문자열, 값)"""
    out = []; rest = s
    for unit in '조억만':
        if unit in rest:
            a, rest = rest.split(unit, 1); n = small(a) if a else 1
            if n is None: return None
            out.append(f'{n:,}{unit}')
    if rest:
        n = small(rest)
        if n is None: return None
        out.append(f'{n:,}' if not out else str(n))
    return ' '.join(out) if len(out) > 1 and not s.endswith(('만', '억', '조')) else ''.join(out)
NAT = {'한': 1, '두': 2, '세': 3, '네': 4, '다섯': 5, '여섯': 6, '일곱': 7, '여덟': 8, '아홉': 9, '열': 10, '열한': 11, '열두': 12, '열세': 13,
       '열네': 14, '열다섯': 15, '열여섯': 16, '열일곱': 17, '열여덟': 18, '열아홉': 19, '스무': 20, '스물': 20, '스물한': 21, '스물두': 22, '스물세': 23, '스물네': 24, '서른': 30}
NATR = '|'.join(sorted(NAT, key=len, reverse=True))
LET = dict(zip(['에이', '비', '씨', '디', '이', '에프', '지', '에이치', '아이', '제이', '케이', '엘', '엠', '엔', '오', '피', '큐', '알', '에스', '티', '유', '브이', '더블유', '엑스', '와이'], 'ABCDEFGHIJKLMNOPQRSTUVWXY'))
WORDS = {'에스앤피': 'S&P', '에이아이': 'AI', '이티에프': 'ETF', '에스에스디': 'SSD', '에이치비엠': 'HBM', '지피유': 'GPU', '씨이오': 'CEO', '씨에프오': 'CFO',
         '아이피오': 'IPO', '이피에스': 'EPS', '피씨': 'PC', '디디알': 'DDR', '큐엘씨': 'QLC', '티엘씨': 'TLC', '에스케이': 'SK', '와이엠티씨': 'YMTC', '씨엑스엠티': 'CXMT',
         '티에스엠씨': 'TSMC', '에이엠디': 'AMD', '에이에스엠엘': 'ASML', '엔에이에스디에이큐': 'NASDAQ', '피씨이': 'PCE', '씨피아이': 'CPI', '에스케이하이닉스': 'SK하이닉스', '오픈에이아이': '오픈AI'}
JOSA = r'(?:은|는|이|가|을|를|의|도|에|와|과|로|으로|만|까지|부터|에서|이랑|랑|처럼|보다|이에요|예요|이죠|죠|요|나|이나|씩|쯤|째)?'
def letters(w):                    # 'HBM' 처럼 알파벳 이름만으로 이뤄진 말(3글자 이상)
    i = 0; out = ''
    while i < len(w):
        for L in sorted(LET, key=len, reverse=True):
            if w.startswith(L, i): out += LET[L]; i += len(L); break
        else: return None
    return out if len(out) >= 3 else None
def disp(t):
    for k, v in sorted(WORDS.items(), key=lambda kv: -len(kv[0])): t = re.sub(rf'(?<![가-힣]){k}(?={JOSA}(?![가-힣]))', v, t)
    # 소수: 육 점 육 / 칠 점 삼오
    t = re.sub(rf'(?<![가-힣])({NUM}|영|공) ?점 ?([영공일이삼사오육칠팔구]+)',
               lambda m: ('0' if m.group(1) in '영공' else (sino(m.group(1)) or '').replace(',', '')) + '.' + ''.join(str(D[c]) for c in m.group(2)) if (m.group(1) in '영공' or sino(m.group(1))) else m.group(0), t)
    t = re.sub(rf'(?<![가-힣])({NUM})분의 ({NUM})', lambda m: f"{sino(m.group(1)) or m.group(1)}분의 {sino(m.group(2)) or m.group(2)}", t)
    UNIT = r'(퍼센트포인트|퍼센트|기가바이트|테라바이트|기가|테라|달러|원|년|월|일|분기|배|포인트|나노|주년|개월|위|조|억|만|명)'
    def num_unit(m):
        n, u = m.group(1), m.group(3)
        if n in ('이', '일', '오', '사', '구') and u in ('일', '위', '명', '월'): return m.group(0)   # '이 일', '사 위' 같은 낱말 오인 방지
        v = sino(n)
        if v is None: return m.group(0)
        # 12/26: '삼백삼십일 대 영'이 '330일'로 — '…십일'(32 이상)은 날짜가 아니고 기간 말(동안·만에·째…)도 없으면 '일'을 수의 끝자리로
        if u == '일' and not m.group(2) and n.endswith('십') and int(v.replace(',', '')) > 31 \
           and not re.match(r'\s*(동안|만에|만|째|간|이|을|은|의|에|이나|정도|뒤|후|전)', m.string[m.end():]): return m.group(0)
        if u == '년': v = v.replace(',', '')
        u = {'퍼센트': '%', '퍼센트포인트': '%p'}.get(u, u)
        return v + u
    t = re.sub(rf'(?<![가-힣\d])({NUM})( ?)' + UNIT, num_unit, t)
    t = re.sub(r'(\d[\d.]*) ?퍼센트포인트', r'\1%p', t); t = re.sub(r'(\d[\d.]*) ?퍼센트', r'\1%', t)
    # 홀로 선 여러 글자 한자어 수(십·백·천·만 포함): 사십사, 삼십오 / 이천이십팔 회계연도
    def bare(m):
        n = m.group(1); v = sino(n)
        if v is None or not re.search('[십백천만억조]', n) or len(n) < 2: return m.group(0)
        if re.fullmatch(r'\d{1},\d{3}', v) and 1900 <= int(v.replace(',', '')) <= 2100: v = v.replace(',', '')
        return v + m.group(2)
    t = re.sub(rf'(?<![가-힣\d])({NUM}?)({JOSA})(?![가-힣])', bare, t)
    t = re.sub(r'(?<![가-힣])(십일|십이|일|이|삼|사|오|유|칠|팔|구|시)월(?=\s|[,.]|$| 말| 초| 중순| 이후| 이전)', lambda m: str({'유': 6, '시': 10, '십일': 11, '십이': 12}.get(m.group(1)) or D[m.group(1)]) + '월', t)
    # 고유어 수 + 단위: 네 곳 → 4곳, 오후 여섯 시 → 오후 6시 (한 번·한 가지처럼 1은 말 그대로)
    def nat(m):
        n, u = m.group(1), m.group(2)
        if NAT[n] == 1 and u not in ('시', '시간'): return m.group(0)
        return f'{NAT[n]}{u}'
    t = re.sub(rf'(?<![가-힣])({NATR}) ?(곳|군데|개|명|가지|시간|시|개월|달|번째|차례|해|주|배|대)(?={JOSA}(?![가-힣]))', nat, t)
    t = re.sub(rf'S&P ({NUM}?)(?={JOSA}(?![가-힣]))', lambda m: 'S&P ' + (sino(m.group(1)) or m.group(1)).replace(',', ''), t)
    t = re.sub(r'(\d[\d.,]*) (달러|원|배)', r'\1\2', t)                 # 91.88 달러 → 91.88달러
    t = re.sub(r'(\d[\d,]*(?:만|억|조))(달러|원)', r'\1 \2', t)          # 3,700만달러 → 3,700만 달러
    # 남은 알파벳 이름 낱말(3글자 이상): 에이엠디 → AMD
    def lw(m):
        w, j = m.group(1), m.group(2); L = letters(w)
        return (L + j) if L else m.group(0)
    t = re.sub(rf'(?<![가-힣])([가-힣]+?)({JOSA})(?![가-힣])', lw, t)
    return t
if __name__ == '__main__':
    for s in ['같은 메모리인데, 마이크론은 육 점 육 퍼센트 뛰고 샌디스크는 제자리였어요.', '이천이십칠 년부터 낸드값이 꺾일 수도', '물량 삼분의 이를 장기 계약으로',
              '새 공장 네 곳을 짓는다고요', '오늘 밤 오후 여섯 시 반에 발표', '삼천칠백만 달러, 약 오백억 원', '에이치비엠은 디램을 쌓은 거예요', '이 갈림, 잠깐일까 오래갈까',
              '구십일 점 팔팔 달러까지', '한 번 더', '스물세 시간 뒤', '이티에프가 십오 점 구 퍼센트', '이 주 동안', '사 분기 실적', '에스앤피 오백은 일 점 이 퍼센트']:
        print(s, '→', disp(s))
