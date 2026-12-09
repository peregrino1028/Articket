# 아티켓(ARTICKET) 주간 공연 파이프라인

부산·울산(→창원·경남) 공연정보를 KOPIS API로 수집해 DB에 축적하고,
매주 일요일 공연 상세 카드 이미지를 자동 생성하는 파이프라인입니다.

```
KOPIS API ──→ SQLite DB 축적 ──→ 카드/커버 이미지 생성 ──→ (선택) 티스토리 발행
   ↑               ↑                  ↑                        ↑
 python main.py fetch   (자동)      python main.py cards      python main.py blog
GitHub Actions가 매주 일요일 21:00에 fetch+cards를 자동 실행
```

---

## 0. GitHub이 처음인 분을 위한 안내 (여기부터 읽으세요)

**GitHub = "코드 파일 보관함 + 자동 실행 스위치"를 무료로 빌려주는 웹사이트**입니다.
우리 파이프라인은 "매주 일요일 저녁에 스스로 실행되어야" 하기 때문에, 컴퓨터를
계속 켜둘 필요 없이 GitHub의 컴퓨터에서 대신 돌아주도록 GitHub에 올리는 겁니다.

순서는 딱 5단계예요:

1. **회원가입**: https://github.com 접속 → Sign up → 이메일·비밀번호 등록 (무료)
2. **저장소(Repository) 만들기**: 로그인 후 오른쪽 위 `+` → `New repository` →
   이름: `articket` → **Private 선택** → `Create repository` 클릭.
   "저장소"는 그냥 **파일 보관 폴더**라고 생각하면 됩니다.
3. **파일 올리기**: 만들어진 저장소 화면에서 `uploading an existing file` 링크 클릭 →
   전달받은 zip의 **압축을 푼 폴더 안의 파일들을** 마우스로 드래그해서 올림 →
   `Commit changes` 클릭. 끝. (폴더째 통째로 드래그하면 됩니다)
4. **비밀값 등록**: 저장소 페이지에서 `Settings` → 왼쪽 `Secrets and variables` →
   `Actions` → `New repository secret` 버튼으로 아래를 하나씩 등록:
   - Name: `KOPIS_SERVICE_KEY` / Secret: KOPIS에서 받은 키
5. **자동 실행 확인**: 저장소 위쪽 탭 `Actions` → 왼쪽 "articket weekly pipeline" →
   `Run workflow` 버튼 → 1~2분 후 초록 체크가 뜨면 성공.
   성공하면 저장소의 `output/` 폴더에 카드 이미지가 생겨 있습니다. 그걸 다운로드해서
   카톡 채널 소식에 올리면 됩니다. 이후로는 **매주 일요일 밤 9시에 자동 실행**됩니다.

> 💡 **GitHub 쓰기가 부담되면 대안**: 내 컴퓨터에서 직접 실행하는 방법도 있습니다.
> `python main.py fetch` → `python main.py cards`를 매주 일요일에 수동으로 돌리거나,
> Windows라면 "작업 스케줄러", Mac이라면 "캘린더+자동화 앱"으로 예약 걸면 됩니다.
> 단, 그 주에는 **컴퓨터가 꺼져 있으면 실행이 안 된다**는 점만 다릅니다.

## 1. 최초 준비 (30분)

1. **KOPIS API 키 신청 (무료)**
   https://kopis.or.kr/por/cs/openapi/openApiInfo.do → 개인정보 동의 → 신청.
   승인까지 1~수일. 받은 키를 `KOPIS_SERVICE_KEY`로 사용.
2. **GitHub 저장소 생성** (비공개 추천) → 이 폴더 전체를 업로드.
3. **저장소 Settings → Secrets and variables → Actions** 에 등록:
   | 시크릿 이름 | 값 |
   |---|---|
   | `KOPIS_SERVICE_KEY` | KOPIS에서 받은 서비스 키 |
   | `DATA_API_KEY` | (선택) 공공데이터포털 키 — README 5장 |
   | `TISTORY_TOKEN` | (선택) 티스토리 토큰 — README 6장 |
4. **폰트**: `fonts/` 폴더에 한글 폰트를 넣거나(예: Pretendard, Noto Sans KR),
   GitHub Actions는 자동으로 Noto Sans KR을 받으므로 로컬 테스트할 때만 필요.
   로컬 받는 법: `curl -L -o "fonts/NotoSansKR[wght].ttf" "https://github.com/google/fonts/raw/main/ofl/notosanskr/NotoSansKR%5Bwght%5D.ttf"`

## 2. 로컬 테스트

```bash
pip install -r requirements.txt
export KOPIS_SERVICE_KEY="발급받은키"
python main.py fetch     # 부산/울산/경남 공연 수집 → data/articket.db
python main.py cards     # output/에 카드 이미지 생성
```
(Windows PowerShell에서는 `export` 대신 `$env:KOPIS_SERVICE_KEY="키"` 사용)

**생성 결과물 구조** — 지역별로 자동 분류됩니다:
```
output/
├── cover_this_week.png     ← 전체 요약 커버 (1:1)
├── 부산/card_...png        ← 부산 카드들
├── 울산/card_...png        ← 울산 카드들
└── 경남/card_...png        ← 경남 카드들
```

### 채널 소식에 앨범으로 올리기 (권장 발행 방식)
카카오톡 채널 **소식은 한 게시물에 사진 최대 40장**까지 앨범처럼 첨부할 수 있습니다
(카카오 비즈니스 가이드: kakaobusiness.gitbook.io/main/partner/smb/channel/step1/post).
그래서 이렇게 올리는 걸 권장합니다:
- **소식 1편 = 지역 1개**: 예) "이번 주 부산 공연" 소식 → `output/부산/` 폴더의
  카드 이미지를 전부 선택해서 첨부 → 좌우로 넘겨 보는 앨범이 됩니다.
  울산 소식 1편, 경남 소식 1편도 같은 방식.
- 전체 요약 커버(`cover_this_week.png`)는 각 소식의 첫 장으로 넣거나,
  "이번 주 전체 공연" 소식에 사용.
- 티스토리도 같은 구조: 매주 지역별로 글 1편씩(부산/울산/경남) 자동 발행되며,
  각 글에 해당 지역 카드가 앨범처럼 들어갑니다.

## 3. GitHub Actions — 매주 일요일 자동 실행

```bash
pip install -r requirements.txt
export KOPIS_SERVICE_KEY="발급받은키"
python main.py fetch     # 부산/울산/경남 공연 수집 → data/articket.db
python main.py cards     # output/에 커버+상세 카드 PNG 생성
```
`output/` 폴더의 PNG를 카톡 채널 소식에 그대로 올리면 됩니다.

## 3. GitHub Actions — 매주 일요일 자동 실행

`.github/workflows/sunday.yml`이 포함되어 있습니다.

- **실행 시각**: `cron: "0 12 * * 0"` = UTC 12:00 = **한국시간 일요일 21:00**
  (더 늦게 하고 싶으면 값 조정: UTC 15:00 = KST 월요일 00:00)
- **수동 실행**: 저장소 Actions 탭 → articket weekly pipeline → Run workflow
- **결과 확인**: 매주 실행 후 `output/` 폴더가 저장소에 커밋됩니다.
  그 PNG를 카톡 채널 관리자센터 → 소식에 첨부해 발행하면 끝.

## 4. 카드 커스터마이징

- `config.py`: 브랜드명/URL/포인트 컬러(`ACCENT_COLOR`)/카드 크기
- `build_cards.py`: 레이아웃(포스터 위치, 글자 크기, 정보 항목)
- 지역 확장: `config.py`의 `REGIONS`에 `"대구": {"signgucode": "27"}` 한 줄 추가 → `main.py`의 지역 목록에도 추가

## 5. KOPIS 빈틈 메우기 — 전국공연행사정보표준데이터 (공공데이터포털)

- **데이터셋**: https://www.data.go.kr/data/15013106/standard.do
- **절차**: 상단 "활용신청" → 목적 "아티켓 공연정보 서비스" 기입 → 즉시 승인 →
  마이페이지에서 **서비스 키(인코딩 키)** 복사 → `DATA_API_KEY` 시크릿 등록
- **주의**: 이 API의 실제 호출 URL과 파라미터명은 신청 승인 후 제공되는
  "활용가이드"에서 확인해야 합니다. `standarddata.py` 상단의 `ENDPOINT`를
  가이드에 나온 URL로 교체하세요 (코드는 파라미터명이 다른 경우를 대비해
  한글/영문 키를 모두 시도합니다).
- **중복 처리**: KOPIS에 이미 있는 공연은 제목+장소 유사도(0.85)로 걸러집니다.
- **한계(중요)**: 이 표준데이터는 **갱신주기가 1년 단위**라 최신 공연이 늦게
  반영될 수 있습니다. 그래서 "보완" 용도로만 쓰고, 최신 소극장 공연은
  부산문화재단/울산문화재단 홈페이지 수동 확인을 병행하는 게 안전합니다.
- **라이선스**: 공공누리(출처표시) — 카드 하단에 "출처: 전국공연행사정보표준데이터" 표기를
  권장합니다. 필요하면 `build_cards.py` 푸터에 한 줄 추가.

## 6. 티스토리 자동 발행 (Open API) — A부터 Z

1. **앱 등록**: https://www.tistory.com/guide/api/manage/register → 앱 등록
   (App 이름: articket, Callback: `http://localhost` 아무거나)
2. **Authentication Code 발급** — 브라우저에서:
   ```
   https://www.tistory.com/oauth/authorize?client_id={AppID}&redirect_uri={콜백}&response_type=code
   ```
   승인 후 주소창의 `code=...` 값 복사.
3. **Access Token 발급**:
   ```
   https://www.tistory.com/oauth/access_token?client_id={AppID}&client_secret={Secret}&redirect_uri={콜백}&code={코드}&grant_type=authorization_code
   ```
   화면에 토큰이 그대로 표시됩니다.
4. **시크릿 등록**: `TISTORY_TOKEN`(토큰), `TISTORY_BLOG`(티스토리 2차 주소, 예: articket)
5. **워크플로우 활성화**: `sunday.yml`의 "Post to Tistory" 주석 해제.
   - 카드 이미지는 `/post/attach`로 첨부 → CDN URL을 글 본문에 자동 삽입
   - 매주 "모음 글 1편"이 발행됩니다. 개별 공연 글도 원하면 `post_tistory.py`의
     `post_weekly`를 개별 카드 단위로 호출하도록 고치면 됩니다.
6. **커스텀 도메인**: 티스토리 관리 → 스킨/도메인에서 www.articket.kr 연결 상태면
   발행된 글은 www.articket.kr 에서 그대로 보입니다. API는 티스토리 2차 주소로
   호출하므로 도메인 연결과 무관하게 동작합니다.

## 7. Vercel — A부터 Z (지금은 필요 없지만, 챗봇 스킬 서버용)

챗봇이 "이번 주 공연"을 실시간으로 답하려면 작은 서버가 필요하고, 그때 Vercel을 씁니다.

1. **가입**: https://vercel.com → GitHub 계정으로 Continue with GitHub (무료 Hobby 플랜)
2. **프로젝트 연결**: Dashboard → Add New Project → GitHub 저장소 선택 → Import
3. **서버 코드**: `api/index.py` (FastAPI 등)를 저장소에 넣으면
   Vercel이 자동으로 인식해 `https://프로젝트명.vercel.app/api/index`로 배포.
   - 요구사항: `requirements.txt`에 fastapi 넣기
   - 카카오 스킬은 **HTTPS POST → 5초 내 JSON 응답**만 만족하면 됨
4. **환경변수**: Project Settings → Environment Variables → `KOPIS_SERVICE_KEY` 등록
5. **재배포**: 코드를 git push하면 자동 재배포. 대시보드에서 배포 로그 확인 가능.
6. **커스텀 도메인(선택)**: Settings → Domains → api.articket.kr 등 연결 가능.
7. **무료 한도**: Hobby 플랜은 월 100GB 대역폭 — 챗봇 조회 용도로는 넉넉합니다.
8. **테스트**: `curl -X POST https://.../api/index -d '{"utterance":"부산 공연"}'`
   → KOPIS JSON 응답이 오면 정상.

## 8. 자주 나는 문제

| 증상 | 원인/해결 |
|---|---|
| `KOPIS_SERVICE_KEY` 오류 | 키 미승인 상태이거나 env 누락 — 승인 확인, Secrets 재확인 |
| 카드에 글자가 깨짐/사각형 | 폰트 미존재 — fonts/에 한글 폰트 넣기 |
| 카드가 0장 | 이번 주 공연 없음 — DB에 `end_date`가 지난 공연만 있는지 확인 |
| 표준데이터 0건 | ENDPOINT 미교체 또는 파라미터명 불일치 — 활용가이드 확인 |
| Actions 실패 | Actions 탭 → 실패 로그 → 대부분 시크릿 이름 오타 |
