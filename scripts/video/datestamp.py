"""오늘 날짜 표시(2026-12-23 발행인 지시: 썸네일·제목에 날짜를 적어 최신 소식임을 알린다). SOXL 올인용(월가 늬우스는 자체 코드).
- 뉴스 편: 제목 맨 앞 'M/D ' + 썸네일 날짜표. 상시용 편(spec.news=false, 또는 SOXL b 편): 썸네일 날짜표만(제목은 오래 검색되게)
- 날짜는 대본 key·date(한국 공개일). 이미 제목 앞에 날짜가 있으면 다시 붙이지 않는다."""
import re
def is_news(S, key='', evergreen_b=False):
    if 'news' in S: return bool(S['news'])
    return not (evergreen_b and (key or S.get('vid', '')).endswith('b'))
def title(S, key, evergreen_b=False):
    t = S['title'].strip(); m = re.match(r'\d{4}-(\d\d)-(\d\d)', key or S.get('date', ''))
    if m and is_news(S, key, evergreen_b) and not re.match(r'\d{1,2}/\d{1,2}\b', t): t = f'{int(m[1])}/{int(m[2])} {t}'
    while len(t) > 100 and ' #' in t:                      # 100자를 넘으면 #shorts 는 두고 그 앞 해시태그부터 뺀다
        w = t.split(' '); h = [i for i, x in enumerate(w) if x.startswith('#') and x != '#shorts']
        if not h: break
        w.pop(h[-1]); t = ' '.join(w)
    return t[:100]
def pill(d, S, label, font, bg, fg, W=1080, y=235, size=66, maxw=900):
    """썸네일 위쪽 가운데 날짜표: '12월 24일' 굵게 + 짧은 말"""
    from PIL import ImageFont
    _, mm, dd = S['date'].split('-'); t = f'{int(mm)}월 {int(dd)}일 {label}'.strip(); f = ImageFont.truetype(font, size)
    while d.textlength(t, font=f) > maxw - 90: size -= 2; f = ImageFont.truetype(font, size)
    w = d.textlength(t, font=f) + 90; h = size + 50
    d.rounded_rectangle((W / 2 - w / 2, y - h / 2, W / 2 + w / 2, y + h / 2), h / 2, fill=bg); d.text((W / 2, y), t, font=f, fill=fg, anchor='mm')
