#!/usr/bin/env python3
# 2026-12-14 네이버 로그인 차단 D-DAY 카드 생성 → index.html 삽입
# 주의: 2026-12-14 배포본 기준. 제주도청 3건(12/1 기응모) 제외, 중복확인 버튼·이벤응모_ 파일명 포함.
import base64, io, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
EV = ROOT.parent / 'events' / '20261214' / '응모증빙_1214'

def b64(name):
    return base64.b64encode((EV / name).read_bytes()).decode()

IMG_YONGSAN = b64('yongsan_yt_comment.jpg')

def proof(img_id, data, label, fname, caption=''):
    return f'''        <div class="proof-grid">
          <div class="proof-item">
            <img id="{img_id}" src="data:image/jpeg;base64,{data}" alt="{label}" onclick="openModal('{img_id}','이벤응모_{fname}')">
            <div class="proof-info">
              <div class="proof-lbl">{label}</div>
              <a class="dl-btn" style="display:inline-block;text-decoration:none;" download="이벤응모_{fname}" href="data:image/jpeg;base64,{data}">사진 저장</a>
            </div>
          </div>
        </div>
'''

def copybox(label, text):
    return f'''        <div class="copy-box">
          <div class="copy-head">
            <span class="copy-lbl">{label}</span>
            <button type="button" class="copy-btn" onclick="copyBox(this)">📋 전체 복사</button>
          </div>
          <div class="copy-txt">{text}</div>
        </div>
'''

def answer(text):
    return f'''        <div class="answer-banner">
          <span>🔑 정답: {text}</span>
          <button type="button" class="copy-btn" data-copy="{text}" onclick="copyBox(this)">📋 복사</button>
        </div>
'''

NAVER_NOTE = '        <p class="login-note">🔐 네이버 로그인 필요 · 열린 주소가 form.naver.com인지 확인 후 입력</p>\n'

def card(c):
    opens = ' open' if c.get('open') else ''
    dday_cls = 'dday-today' if c['deadline'] == '2026-12-14' else 'dday-soon'
    dnum = 'D-DAY' if c['deadline'] == '2026-12-14' else 'D-1'
    date_txt = '12/14' + (f" {c['time']}" if c.get('time') else '')
    tags = ''.join(f'<span class="tag">{t}</span>' for t in c['tags'])
    steps = ''.join(f'          <li>{s}</li>\n' for s in c['steps'])
    body = ['        <div class="sec-title">응모 방법</div>', '        <ol class="steps">']
    body.append(steps.rstrip('\n'))
    body.append('        </ol>')
    if c.get('answer'):
        body.append(answer(c['answer']).rstrip('\n'))
    if c.get('proof'):
        body.append(c['proof'].rstrip('\n'))
    if c.get('copies'):
        for lbl, txt in c['copies']:
            body.append(copybox(lbl, txt).rstrip('\n'))
    links = ''.join(f'          {l}\n' for l in c['links'])
    body.append('        <div class="link-row">')
    body.append(links.rstrip('\n'))
    body.append('        </div>')
    if c.get('naver'):
        body.append(NAVER_NOTE.rstrip('\n'))
    if c.get('note'):
        body.append(f'        <p class="login-note">{c["note"]}</p>')
    body_html = '\n'.join(body)
    return f'''
    <!-- {c['deadline']} {c['title']} -->
    <article class="ev-card{opens}" data-id="{c['id']}" data-deadline="{c['deadline']}" data-key="done_{c['id']}" data-group="{'today' if c['deadline']=='2026-12-14' else 'later'}">
      <div class="ev-summary" onclick="toggleCard('{c['id']}')">
        <div class="dday-col {dday_cls}"><div class="d-num">{dnum}</div><div class="d-date">{date_txt}</div></div>
        <div class="ev-main">
          <div class="ev-tags">{tags}</div>
          <h2 class="ev-title">{c['title']}</h2>
          <div class="ev-prize-row"><span>{c['prize']}</span><span class="ev-winners">· {c['winners']}</span></div>
        </div>
        <div class="ev-right">
          <button class="chk-btn" onclick="toggleDone('{c['id']}', event)">완료</button>
          <button class="dup-btn" onclick="toggleDup('{c['id']}', event)">중복확인</button>
          <span class="chev">접기 ▲</span>
        </div>
      </div>
      <div class="ev-body">
{body_html}
      </div>
    </article>
'''

CARDS = [
 dict(id='wfk', deadline='2026-12-14', open=True,
      title="월드프렌즈코리아 '올해도 WFK와 함께했.zip'",
      prize='CU 모바일상품권 1만원', winners='360명 · 오늘 최대 인원',
      tags=['유튜브+폼', '발표 12/17'],
      steps=[
        "유튜브 <b>WFK KOICA 해외봉사단</b> 채널 구독 (아래 버튼, 구독돼 있으면 캡처만)",
        "공지에 걸린 영상 <b>3편 중 1편만</b> 봐도 OK → 응원 댓글 (아래 문구 복사)",
        "<b>구독 화면 + 댓글 화면</b> 캡처 2장",
        "네이버폼 열고 캡처 2장 첨부 → 이름·연락처 제출",
      ],
      copies=[('응원 댓글 문구', 'WFK 해외봉사단의 한 해가 담긴 영상 잘 봤습니다! 더 넓은 세상과 마음을 잇는 활동 응원합니다. 내년에도 좋은 소식 기대할게요 💙')],
      links=['<a class="btn-sub" href="https://www.youtube.com/@WFKvideo">WFK 채널</a>',
             '<a class="btn-primary" href="https://form.naver.com/response/5K6WhSyKK16">네이버폼 열기 ↗</a>'],
      naver=True),

 dict(id='yongsan', deadline='2026-12-14', open=True,
      title='용산구청 유튜브 채널 만족도 조사',
      prize='네이버페이 포인트 1만원', winners='100명',
      tags=['유튜브+폼', 'SNS 완료', '발표 12/21'],
      steps=[
        '구독·좋아요·응원 댓글 <b>이미 완료</b>했어요 (아래 증빙 사진 저장)',
        '네이버폼 열고 만족도 설문 작성',
        '증빙 사진 첨부 → 이름·연락처 제출 (경품 발송 12/23)',
      ],
      proof=proof('img-yongsan', IMG_YONGSAN, '용산구청 구독·좋아요·댓글', '용산구청_유튜브_증빙.jpg'),
      copies=[('내가 단 댓글 (참고용)', '용산구청 유튜브 콘텐츠 2관왕 수상 진심으로 축하드립니다! 인구대책과 복지·상생 소식을 짧고 알차게 전해 주셔서 구정 소식 편하게 챙겨 보고 있어요. 구독하고 만족도 설문도 작성했습니다. 앞으로도 좋은 영상 기대하겠습니다 🎉')],
      links=['<a class="btn-sub" href="https://www.youtube.com/watch?v=JEGcKkaLYTY">이벤트 영상</a>',
             '<a class="btn-primary" href="https://form.naver.com/response/2wMFSsuV0Xf">네이버폼 열기 ↗</a>'],
      naver=True),

 dict(id='nie', deadline='2026-12-14',
      title='국립생태원 유튜브 구독 인증',
      prize='경품 품목·인원 공지에 없음 (참여자 추첨)', winners='발표 12/16',
      tags=['유튜브+폼', '발표 12/16'],
      steps=[
        '국립생태원 유튜브 채널 구독 → 구독 화면 캡처',
        "'이시아의 스타-워즈 in 국립생태원' 시청 후 감상평 댓글 (문구 복사)",
        '구독 캡처 + 댓글 캡처 2장 준비',
        '네이버폼: 이름·연락처 → 구독 채널 선택 → 캡처 2장 첨부 → 동의 후 제출',
      ],
      copies=[('감상평 문구', '이시아의 스타-워즈 영상 재미있게 봤습니다! 국립생태원의 다양한 모습을 영상으로 만나니 아이와 함께 가 보고 싶어지네요. 좋은 콘텐츠 감사합니다 🌿')],
      links=['<a class="btn-sub" href="https://youtu.be/-rYEwjhHt-g">대상 영상</a>',
             '<a class="btn-primary" href="https://form.naver.com/response/895a3ZiylFa">네이버폼 열기 ↗</a>'],
      naver=True),

 dict(id='hangeul', deadline='2026-12-14',
      title='국립한글박물관 궁금한글 감상평',
      prize='BHC 뿌링클+치즈볼 3 · 요아정 7 · 메가커피 50', winners='60명',
      tags=['유튜브+폼', '발표 12/21'],
      steps=[
        '국립한글박물관 유튜브 구독',
        "유튜브에서 <b>'궁금한글 주시경'</b> 검색 → 주시경 탄생 150주년 편 시청 후 감상평 댓글 (문구 복사)",
        '감상평 댓글 캡처 (+구독 캡처는 필수 아님, 내면 확률↑)',
        '네이버폼: 이름·연락처 → 캡처 첨부 → 동의 후 제출',
      ],
      copies=[('감상평 문구', '주시경 선생님 탄생 150주년을 맞아 우리말의 소중함을 다시 생각해 봤습니다. 궁금한글 시리즈 알기 쉽고 유익해요. 앞으로도 좋은 영상 기대하겠습니다!')],
      links=['<a class="btn-sub" href="https://m.blog.naver.com/hangeul_m/224506832779">공지 원문</a>',
             '<a class="btn-primary" href="https://form.naver.com/response/BrbjiV3ZvtX">네이버폼 열기 ↗</a>'],
      naver=True, note='ℹ️ 공지 마감은 12/14, 응모 페이지 표기는 12/16 — 오늘 넣는 게 안전해요.'),

 dict(id='dobong', deadline='2026-12-14',
      title='도봉구 SNS 팔로우 퀴즈 (서울아레나 동네)',
      prize='배민 상품권 20 · 교촌 허니콤보 30 · 투썸 아메 50', winners='100명',
      tags=['인스타+퀴즈', '발표 12/18'],
      answer='창동',
      steps=[
        "모바일 카카오톡에서 <b>'도봉구청'</b> 검색 → 채널 친구 추가",
        '인스타 @dobongguoffice 팔로우 + 좋아요 + 퀴즈 댓글 (정답 복사)',
        '팔로우·댓글 인증샷 캡처',
        "공지의 <b>응모하기</b> 버튼(simte.xyz/dobongquiz) → 퀴즈 풀고 폼 작성",
      ],
      links=['<a class="btn-sub" href="https://m.blog.naver.com/happydobong/224508510603">공지 원문</a>',
             '<a class="btn-sub" href="https://www.instagram.com/dobongguoffice/">도봉구 인스타</a>',
             '<a class="btn-primary" href="https://simte.xyz/dobongquiz">응모 폼 열기 ↗</a>']),

 dict(id='mof', deadline='2026-12-14',
      title='해양수산부 올해 읽은 바다, 한 줄 결산',
      prize='배달의민족 상품권 1만원', winners='20명',
      tags=['블로그+폼', '발표 12/17'],
      steps=[
        '해양수산부 블로그 <b>이웃 추가</b>',
        '이벤트 글 좋아요 + 기억에 남는 콘텐츠 한 줄 소감 댓글 (문구 복사)',
        '이웃 추가 캡처 저장 (인스타·페북·X 팔로우 캡처는 선택)',
        '네이버폼: 이름·블로그 아이디·연락처·한 줄 소감 입력 → 캡처 첨부 → 제출',
      ],
      copies=[('한 줄 소감', '올해 어식백세 콘텐츠 덕분에 우리 수산물을 더 자주 찾게 됐습니다. 제철 바다 이야기 잘 봤어요!')],
      links=['<a class="btn-sub" href="https://m.blog.naver.com/koreamof/224508841325">공지 원문</a>',
             '<a class="btn-primary" href="https://form.naver.com/response/4Mc36N3mpZU">네이버폼 열기 ↗</a>'],
      naver=True),

 dict(id='korearegblog', deadline='2026-12-14',
      title='국무조정실 규제합리화 블로그 이웃 추가',
      prize='치킨 모바일교환권', winners='100명',
      tags=['블로그+폼', '발표 12/15'],
      steps=[
        '규제합리화 블로그 <b>이웃 추가</b> + 이벤트 글에 <b>참여완료 댓글</b> (문구 복사)',
        '이웃 추가 화면 캡처',
        '네이버폼: 참여 계정·이름·연락처 → 캡처 첨부 → 제3자 제공 동의 후 제출',
      ],
      copies=[('참여완료 댓글', '참여완료 ✔️ 규제합리화 소식 앞으로도 유익한 정보 많이 전해주세요. 소상공인과 중소기업 현장에서 체감되는 규제 개선이 더 많아지길 응원합니다! 파이팅💙')],
      links=['<a class="btn-sub" href="https://m.blog.naver.com/koreareg/224507760606">공지 원문</a>',
             '<a class="btn-primary" href="https://form.naver.com/response/LhDQNa5W9xi">네이버폼 열기 ↗</a>'],
      naver=True, note='ℹ️ 위 국무조정실 인스타 카드와 <b>별개 폼</b>이에요. 둘 다 제출하면 응모 2건.'),

 dict(id='gyeongnam', deadline='2026-12-14',
      title='경남복지랑 새 브랜드명 홍보 이벤트',
      prize='피나치공 L 3 · BHC 뿌링클콤보 5 · 투썸 아메 22', winners='30명',
      tags=['SNS 홍보+폼', '발표 12/18'],
      steps=[
        '공지에서 <b>홍보이미지 + 홍보문안</b> 저장',
        '내 인스타·블로그·X 등에 <b>공개 게시</b> (비공개·네이버카페·게시판 글은 인정 안 됨)',
        '게시글 링크 주소 복사',
        '네이버폼: 홍보 게시글 링크·이름·연락처 입력 → 동의 후 제출',
      ],
      copies=[('홍보 문안', "경남복지랑이 새 이름으로 도민 곁에 더 가까이 다가갑니다. 더 따뜻하고 촘촘한 경남 복지, '경남복지랑'과 함께해 주세요! 💙")],
      links=['<a class="btn-sub" href="https://m.blog.naver.com/gnfeel/224499293997">공지·홍보이미지</a>',
             '<a class="btn-primary" href="https://form.naver.com/response/1RB3s9kH72A">네이버폼 열기 ↗</a>'],
      naver=True),

 dict(id='puac', deadline='2026-12-14',
      title='민주평통 SNS 만족도 조사',
      prize='모바일 문화상품권 1만원', winners='30명',
      tags=['블로그+구글폼', '발표 12/18'],
      steps=[
        '민주평통 블로그 <b>이웃 추가</b> — 이웃 추가 없으면 <b>추첨 제외</b>예요',
        '구글폼: SNS 아이디 → 성별·연령대·거주지',
        '블로그·인스타·페이스북 만족도와 관심 콘텐츠 9문항 + 운영 의견',
        '제출 (인스타·페북·블로그 통합 경품)',
      ],
      links=['<a class="btn-sub" href="https://m.blog.naver.com/nuacmail/224508466210">공지 원문</a>',
             '<a class="btn-primary" href="https://docs.google.com/forms/d/e/1FAIpQLSccDGBOyE_NB8Q4V3oL9c6XjnbDOzvliuI6ATa-hlvgTyZcYA/viewform">구글폼 열기 ↗</a>']),

 dict(id='sciport', deadline='2026-12-14',
      title='국립부산과학관 SNS 만족도 조사',
      prize='투썸 스초생 3 · BBQ 황금올리브 7 · 이디야 아메 40', winners='50명',
      tags=['SNS+구글폼', '발표 12/17'],
      steps=[
        '국립부산과학관 SNS(블로그·인스타·유튜브·카톡채널) 중 <b>1개 이상</b> 팔로우·구독',
        '구글폼: SNS 이용 경험·만족도·기억에 남는 콘텐츠 + 바라는 점',
        '연령대·성별·거주지·이름·연락처 입력 → 동의 후 제출',
        "이벤트 게시물에 <b>'참여완료' 댓글 + 친구 1명 태그</b> (필수)",
      ],
      links=['<a class="btn-sub" href="https://m.blog.naver.com/sciport2016/224507109811">공지 원문</a>',
             '<a class="btn-primary" href="https://docs.google.com/forms/d/e/1FAIpQLSc8goGBeKU0Do0lSobbFzdbzOATMFvZ33Hljf4N_ypTdrP1rg/viewform">구글폼 열기 ↗</a>']),
]

def main():
    p = ROOT / 'index.html'
    html = p.read_text(encoding='utf-8')
    block = '\n'.join(card(c) for c in CARDS)
    marker = '  <main class="list" id="board">\n'
    if marker not in html:
        sys.exit('main marker not found')
    add = ('  <main class="list" id="board">\n'
           '    <!-- ===== 2026-12-14 네이버 로그인 차단 D-DAY (13건) ===== -->' + block + '\n')
    html = html.replace(marker, add, 1)
    p.write_text(html, encoding='utf-8')
    print('inserted', len(CARDS), 'cards; file bytes', p.stat().st_size)

if __name__ == '__main__':
    main()
