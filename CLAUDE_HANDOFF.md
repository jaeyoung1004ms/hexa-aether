# ⚔️ 헥사 에테르 (Hexa Aether) — Claude & GitHub Handoff Document

이 문서는 **《헥사 에테르 (Hexa Aether)》** 인디 헥사 전술 RPG 프로젝트의 전체 컨텍스트, 구현 현황, 에셋 매니페스트 및 GitHub Pages 배포 구조를 정리한 인수인계서입니다.
Claude는 이 문서와 함께 제공된 `index.html`(기존 `hexa_aether.html`) 및 `assets/` 폴더를 기반으로 코드 리팩토링, 에셋 연결, GitHub 저장소 연동을 이어서 진행하면 됩니다.

---

## 1. 프로젝트 개요
- **게임명:** 헥사 에테르 (Hexa Aether)
- **장르:** 2D 도트 / HD-2D 헥사 그리드 전술 RPG (*Vantage Master* 영감, 상용 출시 목표)
- **플랫폼:** 모바일 우선 반응형 웹 (iPhone / PC), GitHub Pages 배포 및 PWA 확장 예정
- **현재 형태:** 단일 HTML 파일(`hexa_aether.html` → 배포 시 `index.html`로 변경) + 외부 PNG 자동 로더(`SpriteManager`) 내장

---

## 2. 구현 완료된 핵심 시스템
- **전장 규칙:** Axial 헥사 좌표, 고저차(0~3), 4속성 상성(`땅 > 물 > 불 > 하늘 > 땅`, `+30% / -20%`), 마정석(MP 수급/유지비), 6방향 시선(Facing: 정면/측면/후면 피해 보정), 낮/밤 사이클, A* 길찾기, OA(속도) 기반 턴 큐, 넉백/충돌/추락 피해.
- **UI & 연출:** 상시 노출 4속성 상성표 UI, 인터랙티브 미니맵, 모바일 터치/핀치 줌/드래그 카메라, 1단계 전투 애니메이션(호핑 이동, 공격 돌진, 피격 플래시, 화면 흔들림, 플로팅 텍스트).
- **콘텐츠:** 8종 마스터 클래스(고유 스킬/패시브 포함), 8종 4속성 소환수, 5장 캠페인(컷신 대사 포함), 5단계 인터랙티브 튜토리얼, `localStorage` 기반 마정석 영구 강화 상점.
- **외부 에셋 로더 (`SpriteManager`):** 외부 PNG 미존재 시 내장 픽셀아트/절차적 그래픽으로 자동 폴백(Fallback). 상단 `🖼️ 0/28` 배지 및 현황 모달 내장.

---

## 3. 목표 GitHub 저장소 폴더 구조
```text
hexa-aether/
 ├─ index.html              # 기존 hexa_aether.html 파일명 변경
 ├─ CLAUDE_HANDOFF.md       # 이 인수인계 문서
 └─ assets/
     ├─ sprites/            # 캐릭터/소환수 투명 PNG (16장)
     ├─ maps/               # 맵 배경 일러스트 PNG (6장)
     └─ tiles/              # 3×2 그리드 타일 시트 PNG (6장)
```

---

## 4. `ASSET_MANIFEST` 파일명 매칭 목록 (총 28장)

### A. 캐릭터 & 소환수 스프라이트 (`assets/sprites/`, 16장)
* **마스터 (8종):**
  - `ella.png` — 엘라 (Summoner / 서머너) [생성 완료]
  - `garen.png` — 가렌 (Warlord / 워로드) [생성 완료]
  - `seraphina.png` — 세라피나 (Paladin / 팔라딘) [생성 완료]
  - `balthazar.png` — 발타자르 (Mage / 메이지) [생성 완료]
  - `linea.png` — 리네아 (Ranger / 레인저) [생성 완료]
  - `nox.png` — 녹스 (Assassin / 어쌔신) [생성 완료]
  - `kai.png` — 카이 (Thief / 시프) [생성 완료]
  - `solaris.png` — 솔라리스 (Eclipse / 이클립스) [생성 완료]
* **소환수 (8종):**
  - `goblin.png` — 고블린 (Earth / 땅) [생성 완료]
  - `golem.png` — 골렘 (Earth / 땅) [생성 완료]
  - `nyx.png` — 닉스 (Water / 물) [생성 완료]
  - `undine.png` — 운디네 (Water / 물) [생성 완료]
  - `imp.png` — 임프 (Fire / 불) [생성 완료]
  - `ifrit.png` — 이프리트 (Fire / 불) [생성 완료]
  - `harpy.png` — 하피 (Air / 하늘) [생성 완료]
  - `griffin.png` — 그리핀 (Air / 하늘) [생성 완료]

### B. 전장 배경 일러스트 (`assets/maps/`, 6장)
- `plains_bg.png` — 평원의 결투장 (황금빛 절벽 초원)
- `twin_bridges_bg.png` — 쌍둥이 다리 (황혼의 고성 강가) [생성 완료]
- `sky_spire_bg.png` — 천공의 첨탑 (고원 협곡 평야)
- `canyon_bg.png` — 갈라진 협곡 (석양 사막 협곡)
- `crystal_altar_bg.png` — 마정석의 제단 (지하 수정 동굴) [생성 완료]
- `eclipse_ruins_bg.png` — 이클립스 유적 (고대 폭포 신전)

### C. 3×2 타일 시트 (`assets/tiles/`, 6장)
*(그리드 순서: `[1행] 평지/바닥 | 돌/절벽 | 물`, `[2행] 다리 | 기둥 | 마정석`)*
- `plains_tiles.png`
- `twin_bridges_tiles.png` [생성 완료]
- `sky_spire_tiles.png`
- `canyon_tiles.png`
- `crystal_altar_tiles.png` [생성 완료]
- `eclipse_ruins_tiles.png`

---

## 5. Claude에게 요청할 다음 작업 체크리스트
1. **GitHub Pages 연동:** `hexa_aether.html` → `index.html`로 커밋하고 `main` / `/ (root)`로 Pages 활성화.
2. **에셋 연결 확인:** 상단 `🖼️` 버튼에서 `sprites`, `maps`, `tileSheets` 로드 카운트가 정상 증가하는지 확인.
3. **모듈화 (선택):** 유지보수를 위해 `index.html` 내 JS 로직을 `game.js`, `data.js`, `renderer.js` 등으로 분리.
4. **미완료 에셋 보완:** 생성이 누락된 배경/타일 시트가 있다면 동일한 HD-2D 화풍으로 생성해 `assets/`에 추가.
5. **PWA 적용 (선택):** iPhone 홈 화면 앱 실행을 위한 `manifest.json` 및 아이콘 추가.

---

## 6. 배포 준비 내역 (2026-12-23)
**이 섹션이 위 2~4장보다 최신입니다.**
- 이미지: WebP로 변환(38.9MB → 0.87MB). 매니페스트는 `./assets/.../*.webp`이며, WebP가 없으면 같은 이름의 `.png`를 자동으로 시도합니다.
- 크기: 캐릭터 256×256, 타일 시트 672×378(칸당 224×189), 배경 1344×756.
- 파일명: `twin_bridge_*` → `twin_bridges_*`, `crystal_cave_*` → `crystal_altar_*`
- 보관: `glacial_cave_bg`, `glacial_cave_tiles` — 7번째 보너스 맵 "빙하의 동굴" 예약. 매니페스트에 주석으로만 있음.
- 미생성(폴백 사용): `plains`, `sky_spire`, `canyon`, `eclipse_ruins`의 배경·타일 8장. 콘솔의 404는 정상이며 배지는 20/28이 정상.
- 수정: `drawUnit`에서 빠져 있던 진영 링 `stroke()`와 `ctx.restore()` 복구(화면 깨짐 해결).
- 이미지 재생성: `python3 tools/optimize_assets.py <원본 assets> <출력 assets>`

### 디버깅 내역
- 시점: 타일 아트에 맞춰 세로를 압축(`ISO_Y = 0.5`). 타일은 자르지 않고 블록 전체를 그리며, 높은 칸은 돌 블록을 쌓아 표시.
- 캐릭터: 좌우 반전 기준(`LEFT_FACING`), HP 바 위치, 방향 화살표, 피격 플래시(Safari 호환), 공격 가능한 적 강조.
- 규칙: 워로드·팔라딘·메이지·이클립스 패시브 구현, 이동 즉시 마정석 점령, 방패 유물을 모든 피해에 적용(`hurt`), 스킬 후 공격 차단, 스킬 KO 승리 처리.
- 진행: 제자리 탭 이동 소모, AI 턴 중 스킬 사용, AI 행동이 튜토리얼 진행, 이전 전투의 AI가 새 전투에 끼어드는 문제 수정(`battleId`).
- 조작: 화면 중앙 기준 줌, 시점 초기화, 느린 드래그가 탭으로 처리되는 문제 수정.

### 속도(SPD) 기반 턴 큐
- 유닛별 대기 시간 `1000 / (10 + 속도)`. `oaTimer`가 먼저 0이 되는 유닛이 행동(`nextTurn`, `finishTurn`).
- 다음 차례까지: 공격/스킬 100%, 이동만 80%, 대기 60%.
- 라운드(`ROUND_TICKS = 60`)마다 양 팀 MP 수급·유지비, 낮/밤, 쿨다운, 버프 진행.
- 소환은 자기 마스터 차례에만 가능.
