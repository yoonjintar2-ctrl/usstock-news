"""오늘(한국 날짜)이 어떤 날인지 → 두 편의 주제와 제목 머리말. 주말·휴일에도 매일 같은 시각에 올리기 위한 표(발행인 2026-12-23)
python3 day.py [YYYY-MM-DD]   ·  kind: normal 간밤 장 있음 | first 쉬는 날 첫날(한 주 결산) | middle 쉬는 날 가운데 | last 오늘 밤 다시 열림(일정) | single 하루만 쉼
휴장·조기 폐장: NYSE 공식 달력(nyse.com/trade/hours-calendars, 2026-12-23 확인). 2028년부터는 다시 채울 것"""
import datetime as dt, sys
OFF = {'2026-12-25': '성탄절', '2027-01-01': '새해 첫날', '2027-01-18': '마틴 루서 킹 데이', '2027-02-15': '워싱턴 탄생일', '2027-03-26': '성금요일', '2027-05-31': '메모리얼 데이',
       '2027-06-18': '준틴스 대체 휴일', '2027-07-05': '독립기념일 대체 휴일', '2027-09-06': '노동절', '2027-11-25': '추수감사절', '2027-12-24': '성탄절 대체 휴일'}
EARLY = {'2026-12-24', '2027-11-26'}
one = dt.timedelta(1)
def opened(d): return d.weekday() < 5 and d.isoformat() not in OFF
def info(day):
    d = dt.date.fromisoformat(day)
    if d.year > 2027: sys.exit('!! 2028년 휴장일이 아직 없음 — NYSE 공식 달력을 보고 OFF·EARLY 를 채울 것')
    us = d - one; last = us
    while not opened(last): last -= one
    tonight = opened(d); r = dict(day=day, last_session=last.isoformat(), tonight=tonight, early=last.isoformat() in EARLY, holiday=OFF.get(us.isoformat()))
    if opened(us): return dict(r, kind='normal', a=('오늘 월가', '간밤 이슈 3'), b=('월가 1위', '아침 1위 이슈 하나를 깊게'))
    first = opened(us - one)
    if first and tonight: return dict(r, kind='single', a=('휴장 다음 날 월가', '쉬는 동안 나온 소식 + 오늘 밤 볼 것 3'), b=('오늘 밤 월가', '오늘 밤 가장 큰 변수 하나'))
    if first: return dict(r, kind='first', a=('이번 주 월가 결산', '한 주 동안 주가를 가장 많이 움직인 이슈 3'), b=('이번 주 1위', '한 주 1위 이슈를 깊게 + 다음 주로 이어질 점'))
    if tonight: return dict(r, kind='last', a=('이번 주 월가 일정', '이번 주에 볼 일정·발언 3(영향이 클 순서, 한국 시각)'), b=('오늘 밤 월가', '오늘 밤 다시 여는 장의 첫 변수 + 쉬는 동안 나온 새 소식'))
    return dict(r, kind='middle', a=('휴일 월가', '쉬는 동안 새로 나온 소식·거물 발언 3'), b=('다음 주 월가' if d.weekday() > 4 else '이번 주 월가', '다음에 올 가장 큰 일정 하나 미리 보기'))
if __name__ == '__main__':
    r = info(sys.argv[1] if len(sys.argv) > 1 else dt.datetime.now(dt.timezone(dt.timedelta(hours=9))).date().isoformat())
    print(r['day'], r['kind'], '· 마지막 거래일', r['last_session'], '(조기 폐장)' if r['early'] else '', r['holiday'] or '', '· 오늘 밤 장', '있음' if r['tonight'] else '없음')
    for k in 'ab': print(f"  {k}: 제목 머리말 '{r[k][0]}' — {r[k][1]}")
