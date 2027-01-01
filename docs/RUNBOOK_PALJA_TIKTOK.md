# 소곤수첩 틱톡 매일 한 편 (2027-01-01 발행인 지시 · Claude in Chrome)
계정: **@sogon_note (이름 소곤수첩)** · 크롬 프로필 동건(yoonjintar4) · deviceId `b8d42725-e716-46b5-b5d8-2e343f1c22f3`. 짝은 docs/TIKTOK_ACCOUNTS.md.
1/1 밤에 첫 편(시어머니 안마기)을 이 순서로 올려 공개 '모두'까지 확인했다.

1. 저장소 pull → `python3 scripts/video/palja/tt_prep.py`. '끝낸다'가 나오면 크롬을 열지 말고 한 줄 보고. 결과는 `/home/claude/ttp/job.json`(key, bytes, chunks, caption, tags). ffmpeg 가 없으면 먼저 설치.
2. chrome-browser 스킬을 읽고 도구를 한 번에 불러온다. list_connected_browsers 에 위 deviceId 가 있으면 select_browser 로 고른다(발행인이 이 프로필을 소곤수첩용으로 정함). **없으면 다른 크롬으로 대신하지 말고** '동건 크롬이 꺼져 있어 틱톡은 못 올림'이라고 보고하고 끝낸다.
3. https://www.tiktok.com/tiktokstudio 첫 화면의 계정이 **sogon_note** 인지 본다. 다르면 아무것도 하지 않고 멈춘다. 로그인 화면·본인 확인이 나오면 손대지 않고 보고한다.
4. /tiktokstudio/content 에서 같은 제목이 이미 있으면 `tt_prep.py done KEY` 기록만 하고 끝낸다.
5. 그다음은 docs/RUNBOOK_TIKTOK.md 의 5~11번(조각 업로드, 설명·해시태그, AI 생성 콘텐츠 켜기, 검사 두 개 통과, 게시 한 번, 확인)과 같다. 다른 점:
   - **커버는 꼭 바꾼다:** 첫 장면은 그림이 나오기 전이라 비어 보인다. '커버 편집' → 아래 줄의 칸을 오른쪽으로 15px 끌어 1~2초 지점 → '저장'.
   - 해시태그는 사람들이 많이 쓰는 것으로(추천 목록 첫 줄의 게시물 수 확인) 3개.
   - '예약'을 누르면 저장 허용 동의 창이 뜬다 → 누르지 않고 '지금'으로 올린다.
   - 기록은 `python3 scripts/video/palja/tt_prep.py done KEY` → video/palja/tiktok.json commit·push.
   - AI 표시를 누르면 안내 창이 뜬다 → '켜기'.
   - 게시 직후 '나만'·'콘텐츠 검토 중'은 정상. 2~3분 뒤 '모두'로 바뀐다. 10분 뒤에도 그대로면 다시 올리지 말고 그대로 보고한다.
6. 하루 한 편. 지우기·고치기·다시 올리기·댓글·메시지·프로필 변경은 하지 않는다. 화면 위의 약관 변경 안내 '확인'은 누르지 않는다(발행인 몫).
- 1/1 밤: 안마기·손주·새해 꿈·코골이·띠 다섯 편을 올렸다(발행인: "유튜브에서 인기 좋았던 영상들은 틱톡에도"). 띠 편은 '내년이 양띠 해'라는 말이 지났다고 알렸고, 발행인이 "고치지 말고 올려"라고 해 그대로 올렸다.
