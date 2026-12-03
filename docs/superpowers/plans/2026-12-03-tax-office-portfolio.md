# 세무사무소 지원 포트폴리오 구현 계획

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Vercel에 정적 배포할 React 기반 세무사무소 신입 지원 포트폴리오 한 페이지를 만든다.

**Architecture:** 저장소 루트에 Vite + React 앱을 추가하고, 한 페이지 내 앵커 내비게이션으로 소개·학력·자격·학습용 사례를 보여준다. 사실 정보는 별도 콘텐츠 모듈에 두고, CSS로 A안의 따뜻한 프로필 인상을 단정한 채용용 디자인으로 만든다. 서버 기능과 외부 데이터 서비스는 사용하지 않는다.

**Tech Stack:** React, Vite, JavaScript, CSS, Vercel static build (`npm run build`, output `dist`). 공식 Vite 가이드는 현재 Node.js 20.19+ 또는 22.12+를 요구하며, 작업 환경 Node.js 26.14.0은 이 조건을 충족한다. [Vite 안내](https://vite.dev/guide/), [Vercel의 Vite 안내](https://vercel.com/docs/frameworks/frontend/vite)

**Spec:** `docs/superpowers/specs/2026-12-03-tax-office-portfolio-design.md`

## Global Constraints

- 기술 스택은 React와 Vite다.
- 배포 대상은 Vercel 정적 빌드이며, 서버/API/DB는 없다.
- 지원 분야는 세무사무소 신입이다.
- 사실 정보는 의류학과 졸업, 전산회계 1급·2급, 전산세무 2급, 재경관리사, 책임감이다.
- 실무 경력과 회계 프로그램·엑셀 사용 경험은 없으며, 이를 주장하지 않는다.
- 이름, 학교명, 졸업 연도, 연락처, 링크, 사진은 제공되지 않았으므로 임의로 만들지 않는다.
- 프로젝트 예시는 가상 거래 자료 기반 학습용이며 실제 근무·신고 사례가 아님을 눈에 띄게 표시한다.
- 미제공 개인정보나 성과를 사실처럼 채우지 않는다.

## Review Focus

- **이름·학교·연락처 없음:** 미제공 값을 넣지 않고 이름 없이도 자연스러운 소개로 표시한다. 콘텐츠 모듈에 임의의 실명이나 주소가 없는지 변경사항을 읽어 확인한다.
- **자격 이름과 등급:** 네 자격을 정확한 명칭으로 분리 표시하고 중복·오기를 피한다. 렌더링된 자격 목록과 콘텐츠 모듈을 대조한다.
- **가상 거래 금액:** 페이지 내 예시 금액과 월별 합계가 일치해야 한다. 샘플 행을 더해 표시 합계를 확인한다.
- **사례의 오인 가능성:** 가상·학습용·실제 신고 아님 문구를 프로젝트 제목 근처에서 쉽게 볼 수 있게 한다.
- **작은 화면과 키보드 사용:** 내비게이션, 카드, 링크가 좁은 화면에서도 읽히고 키보드 포커스로 이동 가능하도록 의미 있는 HTML과 반응형 CSS를 사용한다.

## File Map

- `package.json` — Vite 앱 메타데이터, 개발·빌드·미리보기 스크립트, 런타임 및 개발 의존성.
- `package-lock.json` — npm 의존성 잠금 파일.
- `index.html` — 문서 제목, 언어, viewport, React 루트 요소.
- `src/main.jsx` — React 앱과 전역 CSS를 DOM에 연결.
- `src/App.jsx` — 페이지 구조, 섹션 순서, 앵커 내비게이션.
- `src/portfolio-content.js` — 확인된 학력·자격·소개 문구와 가상 사례 데이터.
- `src/styles.css` — 색상, 타이포그래피, 반응형 레이아웃, 포커스 스타일.

---

### Task 1: Vite + React 기본 앱 구성

**Files:**
- Create: `package.json`
- Create: `package-lock.json`
- Create: `index.html`
- Create: `src/main.jsx`
- Create: `src/App.jsx`
- Create: `src/styles.css`

**Interfaces:**
- `src/main.jsx` mounts the default-exported `App` component into `#root` and imports `src/styles.css`.
- `src/App.jsx` imports `portfolioContent` from `src/portfolio-content.js` in Task 2.

- [ ] 저장소 루트의 Python 파일과 기존 `README.md`를 건드리지 않고 Vite/React용 `package.json`을 추가한다. Scripts: `dev`, `build`, `preview`; Vite를 devDependency로, `react`와 `react-dom`을 dependencies로 둔다.
- [ ] `index.html`에 `lang="ko"`, 한국어 페이지 제목, viewport, `#root`, `/src/main.jsx` 모듈 엔트리를 둔다.
- [ ] `src/main.jsx`에서 `createRoot(document.getElementById('root'))`로 `<App />`를 렌더하고 전역 스타일을 불러온다.
- [ ] `src/App.jsx`에 섹션 자리와 `src/styles.css`에 기본 리셋·폰트 스택만 추가해 초기 구조를 완성한다.
- [ ] npm 의존성 잠금 파일을 만든다. 프로젝트 루트 Vite 빌드 설정은 기본 `dist` 출력으로 둔다.
- [ ] `npm run build` 실행으로 Vercel용 `dist` 산출물을 생성한다. 기대 결과: 명령이 오류 없이 끝나고 `dist/index.html`이 생긴다.

### Task 2: 사실 기반 포트폴리오 콘텐츠와 사례 데이터

**Files:**
- Create: `src/portfolio-content.js`
- Modify: `src/App.jsx`

**Interfaces:**
- `portfolioContent` default export fields: `intro`, `education`, `certifications`, `strength`, `practiceCase`.
- `practiceCase.transactions` items: `{ date: string, type: '매입' | '매출', description: string, amount: number, evidence: '확인' | '확인 필요' }`.
- `practiceCase.totals` fields: `{ purchases: number, sales: number }`.

- [ ] `src/portfolio-content.js`에 세무사무소 신입 지원 소개문을 작성한다. 의류학과 졸업, 네 자격의 정확한 명칭, 책임감만 사실로 서술하고, 경력·프로그램 경험·학교명·연도·이름·연락처는 넣지 않는다.
- [ ] 사례 데이터를 가상 거래 4건으로 구성한다: 매입 110,000원 및 55,000원, 매출 220,000원 및 330,000원. 합계는 매입 165,000원, 매출 550,000원으로 저장한다. 증빙 상태에는 확인과 확인 필요 사례를 각각 포함한다.
- [ ] 프로젝트 제목과 설명에 “가상 자료를 사용한 학습용 예시” 및 “실제 근무·신고 사례가 아닙니다”를 명시한다. 실제 세무 신고나 자문으로 읽힐 표현은 사용하지 않는다.
- [ ] App에서 콘텐츠 모듈을 읽어 한 페이지에서 표시할 수 있도록 콘텐츠 인터페이스와 JSX 참조를 맞춘다.

### Task 3: 자기소개 페이지 섹션 구성

**Files:**
- Modify: `src/App.jsx`
- Modify: `src/portfolio-content.js`

**Interfaces:**
- `App` renders `header`, `main` sections with ids `about`, `credentials`, `practice`, and a footer.
- The navigation uses native same-page links: `#about`, `#credentials`, `#practice`.

- [ ] 상단 내비게이션에 사이트를 식별하는 중립 문구와 소개·자격·사례 섹션 링크를 배치한다. 이름이나 이니셜은 추정하지 않는다.
- [ ] Hero 영역에 세무회계 신입 지원 방향, 책임감을 담은 짧은 소개, 자격·사례 섹션으로 이동하는 링크를 배치한다. 사진 대신 이름을 특정하지 않는 추상 도형 그래픽을 사용한다.
- [ ] 소개/학력 섹션에 의류학과 졸업 및 자격을 통해 회계·세무 분야를 준비해 온 흐름을 설명한다. 학교명과 졸업 연도는 표시하지 않는다.
- [ ] 자격 섹션에 전산회계 1급, 전산회계 2급, 전산세무 2급, 재경관리사를 각각 카드로 표시한다.
- [ ] 사례 섹션에 네 거래 행, 매입·매출 합계, 증빙 확인 관점을 보여준다. 가상 학습용 고지는 프로젝트 제목과 데이터 표 근처에 표시한다.
- [ ] 연락처가 미제공이므로 전화번호, 이메일, 가짜 소셜 링크는 넣지 않고 푸터에는 중립적인 사이트 마무리 문구만 둔다.

### Task 4: 채용용 시각 스타일과 반응형 레이아웃

**Files:**
- Modify: `src/styles.css`
- Modify: `src/App.jsx`

**Interfaces:**
- `.container` controls the centered content width.
- `.section`, `.hero`, `.credential-grid`, `.transaction-table`, `.practice-disclaimer` are the primary layout hooks.

- [ ] A안의 따뜻한 색감과 프로필 구성을 유지하되, 배경·카드·본문 대비를 높여 채용 담당자가 빠르게 읽을 수 있도록 디자인한다.
- [ ] 데스크톱에서는 소개와 추상 그래픽을 나란히, 자격증을 카드 그리드로, 거래 사례를 읽기 쉬운 표로 배치한다.
- [ ] 모바일 화면에서는 단일 열로 전환하고 긴 거래 설명은 줄바꿈해 가로 넘침을 막는다.
- [ ] 링크와 버튼성 내비게이션은 충분한 포커스 표시, 명확한 hover 상태, 키보드 접근성을 갖춘다. hover만으로 정보가 나타나는 동작은 만들지 않는다.
- [ ] 움직임을 추가하더라도 핵심 정보 접근을 가로막지 않고 `prefers-reduced-motion` 설정을 존중한다.

### Task 5: Vercel 배포 설정과 사용 안내

**Files:**
- Create: `docs/portfolio-deployment.md`
- Modify: `package.json` (if build settings need explicit values)

**Interfaces:**
- Vercel project root: repository root.
- Build command: `npm run build`.
- Output directory: `dist`.

- [ ] `docs/portfolio-deployment.md`에 Vercel에서 저장소 루트를 프로젝트로 연결하는 절차, 빌드 명령, 출력 폴더를 기록한다.
- [ ] 한 페이지 내부 앵커만 사용하므로 임의의 SPA rewrite나 서버 설정을 추가하지 않는다.
- [ ] 외부에 공개하기 전 이름과 연락처를 사용자가 제공한 실제 값으로 보충할지 확인하도록 문서에 적는다. 자격·학력은 사용자가 확인한 사실과 일치해야 한다.
- [ ] `npm run build`로 정적 배포 산출물이 `dist`에 생성되는 상태를 유지한다.
