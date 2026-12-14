#!/usr/bin/env python3
# 2026-12-15 네이버 로그인 차단 D-day~D-2 카드 추가 (원격 브라우저 로그인 불가 건)
# 규칙: 개인정보(이름/전화/메일/주소)는 카드에 넣지 않는다. 인스타 ID만 허용.
import json, io, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
HTML = ROOT / 'index.html'

def esc(s):
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')

def card(c):
    dl = c['deadline']
    diff = c.get('dnum')  # 'D-DAY' / 'D-1' / 'D-2'
    colcls = 'dday-today' if diff == 'D-DAY' else 'dday-soon'
    tags = ''.join(f'<span class="tag">{esc(t)}</span>' for t in c['tags'])
    steps = '\n'.join(f'          <li>{s}</li>' for s in c['steps'])
    out = []
    out.append(f'    <!-- {c["comment"]} -->')
    out.append(f'    <article class="ev-card" data-id="{c["id"]}" data-deadline="{dl}" data-key="done_{c["id"]}" data-group="today">')
    out.append('      <div class="ev-summary" onclick="toggleCard(\'%s\')">' % c['id'])
    out.append(f'        <div class="dday-col {colcls}"><div class="d-num">{diff}</div><div class="d-date">{c["date"]}</div></div>')
    out.append('        <div class="ev-main">')
    out.append(f'          <div class="ev-tags">{tags}</div>')
    out.append(f'          <h2 class="ev-title">{esc(c["title"])}</h2>')
    out.append(f'          <div class="ev-prize-row"><span>{esc(c["prize"])}</span><span class="ev-winners">· {esc(c["winners"])}</span></div>')
    out.append('        </div>')
    out.append('        <div class="ev-right">')
    out.append(f'          <button class="chk-btn" onclick="toggleDone(\'{c["id"]}\', event)">완료</button>')
    out.append(f'          <button class="dup-btn" onclick="toggleDup(\'{c["id"]}\', event)">중복확인</button>')
    out.append('          <span class="chev">접기 ▲</span>')
    out.append('        </div>')
    out.append('      </div>')
    out.append('      <div class="ev-body">')
    out.append('        <div class="sec-title">응모 방법</div>')
    out.append('        <ol class="steps">')
    out.append(steps)
    out.append('        </ol>')
    if c.get('answer'):
        out.append('        <div class="answer-banner">')
        out.append(f'          <span>🔑 정답: {c["answer"]}</span>')
        out.append('        </div>')
    for cp in c.get('copies', []):
        out.append('        <div class="copy-box">')
        out.append('          <div class="copy-head">')
        out.append(f'            <span class="copy-lbl">{esc(cp[0])}</span>')
        out.append('            <button type="button" class="copy-btn" onclick="copyBox(this)">📋 전체 복사</button>')
        out.append('          </div>')
        out.append(f'          <div class="copy-txt">{esc(cp[1])}</div>')
        out.append('        </div>')
    if c.get('links'):
        out.append('        <div class="link-row">')
        for l in c['links']:
            cls = 'btn-primary' if l[2] else 'btn-sub'
            out.append(f'          <a class="{cls}" href="{l[1]}">{esc(l[0])}</a>')
        out.append('        </div>')
    if c.get('note'):
        out.append(f'        <p class="login-note">{c["note"]}</p>')
    out.append('      </div>')
    out.append('    </article>')
    out.append('')
    return '\n'.join(out)

Y = 'https://m.youtube.com'
IG = 'https://www.instagram.com'
NF = 'https://form.naver.com/response/'

CARDS = [
 dict(id='yangcheon', deadline='2026-12-15', dnum='D-DAY', date='12/15',
      comment='2026-12-15 양천구 SNS 채널 만족도 조사',
      tags=['신세계 1만', '네이버로그인', '캡처 3장', '자동응모금지'],
      title='양천구 SNS 채널 만족도 조사',
      prize='신세계 상품권 1만원권(모바일)', winners='100명 · 발표 12/18',
      steps=['양천구 공식 SNS 7개 중 <b>3개 이상 팔로우·구독</b> 후 화면 <b>각각 캡처(3장)</b>',
             '네이버폼 열기 → 연령대·알게 된 경로·팔로우한 채널·이용 빈도·만족도·관심 분야 응답 (약 10분)',
             '개선점 한 줄 작성 → 이름·거주지 동·휴대전화 입력',
             '캡처 3장 첨부 → 개인정보 동의(수집·제3자) 후 제출'],
      copies=[('개선점 예시', '구정 소식이 카드뉴스로 정리돼 보기 편합니다. 행사 일정과 신청 안내를 한 장으로 모아 주시면 더 자주 찾아보게 될 것 같습니다.')],
      links=[('네이버폼 열기 ↗', NF + 'KEiEMlDVCys', True), ('양천구 블로그 공지', 'https://m.blog.naver.com/yangcheon2016/224493216476', False)],
      note='⚠️ 주최 측이 <b>자동 응모 금지</b>를 명시한 이벤트예요. 폰에서 직접 눌러 참여해 주세요. 팔로우는 당첨 발표까지 유지해야 합니다.'),
 dict(id='busanbukgu', deadline='2026-12-15', dnum='D-DAY', date='12/15',
      comment='2026-12-15 부산 북구 희망북구 독자 만족도',
      tags=['5천×200명', '네이버로그인', '설문만'],
      title='구정소식지 희망북구 독자 만족도 조사',
      prize='모바일 기프티콘 5,000원', winners='200명',
      steps=['네이버폼 열기(로그인 필요)',
             '연령대 → 희망북구를 접하는 경로 → 읽는 빈도 선택',
             '전반 만족도·관심 분야·더 다뤘으면 하는 내용·읽기 편의성·개선점·원하는 이용 방법 응답 (약 5분)',
             '좋았던 점·불편했던 점·제안 작성 → 이름·휴대전화 입력 후 제출'],
      copies=[('제안 문구 예시', '구정 소식지를 카톡 알림으로도 받아볼 수 있으면 좋겠습니다. 청년·육아 지원 소식을 따로 모아 주시면 필요한 정보를 놓치지 않을 것 같습니다.')],
      links=[('네이버폼 열기 ↗', NF + '1tZa592W8al', True), ('북구 블로그 공지', 'https://m.blog.naver.com/bsbukgusns/224492143735', False)],
      note='🔐 네이버 로그인 필요 · 열린 주소가 form.naver.com인지 확인'),
 dict(id='nfmperu', deadline='2026-12-15', dnum='D-DAY', date='12/15',
      comment='2026-12-15 국립민속박물관 민밖로그 페루편',
      tags=['투썸 1만', '유튜브', '캡처 2장'],
      title='국립민속박물관 민밖로그 외전 페루 편 시청 이벤트',
      prize='투썸플레이스 1만원 모바일 기프티콘', winners='50명',
      steps=['국립민속박물관 유튜브 <b>구독</b> (구독중 화면 캡처)',
             '아래 대상 영상 보고 <b>좋아요 + 감상평 댓글</b> 후 내 댓글 화면 캡처',
             '네이버폼 열기 → 이름·휴대전화·유튜브 닉네임(<b>@gomster77</b>) 입력',
             '구독 캡처 + 좋아요·댓글 캡처 첨부 → 동의 후 제출'],
      copies=[('감상평 댓글 문구', '페루의 일상을 이렇게 가까이 볼 수 있어서 좋았습니다. 낯선 문화를 물건과 사람 이야기로 풀어 주셔서 끝까지 재미있게 봤습니다. 국립민속박물관 콘텐츠 늘 잘 보고 있습니다!')],
      links=[('대상 영상 (페루편)', Y + '/watch?v=3HuLYPIlsx8', False), ('네이버폼 열기 ↗', NF + 'Hv8xet0ca3Q', True)],
      note='🔐 네이버 로그인 필요 · 댓글은 폰 유튜브 앱에서 달면 캡처가 가장 쉬워요'),
 dict(id='nfmsheep', deadline='2026-12-15', dnum='D-DAY', date='12/15',
      comment='2026-12-15 국립민속박물관 함께해, 양! 비하인드',
      tags=['투썸 1만', '유튜브', '캡처 2장'],
      title='함께해, 양! 특별전시 비하인드 영상 시청 이벤트',
      prize='투썸플레이스 1만원 모바일 기프티콘', winners='50명',
      steps=['국립민속박물관 유튜브 <b>구독중</b> 화면 캡처',
             '아래 비하인드 영상 <b>좋아요 + 감상평 댓글</b> → 내 댓글 캡처',
             '네이버폼 열기 → 이름·휴대전화·유튜브 닉네임(@gomster77)',
             '캡처 2장 첨부 → 동의 후 제출'],
      copies=[('감상평 댓글 문구', '전시 준비 과정을 이렇게 자세히 보여 주시니 작품을 더 가까이 느낄 수 있었습니다. 아이와 함께 전시에 가 보고 싶어졌어요. 재미있는 비하인드 영상 감사합니다!')],
      links=[('대상 영상 (함께해, 양!)', Y + '/watch?v=Y1zwwFMylsE', False), ('네이버폼 열기 ↗', NF + '4yxhPs9dE4j', True)],
      note='🔐 네이버 로그인 필요'),
 dict(id='goesan-income', deadline='2026-12-15', dnum='D-DAY', date='12/15',
      comment='2026-12-15 괴산군 농어촌 기본소득 축하댓글',
      tags=['기프티콘 100명', '인스타/블로그', '캡처 1장'],
      title='괴산군 농어촌 기본소득 시범사업 최종선정 기념 축하댓글',
      prize='모바일 기프티콘', winners='100명',
      steps=['괴산군 인스타·페이스북·블로그 이벤트 게시글에 <b>축하 댓글</b> 작성 후 캡처',
             '네이버폼 열기 → 참여한 SNS 채널 선택 + 계정명(@gomster77) 입력',
             '댓글 캡처 첨부 → 이름·휴대전화 입력 → 동의 후 제출'],
      copies=[('축하 댓글 문구', '농어촌 기본소득 시범사업 최종 선정을 진심으로 축하합니다! 지역 농민과 주민에게 실제 도움이 되는 좋은 사례가 되길 바랍니다. 괴산군 응원합니다.')],
      links=[('네이버폼 열기 ↗', NF + 'zo4nDfCgFD', True), ('괴산군 공지(게시글 링크)', 'https://m.blog.naver.com/goesan-gun/224509471270', False)],
      note='🔐 네이버 로그인 필요'),
 dict(id='goheung', deadline='2026-12-15', dnum='D-DAY', date='12/15',
      comment='2026-12-15 고흥군 딱 멈춰! 순간 포착',
      tags=['컴포즈 85명', '인스타 릴스', '캡처 2장'],
      title='딱 멈춰! 고흥 순간 포착 이벤트',
      prize='컴포즈커피 고구마라떼 45명 · 아메리카노 40명', winners='총 85명 · 발표 12/16',
      steps=['고흥군 인스타그램(또는 페이스북)의 이벤트 <b>릴스</b> 시청',
             '우주선 기차(또는 우주발사체)가 아웃라인에 맞는 순간 <b>화면 캡처</b>',
             '게시물 <b>좋아요 + 축하 메시지 댓글</b> → 내 댓글 캡처',
             '네이버폼 열기 → 캡처 2장 첨부 + 이름·계정 아이디·휴대전화 → 제출'],
      copies=[('축하 댓글 문구', '고흥에서 우주산업의 꿈이 이뤄지길 응원합니다! 릴스 영상 재미있게 잘 봤어요. 우주선 기차 순간도 멋지네요 🚀')],
      links=[('네이버폼 열기 ↗', NF + 'HeVie44l0ll', True), ('고흥군 공지(릴스 링크)', 'https://m.blog.naver.com/goheung-gun/224510128764', False)],
      note='🔐 네이버 로그인 필요 · 발표가 내일(12/16)이니 오늘 밤 안에 제출'),
 dict(id='gongzindan', deadline='2026-12-15', dnum='D-DAY', date='12/15',
      comment='2026-12-15 전통공연예술진흥재단 국악 PLAY',
      tags=['케이크·치킨 34명', '유튜브', '캡처 1장'],
      title='국악 PLAY 댓글 이벤트 (공진단)',
      prize='스초생 케이크 1명 · 치킨+콜라 3명 · 케이크+커피 30명', winners='총 34명 · 발표 12/17',
      steps=['공진단 유튜브 채널 <b>구독</b> → 구독 화면 캡처',
             '국악 PLAY 캠페인 영상에 <b>최애 국악곡 추천 댓글</b> 작성',
             '네이버폼 열기 → 구독 캡처 첨부 + 댓글 닉네임(@gomster77) + 휴대전화 → 제출'],
      copies=[('최애 국악곡 추천 문구', '저는 판소리 <춘향가> 중 \'사랑가\'를 가장 좋아합니다. 장단이 살아 있어서 들을 때마다 어깨가 들썩여요. 국악 PLAY 영상 덕분에 다른 곡도 찾아 듣게 되었습니다!')],
      links=[('네이버폼 열기 ↗', NF + 'przC7xdG9t', True), ('공진단 공지(영상 링크)', 'https://m.blog.naver.com/gongzindan/224509915949', False)],
      note='🔐 네이버 로그인 필요 · 두 영상 모두 참여하면 확률 UP'),
 dict(id='cbfez', deadline='2026-12-15', dnum='D-DAY', date='12/15',
      comment='2026-12-15 충북경제자유구역청 사다리타기',
      tags=['네페이 1만 20명', 'SNS 팔로우', '캡처 1장'],
      title='충북경제자유구역청 사다리타기 이벤트',
      prize='네이버페이 포인트 1만원', winners='20명',
      steps=['충북경제자유구역청 SNS <b>팔로우</b> → 화면 캡처',
             '네이버폼 열기 → 권역이 아닌 곳 1개 선택 + 팔로우 캡처 첨부',
             '이름·휴대전화 입력 → 동의 후 제출',
             '이벤트 게시글에 <b>참여완료 댓글</b>도 남기기'],
      copies=[('참여완료 댓글', '사다리타기 이벤트 참여 완료했습니다. 충북경제자유구역의 발전을 응원합니다!')],
      links=[('네이버폼 열기 ↗', NF + 'ICsyxUqoH0w', True), ('충북경자청 공지', 'https://m.blog.naver.com/cbfez/224509902925', False)],
      note='🔐 네이버 로그인 필요'),
 dict(id='hwaseong', deadline='2026-12-15', dnum='D-DAY', date='12/15',
      comment='2026-12-15 화성특례시 새해 소원',
      tags=['코리요 담요 27명', '카톡+SNS', '캡처 3장'],
      title='2027 화성특례시 새해 소원 이벤트',
      prize='코리요 담요', winners='27명',
      steps=['이벤트 게시물 댓글에 <b>2027년 화성특례시에서 이룰 소원</b> 작성 → 캡처',
             '화성특례시 <b>카카오톡 채널 친구 추가</b> + 공식 SNS 1개 이상 팔로우 → 각각 캡처',
             '네이버폼 열기 → 이름·휴대전화·참여 아이디 입력 + 캡처 3장 첨부 → 제출'],
      copies=[('소원 댓글 문구', '2027년에는 화성특례시 아이 키우기 좋은 도시로 더 유명해지길 바랍니다. 아이들과 안전하게 뛰어놀 수 있는 공원과 실내 놀이 공간이 더 많아지면 좋겠어요!')],
      links=[('네이버폼 열기 ↗', NF + '9h2a8PqpzFN', True), ('화성시 공지', 'https://m.blog.naver.com/hsview/224509499328', False)],
      note='🔐 네이버 로그인 필요 · 카톡 채널 친구 추가까지 3장 캡처 필요'),
 dict(id='jeonju', deadline='2026-12-15', dnum='D-DAY', date='12/15',
      comment='2026-12-15 전주시 12월 이벤트',
      tags=['빽다방 10명', '블로그 이웃', '캡처 2장'],
      title='전주시 12월 이벤트 · 2026 가장 기억에 남는 순간은?',
      prize='빽다방 토피넛라떼(HOT)', winners='10명',
      steps=['네이버 로그인 후 전주시 블로그 <b>이웃 추가</b> → 이웃 화면 캡처',
             '이벤트 글에 <b>2026년 가장 기억에 남는 순간</b> 댓글 → 댓글 캡처',
             '네이버폼 열기 → 캡처 2장 첨부 + 이름·휴대전화 → 제출'],
      copies=[('댓글 문구', '2026년 가장 기억에 남는 순간은 둘째 아이가 처음 걸음마를 뗀 날입니다. 아이와 함께 전주에 가서 한옥마을 골목을 걸어 보고 싶어요!')],
      links=[('네이버폼 열기 ↗', NF + 'EMkAgc4Kx7i', True), ('전주시 공지', 'https://m.blog.naver.com/jeonju_city/224506954056', False)],
      note='🔐 네이버 로그인 + 블로그 이웃 추가 필요'),
 dict(id='gnfeel', deadline='2026-12-15', dnum='D-DAY', date='12/15',
      comment='2026-12-15 나만의 경남픽',
      tags=['투썸 라떼 30명', '블로그 이웃', '캡처 1장'],
      title='나만의 경남픽 추천 이벤트 (경상남도)',
      prize='투썸플레이스 따뜻한 카페라떼', winners='30명',
      steps=['경상남도 블로그 <b>이웃 추가</b> → 캡처',
             '네이버폼 열기 → 이웃 캡처 첨부',
             '2027년에 소개하고 싶은 경남 픽 작성(지역명 / 추천 월 / 나만의 픽)',
             '이름·휴대전화 → 동의 후 제출 → 블로그 이벤트 글에 참여완료 댓글'],
      copies=[('경남픽 예시', '지역명: 거제 / 추천 월: 5월 / 나만의 경남 픽: 거제 바람의 언덕 — 5월에 걸으면 바다와 초록이 함께 보여서 가족 나들이로 좋았습니다.')],
      links=[('네이버폼 열기 ↗', NF + 'FXCZtPIGDiN', True), ('경남 공지', 'https://m.blog.naver.com/gnfeel/224509899621', False)],
      note='🔐 네이버 로그인 + 블로그 이웃 추가 필요'),
 dict(id='korfish', deadline='2026-12-15', dnum='D-DAY', date='12/15',
      comment='2026-12-15 한국수산회 이달의 수산물 초성퀴즈',
      tags=['다이소 1만 10명', '블로그 댓글', '퀴즈'],
      title='12월 이달의 수산물 초성 퀴즈 이벤트 (한국수산회)',
      prize='다이소 모바일 금액권 1만원', winners='10명',
      steps=['어식백세 블로그 이벤트 글에서 <b>초성 퀴즈 확인</b> → 공개 댓글로 정답 작성',
             '네이버폼 열기 → 정답 + 네이버 아이디 + 블로그 별명 + 이름·휴대전화 입력 → 제출'],
      answer='게시물의 초성 확인 후 입력 (추측 입력 금지)',
      links=[('네이버폼 열기 ↗', NF + '1LJxIad1bNR', True), ('어식백세 공지(퀴즈)', 'https://m.blog.naver.com/korfish01/224494889731', False)],
      note='🔐 블로그 댓글에 네이버 로그인 필요'),
 dict(id='cbcouncil', deadline='2026-12-16', dnum='D-1', date='12/16',
      comment='2026-12-16 충청북도의회 연말 우체통',
      tags=['커피 50명', 'SNS 팔로우', '캡처 2장'],
      title='고마움을 전하는 연말 우체통 이벤트 (충청북도의회)',
      prize='커피 쿠폰', winners='50명',
      steps=['충청북도의회 공식 SNS <b>팔로우</b> → 캡처',
             '이벤트 게시물 <b>좋아요 + 감사 메시지 댓글</b> → 내 댓글 캡처',
             '네이버폼 열기 → 참여 경로·팔로우 채널 입력 + 캡처 2장 첨부',
             '이름·휴대전화 → 동의(수집·제3자) 후 제출'],
      copies=[('감사 메시지 문구', '한 해 동안 도민의 목소리를 귀담아 들어 주셔서 감사합니다. 내년에도 생활에 와닿는 조례와 정책으로 만나 뵙길 기대하겠습니다. 새해 복 많이 받으세요!')],
      links=[('네이버폼 열기 ↗', NF + '22k6TgGYdoI', True), ('도의회 공지', 'https://m.blog.naver.com/cbcouncil/224510132654', False)],
      note='🔐 네이버 로그인 필요'),
 dict(id='dje', deadline='2026-12-16', dnum='D-1', date='12/16',
      comment='2026-12-16 대전교육 홍보영상 댓글',
      tags=['공차 20명', 'SNS 팔로우', '캡처 2장'],
      title='대전교육 홍보영상 댓글달기 이벤트',
      prize='공차 블랙 밀크티+펄 L', winners='20명',
      steps=['대전교육청 SNS <b>팔로우(구독)</b> → 캡처',
             '홍보영상 시청 후 <b>응원 댓글</b> → 내 댓글 캡처',
             '네이버폼 열기 → SNS 아이디·휴대전화 입력 + 캡처 2장 첨부 → 동의 후 제출'],
      copies=[('응원 댓글 문구', '대전교육의 다양한 소식을 영상으로 만나니 이해가 쉬웠습니다. 아이를 키우는 입장에서 학교 생활 안내가 더 자주 올라오면 좋겠어요. 힘써 주셔서 감사합니다!')],
      links=[('네이버폼 열기 ↗', NF + '6TpymO1BQ4Y', True), ('대전교육 공지', 'https://m.blog.naver.com/djenews/224510932371', False)],
      note='🔐 네이버 로그인 필요'),
 dict(id='djseogu', deadline='2026-12-16', dnum='D-1', date='12/16',
      comment='2026-12-16 대전 서구 새해소원',
      tags=['빽다방 35명', '유튜브 구독', '캡처 1장'],
      title='대전 서구 2027 새해소원 댓글 이벤트',
      prize='빽다방 카페라떼', winners='35명',
      steps=['대전서구 유튜브 채널 <b>구독</b>',
             '대전 서구 SNS 이벤트 게시글에 <b>새해소원 댓글</b> → 캡처',
             '네이버폼 열기 → 이름·SNS 계정(@gomster77)·휴대전화 + 캡처 첨부 → 동의 후 제출'],
      copies=[('새해소원 댓글 문구', '2027년에는 대전 서구의 가족 친화 시설이 더 늘어나길 바랍니다. 아이와 함께 걸을 수 있는 산책로와 작은 도서관이 곳곳에 생기면 좋겠습니다!')],
      links=[('네이버폼 열기 ↗', NF + '9Y0TRGFW1Oo', True), ('서구 공지', 'https://m.blog.naver.com/first_seogu/224510142828', False)],
      note='🔐 네이버 로그인 필요'),
 dict(id='gmcc', deadline='2026-12-16', dnum='D-1', date='12/16',
      comment='2026-12-16 광주도시공사 쉿! 도시공사에게 물어봐',
      tags=['투썸 40명', '유튜브', '캡처 3장'],
      title='쉿! 도시공사에게 물어봐 댓글 이벤트 (광주광역시도시공사)',
      prize='투썸 떠먹는 아박 + 아메리카노 R', winners='40명',
      steps=['광주도시공사 유튜브 <b>구독</b> → 캡처',
             '영상 시청 후 <b>좋아요 + 응원/소감 댓글</b> → 캡처',
             '네이버폼 열기 → 인스타 아이디·이름·휴대전화 + 캡처 3장 첨부 → 제출'],
      copies=[('댓글 문구', '도시공사가 하는 일을 이렇게 쉽게 설명해 주시니 좋았습니다. 생활 속 시설 관리가 어떻게 이뤄지는지 알게 되어 반가웠어요. 다음 편도 기대하겠습니다!')],
      links=[('대상 영상', Y + '/watch?v=h_qzXHTLQLc', False), ('네이버폼 열기 ↗', NF + 'E9MtKF0OxA7', True)],
      note='🔐 네이버 로그인 필요'),
 dict(id='kict', deadline='2026-12-16', dnum='D-1', date='12/16',
      comment='2026-12-16 KICT 구독자가 뽑은 올해의 영상',
      tags=['네페이 5천 60명', '유튜브', '캡처 1장'],
      title='구독자가 뽑은 올해의 영상 이벤트 (한국건설기술연구원)',
      prize='네이버페이 포인트 5,000원', winners='60명',
      steps=['응모 페이지에서 가장 기억에 남는 영상 1편 확인 → 그 영상에 <b>선정 이유 댓글</b> → 캡처',
             '네이버폼 열기 → 이름·유튜브 아이디·휴대전화 + 댓글 캡처 첨부',
             '채널 만족도 문항 + 바라는 점 작성 → 동의 후 제출'],
      copies=[('선정 이유 댓글 문구', '올해 영상 중에는 연구원의 실험실 이야기가 가장 기억에 남습니다. 어려운 건설 기술을 생활 속 예시로 풀어 주셔서 끝까지 볼 수 있었어요. 내년에도 이런 콘텐츠 부탁드립니다!')],
      links=[('네이버폼 열기 ↗', NF + '3fhWonkR07V', True), ('KICT 공지(영상 목록)', 'https://m.blog.naver.com/feel_kict/224506920395', False)],
      note='🔐 네이버 로그인 필요'),
 dict(id='kocef', deadline='2026-12-16', dnum='D-1', date='12/16',
      comment='2026-12-16 한국도자재단 토야 O/X 퀴즈',
      tags=['네페이 5천 40명', 'SNS 댓글', '퀴즈'],
      title='경기도자페어 토야의 깜짝 O/X 퀴즈 이벤트',
      prize='네이버페이 포인트 5,000원', winners='40명',
      steps=['한국도자재단 SNS <b>팔로우 + 게시물 좋아요</b>',
             '게시물 댓글에 <b>1~3번 정답을 O/X로 순서대로</b> 작성 → 캡처',
             '네이버폼 열기 → SNS 아이디·이름·휴대전화 + 댓글 캡처 첨부 → 제출'],
      copies=[('댓글 형식 예시', 'O / X / O')],
      answer='게시물 카드의 3문항 확인 후 O·X 순서대로',
      links=[('네이버폼 열기 ↗', NF + 'DetnESDTG2X', True), ('도자재단 공지', 'https://m.blog.naver.com/kocef1/224510049896', False)],
      note='🔐 네이버 로그인 필요'),
 dict(id='jngugak', deadline='2026-12-16', dnum='D-1', date='12/16',
      comment='2026-12-16 전남도립국악단 판소리 달력',
      tags=['달력 70명', '인스타', '캡처 1장'],
      title='2027 판소리 달력 증정 이벤트 (전남도립국악단)',
      prize='2027 탁상형 달력 50명 · 벽걸이형 20명 · 크리스피 도넛 15명', winners='총 85명',
      steps=['인스타 <b>@jeonnam_gugak 팔로우</b>',
             '이벤트 게시물에 <b>새해 달력에 가장 먼저 표시하고 싶은 날</b> 댓글 → 캡처',
             '네이버폼 열기 → 인스타 아이디·이름·휴대전화 + 댓글 캡처 첨부 → 동의 후 제출'],
      copies=[('댓글 문구', '2027년 1월 1일을 가장 먼저 표시하고 싶습니다. 새해 첫날 가족과 함께 판소리 공연을 보러 가는 걸 목표로 하고 있어요!')],
      links=[('인스타 @jeonnam_gugak', IG + '/jeonnam_gugak/', False), ('네이버폼 열기 ↗', NF + 'LZD7Besf8Ar', True)],
      note='🔐 네이버 로그인 필요'),
 dict(id='kati', deadline='2026-12-16', dnum='D-1', date='12/16',
      comment='2026-12-16 KATI ChaTi SNS 공유',
      tags=['네페이 5천 50명', '인스타+SNS공유', '캡처 2장'],
      title='ChaTi 정식 오픈 홈페이지 SNS 공유 이벤트 (한국농수산식품유통공사)',
      prize='네이버페이 포인트 5,000원', winners='50명',
      steps=['인스타 <b>@at_kati 팔로우</b> → 캡처',
             'ChaTi 홈페이지 방문·서비스 이용',
             '개인 SNS에 ChaTi 홈페이지 <b>공유 게시물</b> 올리고 캡처(주소 기록)',
             '네이버폼 열기 → 이름·휴대전화 + 캡처 2장 + 공유 게시물 주소 → 제출'],
      links=[('네이버폼 열기 ↗', NF + 'LDz1I7xALRa', True), ('KATI 공지', 'https://m.blog.naver.com/gr22nade/224515857366', False)],
      note='🔐 네이버 로그인 필요 · 공유 게시물은 공개 계정이어야 인정'),
 dict(id='seoulwinter', deadline='2026-12-16', dnum='D-1', date='12/16',
      comment='2026-12-16 서울윈터페스티벌 숨은 해치',
      tags=['맥도날드 80명', '블로그 이웃', '퀴즈'],
      title='서울윈터페스티벌 곳곳에 숨은 해치를 찾아라',
      prize='맥도날드 더블 쿼터파운더 치즈 세트', winners='80명',
      steps=['서울시 블로그 <b>이웃 추가</b> → 이웃 화면 캡처',
             '이벤트 글의 장소별 그림에서 <b>해치 등장 횟수</b> 세기',
             '네이버폼 열기 → 동의 후 다음 → 이름·휴대전화·블로그 닉네임 + 캡처 첨부 + 정답 선택 → 제출'],
      answer='이벤트 글 그림에서 해치 개수 직접 확인 (추측 입력 금지)',
      links=[('네이버폼 열기 ↗', NF + '9YyEBPV3qeS', True), ('서울시 공지', 'https://m.blog.naver.com/haechiseoul/224511485964', False)],
      note='🔐 네이버 로그인 + 블로그 이웃 추가 필요'),
 dict(id='hanam', deadline='2026-12-17', dnum='D-2', date='12/17',
      comment='2026-12-17 하남시 연말 이벤트',
      tags=['메가커피 80명', 'SNS 팔로우', '캡처 2장'],
      title='하남시 연말 이벤트 · 2026년 올해 가장 반짝였던 순간은?',
      prize='메가커피 기프티콘 2,000원', winners='80명 · 마감 12/17 12시',
      steps=['하남시 SNS(유튜브·인스타·카톡·페이스북 중 1) <b>팔로우</b> → 캡처',
             '이벤트 게시물에 <b>올해 가장 반짝였던 순간</b> 댓글 → 캡처',
             '네이버폼 열기 → 이름·휴대전화 + 캡처 2장 → 동의 후 제출'],
      copies=[('댓글 문구', '2026년 가장 반짝였던 순간은 둘째 아이가 처음으로 아빠를 부른 날입니다. 하남의 미사한강공원에서 가족과 보낸 주말도 오래 기억에 남아요!')],
      links=[('네이버폼 열기 ↗', NF + '1VCSGtcymOf', True), ('하남시 공지', 'https://m.blog.naver.com/hanam_story/224501015049', False)],
      note='🔐 네이버 로그인 필요 · 마감이 12/17 낮 12시'),
 dict(id='dongjak', deadline='2026-12-17', dnum='D-2', date='12/17',
      comment='2026-12-17 동작구 SNS 인플루언서',
      tags=['CU 5천·투썸 15', 'SNS 구독', '캡처 1장'],
      title='동작구 SNS 이벤트 · 동작구도 인플루언서가 되고싶어',
      prize='CU 5,000원권 45명 · 투썸 5,000원권 15명', winners='총 60명',
      steps=['동작구청 공식 SNS(인스타·페이스북·블로그·카톡·X) <b>1개 이상 구독</b> → 캡처',
             '네이버폼 열기 → 구독 캡처 첨부 + 이름·휴대전화',
             '성별·연령대·거주지 → 소식 접하는 매체·올해 좋았던 뉴스·보고 싶은 소식 응답 → 제출'],
      copies=[('보고 싶은 소식 예시', '아이 키우기 좋은 동작구 소식 — 어린이집·공원·문화 프로그램 정보를 카드뉴스로 자주 올려 주세요.')],
      links=[('네이버폼 열기 ↗', NF + '9SDuEtCHWji', True), ('동작구 공지', 'https://m.blog.naver.com/dongjaksaran/224507239057', False)],
      note='🔐 네이버 로그인 필요'),
 dict(id='paju', deadline='2026-12-17', dnum='D-2', date='12/17',
      comment='2026-12-17 파주시 SNS 만족도',
      tags=['다이소 1만·굿즈 70', 'SNS 팔로우', '캡처 1장'],
      title='2026 파주시 SNS 만족도조사 이벤트',
      prize='다이소 1만원 쿠폰 + 파랑이 굿즈(인형·얼굴 키링)', winners='70명',
      steps=['파주시 공식 SNS <b>1종 이상 팔로우 + 이벤트 게시물 공유</b> → 캡처',
             '네이버폼 열기 → 이름·휴대전화',
             '성별·연령대·거주 지역·직업·SNS 이용·만족도 문항 응답',
             '팔로우·공유 캡처 첨부 + 경품 받을 주소 입력 → 동의 후 제출'],
      links=[('네이버폼 열기 ↗', NF + '6uLyokDUPe3', True), ('파주시 공지', 'https://m.blog.naver.com/paju_si/224510879793', False)],
      note='🔐 네이버 로그인 필요 · 굿즈 발송이라 주소 입력 있음'),
]

def main():
    html = HTML.read_text(encoding='utf-8')
    marker = '<main class="list" id="board">'
    assert marker in html, 'board marker missing'
    block = ['', '    <!-- ===== 2026-12-15 네이버 로그인 차단 카드 (D-DAY~D-2) ===== -->', '']
    for c in CARDS:
        block.append(card(c))
    insert = '\n'.join(block)
    html = html.replace(marker, marker + insert, 1)
    HTML.write_text(html, encoding='utf-8')
    print('cards added:', len(CARDS))

if __name__ == '__main__':
    main()
