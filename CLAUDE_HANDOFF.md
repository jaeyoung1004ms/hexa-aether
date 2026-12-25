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
  - `gnome.webp`, `gnome_move.webp`, `gnome_attack.webp` — 노움 (Earth / 땅, 고블린을 대체) — `tools/make_gnome.py`로 생성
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

## 6. 현재 상태 (2026-12-23) — 위 2~5장보다 이 섹션이 최신
**이미지** (배지 30/30이 정상)
- 원본 PNG → WebP: `python3 tools/optimize_assets.py <원본 assets> <출력 assets>` (캐릭터 256px, 선택창용 `portraits/` 512px, 타일 672×378, 배경은 살짝 흐림)
- 매니페스트는 `./assets/.../*.webp`. WebP가 없으면 같은 이름의 `.png`를 자동으로 시도.
- `plains`, `sky_spire`, `canyon`, `eclipse_ruins`의 타일·배경은 기존 그림을 다시 칠한 **임시본**(`tools/make_variants.py`). 새 그림이 나오면 같은 이름으로 교체.

**맵**: `generateMap(mapId, shapeId, sizeId, seed)` — 테마 7종(빙하의 동굴 포함) × 모양 8종(`MAP_SHAPES`) × 크기 3종(`MAP_SIZES`). 매판 새로 생성, 양 진영 대칭, 이동 가능 여부 검증.

**턴**: 속도(SPD) 큐. 대기 시간 `1000 / (10 + 속도)`, 공격/스킬 100% · 이동만 80% · 대기 60%. 라운드(60틱)마다 MP·낮밤·쿨다운. 소환은 마스터 차례에만.

**렌더링**: `ISO_Y = 0.5` 시점, 높은 칸은 돌 블록을 쌓고 가장자리는 떠 있는 섬처럼 두껍게(`edge`, `darkBlock`).

**적 AI**: `playUnit` → `planSkill`, `planAction`. `foe.lv`는 똑똑하게 행동할 확률. 난이도는 `CAMPAIGN_STAGES[].foe`와 `FOE_LEVELS`에서 조정.

**맵 크기** (`MAP_SIZES`): 소형 100 / 중형 170 / 대형 260 / 초대형 360칸. 캠페인은 1장 소형, 2·3장 중형, 4·최종장 대형.

**화면**: [턴 종료]는 하단 오른쪽의 큰 버튼. 🎯는 한 번 누르면 내 마스터, 한 번 더 누르면 맵 전체 보기. 화면 밖 타일은 그리지 않음.

**행동 메뉴 위치 (2026-12-25)**: `placeCommandMenu`가 오른쪽·왼쪽(세로)·위·아래(가로, `.cmd-row`) 중 `menuCost`가 가장 낮은 자리를 고름(캐릭터·적·이동 칸·미니맵을 덜 가리는 곳). 0.2초마다 다시 재고 확실히 나을 때만 옮김. 시험은 `m.py`.

**고유 스킬 표시 (2026-12-25)**: 버튼에 짧은 효과(`SKILL_SHORT`), 사용하면 `showSkillBanner`로 이름과 효과를 크게 표시(적도 같음), 잘못된 대상은 이유 표시. 공격과 스킬은 한 차례에 하나만(`hasActed`). 시험은 `sk.py`(8종 실제 사용).

**이동 다시 고르기 (2026-12-25)**: 이동한 뒤 공격·스킬·소환 전이면 `moveOptions`가 처음 자리에서 갈 수 있던 칸을 점선으로 남김. 누르면 `changeMove`(되돌린 뒤 다시 이동), 처음 자리도 가능. 공격하면 잠김.
**넉백 미리보기**: `forecast`가 `kb`(knockbackResult)를 돌려주고 `drawKnockPreview`가 밀릴 칸·화살표·추락/충돌 피해를 그림(노움·골렘·가렌, 때려서 쓰러지면 표시 안 함). 시험은 둘 다 `mv.py`.

**게임 방향 (2026-12-25, 재영 인터뷰로 확정)**: 맵을 읽는 사람이 뒤집는, 체스 같은 1:1 수싸움 게임(직접 조작). 이기면 "내 작전이 먹혔다", 지면 "아깝다, 한 판만 더". 숨은 규칙 없음(공격 전에 결과를 모두 표시), 한 판 10~15분. 방향서: https://claude.ai/artifact/JZ3ZbxsikB77KksHKn6FFA
- 만드는 순서: 세력 막대(완료) → 호위(완료) → 무너뜨리기(완료) → 협공(완료) → 고지 사격·물의 힘(완료) → 캠페인에 새 규칙 반영(완료) → 온라인 1:1. 감독(자동 전투) 모드는 그 뒤 검토.

**호위 (2026-12-25)**: 소환사 바로 옆의 골렘·노움(`GUARDIANS`)이 라운드마다 한 번 대신 맞음(`guardTurn`). `guardPlan`이 상황을 고름: `block` 대신 맞음 / `double` 녹스는 막혀도 한 번 더 / `split` 가렌은 반반 / `magic` `CASTS`에 있는 유닛은 관통 / `behind` 호위의 후면에서 치면 못 막음. 반격과 범위 마법은 호위 대상 아님. 피해는 `resolveAttack` 한 곳에서 계산하고 `performAttack`과 `forecast`가 함께 씀(규칙을 바꾸면 여기만 고칠 것). 처음 겪는 상황은 `GUARD_LESSONS`로 한 번씩 설명(`settings.guardSeen`). AI 가중치 `openGuard`, `bodyguard`. AI 대전 1,536판 전후 비교: 캐릭터별 승률 변화는 어쌔신 42→49%, 나머지 ±4%p 이내.
**무너뜨리기 (2026-12-25)**: 사거리 1인 유닛(마법 유닛 제외, `canTopple`)이 옆 기둥을 반대쪽으로 쓰러뜨림. `toppleLine`이 결과를 계산하고 미리보기(`drawTopple`, `askTopple`)·실행(`topple`)·AI가 함께 씀. 쓰러지는 쪽 2칸 모두(아군 포함) 피해 6(`TOPPLE_DMG`), 방어·호위 무시, 다른 기둥에 닿으면 연쇄. 기둥 칸은 `stone`이 되고 양쪽에서 걸을 수 있는 높이로 맞춤(재영 결정: 길이 열린다). 첫 탭은 미리보기, 두 번째 탭이나 버튼이 실행.
- 기둥 배치: `tryGenerate` 6단계가 모든 맵의 길·마정석 곁에 대칭으로 추가(`MAP_SIZES.cols`). 돌 기둥은 `drawColumn`이 코드 도트로 그림(타일 시트의 기둥 칸은 수정·얼음 맵에서만 사용), 색은 `COLUMN_PAL`.
- 측정(AI 대전 1,536판): 판당 2.6번, 캐릭터 승률 43~58%. 발타자르 체력 24→27. 시험은 `tp.py`.
**협공 (2026-12-25, 재영 결정: 자동)**: 소환사가 공격하면 그 적을 사거리에 둔 닉스·운디네(`canAssist`)가 자동으로 함께 쏨. `assistPlan`, 라운드마다 정령당 한 번(`assistTurn`), 피해 절반, 마법이라 호위 관통, 넉백 뒤·반격 앞. `forecast.dmg`에 포함. AI 대전 1,536판: 판당 0.5번, 캐릭터 승률 45~62%.
**새 타일 4종 (2026-12-25)**: plains·sky_spire·canyon·eclipse_ruins 적용 완료(`tools/make_tiles.py`: 크기 맞춤, 기둥 분리, 빈 돌바닥 복원). 이 맵들(`PAVED_MAPS`)은 시트의 기둥 칸이 빈 돌바닥이고, 서 있는 기둥은 `assets/fx/column.webp`(`COLUMN_AT` 순서). 길과 기둥이 무너진 자리(`t.paved`)도 돌바닥. 배경 4장은 아직 안 옴. 확인은 `tm.py`.
**고지 사격·물의 힘 (2026-12-25, 재영 결정)**: 기본 사거리 2 이상(리네아·발타자르·솔라리스·닉스·운디네)은 높이 2 이상에서 사거리 +1(`isPerched`), 리네아는 공격 +2도 받음. 닉스·운디네는 물 칸에서 공격 +2·방어 +1, 물에서 느려지지 않음(`isAfloat`, `AFLOAT`). 갈 수 있는 칸에 🏹·💧 표시. 시험은 `tr.py`.
- 능력치 조정: 엘라 체력 16·MP 30, 카이 18·21, 가렌 28·23, 세라피나 체력 27, 발타자르 체력 28·공격 7, 녹스 28·23. AI 대전 1,536판 승률 41~63%(엘라 63, 카이 59가 아직 높고 가렌 41이 낮음).
**튜토리얼 캠페인 (2026-12-25, 재영 결정: 캠페인은 튜토리얼)**: 새 규칙은 배우는 장부터 열림(`RULES`, `stage.rule`, `rulesFor`, `ruleOn`). 2장 호위, 3장 고지 사격, 5장 무너뜨리기, 8장 물의 힘, 10장 협공. 이미 깬 장의 규칙은 앞 장을 다시 해도 열려 있고 프리 배틀은 전부 열림. 새 규칙을 만들면 규칙 함수에 `ruleOn` 확인을 넣을 것.
- 첫 도전 흐름: 대화 → `runDemo`(적의 시범) → 설명·각오 대사 → 실습 카드(`state.drill`)와 화살표(`drawDrill`) → 해내면 "익혔다!". `gift`는 내 편, `ally`는 적에게 합류하는 정령.
- 전략 목표 기록 추가: guarded, perch, topple, afloat, assist, mastery(다섯 중 써 본 가지 수, 12장). 시험은 `cp.py`, 난이도는 `sim.py camp`.
**속성 전장 3종 (2026-12-25)** `ELEMENTAL_MAPS`. 프리 배틀 전용(캠페인에는 없음). 시험은 `nm.py`, 맵별 승률은 `elrep.py 결과.jsonl`.
- 불의 분화구 `ember_crater`: 지형 `lava`. 이동을 마칠 때와 라운드 시작 때 피해 `LAVA_DMG` 4(스스로 들어가면 체력 1 남김, 밀려 빠지면 쓰러질 수 있음). 불 속성·비행은 안전. `knockbackResult`에 `burn`이 더해져 예상 피해에도 나옴. 적 AI는 스스로 들어가지 않음.
- 물결치는 여울 `tidal_marsh`: 물 속성(닉스·운디네·엘라·솔라리스)은 물 칸 비용 0.5(`isSwimming`), 나머지는 2.
- 바람의 언덕 `gale_ridge`: `state.wind.dir`, 2라운드마다 60도 회전(`turnWind`). 하늘 속성(카이·리네아·하피·그리핀)은 바람 방향 0.4, 양옆 0.7, 오르막 무시(`rides`). 오른쪽 위 `windPill`에 지금·다음 방향.
- AI 대전 승률: 분화구 발타자르 62, 언덕 카이·리네아 65, 여울 엘라 65(물 비율을 줄여 76에서 낮춤).
- 타일·배경은 제미나이 정식 그림(12/25). 마름모 블록으로 와서 `tools/make_diamond_tiles.py <폴더>`가 육각으로 자르고, 바위·제단은 줄여 놓고, 기둥 3종을 `column.webp`(한 칸 130px, 지금 7칸)에 붙임. 원본은 드라이브 타일 폴더.

**세력 막대 (2026-12-25)**: `#powerBar`, `powerState`. AI 대전 1,536판의 라운드별 상태로 맞춘 승리 가능성(`POWER_W`). 체력이나 비용 규칙을 크게 바꾸면 `python3 sim.py duel 24 new.jsonl` → `python3 fit.py new.jsonl`로 다시 맞출 것. 누르면 이유 표시. 막대와 호위 시험은 `gd.py`.

**차례 표시 (2026-12-25)**: `announceTurn`(내 차례에 이름 띠 `#turnBanner`와 소리, 주변 어둡게 `drawTurnSpot`), `drawTurnAura`(빛기둥·고리, 내 편 금색·적 붉은색), 튀는 화살표, 하단 왼쪽 `#turnFace`(차례 내내 표시). 시험은 `tn.py`.

**행동·소환 메뉴**: 마스터 차례가 되면 캐릭터 옆에 `#commandMenu`(소환/스킬/정보)가 뜸. 캐릭터를 탭하면 열고 닫음(`state.menuId`). [소환]은 전체 화면 `#summonMenu`(`renderSummonMenu`)를 열고, 소환하기를 누르면 초록색 타일 선택으로 이어짐. 소환수 설명은 `SUMMON_INFO`. 하단 소환 목록은 없앰.

**상성 표시**: `matchupOf` — 지금 차례인 내 소환수(또는 소환하려는 정령) 기준으로 적 체력 바 옆에 초록 ▲(유리)/빨강 ▼(불리). 상성표는 오른쪽 위 [상성] 버튼으로 펼침.

**메뉴 화면** (`#hubModal`, `openPage(name)`): 타이틀 → (처음 한 번 인트로) → 메뉴 → 캐릭터/캠페인/프리 배틀/상점/설정. 캠페인과 프리 배틀은 `openPick`(출전 준비, 캐릭터 선택)을 거쳐 시작. 고른 캐릭터·소리 크기·자동 턴 종료는 `settings`(`hexa_aether_settings`). 인트로 문구는 `INTRO`.

**스테이지 추가**: `CAMPAIGN_STAGES`에 한 줄 추가하면 목록·다음 스테이지 버튼에 자동 반영. `id`는 클리어 기록에 쓰이므로 바꾸지 말 것. 부 이름은 `PART_NAMES`.

**대화창**: `showDialogue([{s, t}])` — `s`가 캐릭터 이름으로 시작하면 오른쪽에 반신 그림, `'나'`는 출전한 캐릭터로 왼쪽에 나옴. `'그림자 엘라'`는 어둡게 처리. 그림은 `assets/portraits` 전신 그림의 윗부분을 확대(`.bust`).

**장별 전략**: 캠페인은 장마다 전략 하나를 익히는 구성. `lesson: { t: 제목, tip: 설명, say: 출전 전 내 캐릭터 대사 }`가 목록, 출전 준비, 결과창에 나옴. 규칙 수치를 바꾸면 `tip`의 숫자도 맞출 것.

**전략 목표와 별**: 장마다 별 3개 = 승리 1 + `goals` 2개. `{ t: 문구, k: 기록 이름, min 또는 max }`이고 기록은 `state.stats`(`newStats`), `rounds`와 `alive`는 `statValue`에서 계산. 승리했을 때만 인정하고 `meta.goals`에 누적, 새로 채우면 하나당 `GOAL_REWARD`(25✨). 전투 중에는 왼쪽 위 [목표] 버튼. 이동 취소하면 기록도 되돌림.

**적 AI (6-1장)**: `playSmart` → `buildThreat`(위협 맵: 적별로 때릴 수 있는 칸을 한 번만 계산) → `planSummon`(카운터 소환·유지비 안전선) → `planSkill` → `planAction`(칸×대상을 점수로 비교, 때리고 물러나기 포함) → `chooseFacing`. 가중치는 `AI_W`, 성격 배율은 `AI_STYLES`, 마스터별 연결은 `AI_STYLE_OF`. `foe.lv`는 이 AI로 움직일 확률이고 나머지는 단순 행동. 계산이 5ms를 넘으면 한 프레임 쉼(`makeBudget`). 주소 끝에 `?ai`를 붙이면 위협 맵과 판단 근거 표시.
- 가중치는 같은 조건 맞대결로 자동 탐색해 정함: 예전 AI끼리는 상대 승률 약 54%, 새 AI는 약 72~77%. 위협 감점을 크게 하면 오히려 약해짐(소극적이 되어 마정석을 빼앗김).

**노움**: `resonance`(마정석 위 방어 +2, 유지비 0 — `onResonance`), `knockback`(바위 곡괭이). 비용 4·이동 3은 고블린과 같고 방어 6→7. 

**전장 스프라이트 (최신, 위의 파일명 목록보다 우선)**: 원본은 구글 드라이브 `헥사 에테르 스프라이트` 폴더의 PNG 16장(1024px). `python3 tools/make_sprites.py <원본 폴더>`로 `assets/sprites/<클래스 또는 소환수 id>.webp`(384px) 생성. 불러오는 순서는 WebP → 같은 이름 PNG → 코드 도트(`drawPixelSprite`).
- `SPRITE_FIT`: 그림별 발밑 중앙, 몸 높이, 화면 키, 보는 방향(`right`). 그림을 바꾸면 이 값도 확인.
- 대기 동작은 `drawUnit`: 지상은 발과 폭을 고정한 약한 숨쉬기(키 ±1.2%, 재영 요청으로 ±4%에서 줄임), `HOVER` 목록은 부유와 그림자 연동(연출일 뿐 비행 규칙은 `isFlying`).
- 공격은 `strike`: 근접은 4px 예비 동작 후 돌진, 사거리 2 이상은 반동과 투사체. 히트스톱 `HIT_STOP` 50ms.
- 그림을 같은 이름으로 바꿀 때는 `sw.js`의 `CACHE` 번호를 올릴 것.
- 대화창·캐릭터 선택의 큰 그림(`assets/portraits`)은 예전 일러스트 그대로라 새 스프라이트와 생김새가 다름(교체 여부는 재영 확인 대기).

**캐릭터 속성·덱·강화·전장 이벤트 (2026-12-24, 위의 관련 설명보다 우선)**
- `MASTER_CLASSES[].element`와 `MASTER_KIT`: 마스터도 속성이 있어 상성을 받음. 캐릭터마다 다른 속성기(`applyTrait`, 반격까지 끝난 뒤 적용. 리네아의 방어 무시만 `calcDamage`), 시작 동료(`mate`), 기본 덱(`deck`, 적은 항상 이 덱).
- 효과는 `u.effects`(`stat/value` 또는 화상 `dot`). 이동과 속도는 `moveOf`, `spdOf`로 읽을 것. 화상으로는 HP 1 아래로 내려가지 않음.
- 덱: 8종 중 5종(`DECK_SIZE`), `settings.decks[클래스]`에 저장, 전투에서는 `deckOf(team)`.
- 캠페인 강화: `BOONS`, `meta.boons`, 고를 수 있는 횟수는 `boonsOwed()`(이긴 장 수 - 고른 수). 제시된 3개는 `meta.boonOffer`에 저장. 효과는 `boonOf(team, id)`로 찾아 적용하며 프리 배틀에는 적용 안 함.
- 전장 이벤트: `EVENTS`, `startEvent`. 3라운드부터 4라운드마다 샘/떠도는 정령(team `wild`)/범람. 다음 이벤트 때 이전 것은 사라짐. 튜토리얼에는 없음.
- 시작 거리(`MAP_SIZES.dist`)를 13/18/22/27로 늘림. 5~12장 적 강함은 강화가 쌓인 상태 기준으로 조정(모의 승률: 전략형 64~98%, 단순형 14~48%).

**밸런스 재조정 (2026-12-24, 위 수치보다 우선. AI 대전 약 1.6만 판 기준. 8장 적 체력 -4는 이후 조정이라 재측정 전)**
- 같은 실력 AI끼리 캐릭터 승률 31~88% → 44~62%(남은 약점: 엘라 vs 세라피나 84%). 먼저 행동하는 쪽 50%. 60라운드 무승부 21% → 1.4%.
- 엘라 공명 MP +3·재사용 4·방어 4, 카이 점령 보상 HP2/MP1·공격 8·체력 20, 나머지 캐릭터 체력 등 상향, 골렘 비용 9·체력 20, 그리핀 비용 12.
- 코어 붕괴: `COLLAPSE_AT` 30라운드부터 마정석이 적은 진영 마스터가 라운드마다 피해 2(`collapse`).
- 중립 정령 후보는 비용이 아니라 `upkeep > 1`로 고름(비용을 바꾸면 멈추던 문제).

**도트 스프라이트와 공격 모션 (2026-12-24, 최신. 위의 전장 스프라이트 설명보다 우선)**
- 역할: 제미나이가 그림을 그려 구글 드라이브에 올림(프롬프트는 재영이 전달) → Claude가 드라이브에서 받아 검수 → 변환 → 배포.
- 드라이브 `헥사 에테르 스프라이트/도트 작업`: 기본 도트 16종(워로드·노움은 `도트기준_*.png`). `도트 작업/공격 모션`: `<id>_atk.png`.
- 기본 그림: `python3 tools/make_dots.py <원본 폴더> assets/sprites` → 출력된 x, y, h를 `SPRITE_FIT`에 넣음. 80칸 기준, 골렘만 64칸(`n: 64`).
- 공격 그림: `python3 tools/make_attack.py <원본 폴더(<id>.png)> assets/sprites` → `<id>_atk.webp`(3프레임 띠). `ATTACK_SHEETS`에 id를 추가하면 재생됨. 없는 캐릭터는 기본 그림으로 움직임만 표현.
- 공격 그림의 머리 폭이 기본 그림과 다르면 `ATTACK_SCALE`로 맞춤. 주먹 공격은 `PUNCHERS`에 넣어 베기 궤적 생략. 떠 있는 캐릭터는 도구의 `HOVER`가 무게중심으로 정렬. 완료: warlord, gnome, golem, imp, ifrit, griffin, nix, harpy, undine, summoner, paladin, ranger, thief, mage, assassin, eclipse(16종 모두 완료). 격자가 일정하지 않은 그림은 도구의 `SMOOTH`에 넣음. harpy는 `공격 모션` 폴더의 처음 그림(팔 있음)이 기본 그림과 맞아 그것을 사용. ranger는 재영이 금발 엘프를 선택해 공격 그림 3번 프레임을 기본 그림(`ranger.webp`)으로 씀(make_dots로 다시 만들지 말 것).
- 제미나이 프롬프트에는 항상 파일 이름과 저장할 드라이브 폴더를 명시한 저장 지시를 넣을 것(재영 요청).
- `strike`의 `ARCHERS`(리네아)는 시위를 당겨 겨눈 뒤 화살(fx 'arrow')을 쏘고, `CASTERS`(엘라)는 사거리 1이어도 마법을 쏘는 연출. 촬영은 실제 사거리로 할 것(사거리 1로 찍으면 돌진으로 보임).
- 피격 그림: `python3 tools/make_hit.py <원본 폴더> assets/sprites` → `<id>_hit.webp`(움찔·넘어짐·쓰러짐). `HIT_SHEETS`에 id 추가. 없는 캐릭터는 흰 플래시와 사라지는 연출. 16종 모두 완료.
- 공격 프레임은 항상 왼쪽을 보게 그림. 베기 궤적은 코드(`fx` 'arc')가 속성 색으로 그림.
- 검수 기준: 투명 배경, 격자, 프레임 3개가 서로 떨어짐, 왼쪽을 봄, 머리 크기가 기본 그림과 같음, 효과 그림 없음.

**작업 빠른 길 (2026-12-25, 새 대화는 여기부터)**
1. 처음 한 번: `sh tools/test/setup.sh` (시험 도구를 /home/claude/t에 준비)
2. 드라이브에서 새 그림을 받아 `<id>.png`로 한 폴더에 모음 → `python3 tools/intake.py hit|atk|fx <폴더>` → `/home/claude/t/intake.png` 한 장만 보고 판정
3. `sh tools/ship.sh "메시지"` = 시험·커밋·배포·확인
- 드라이브 폴더: 공격 `1dly6z_WfS16Hl2NkfGaE7KL7gBKUHGYo`, 피격 `1QFJqWW72fbteiDGZwzn03xcGDu2k2rhE`, 마법은 `도트 작업/마법 이펙트`. 제미나이가 내 드라이브 맨 바깥에 저장할 때도 있으니 createdTime으로 검색.
- 피격 3번 프레임은 머리가 오른쪽이어야 함. 왼쪽이면 `make_hit.py`의 `FLIP`에 추가. 2번이 반대로 넘어지면(머리가 왼쪽) `FLIP2`, 1번의 무기 좌우가 기본 그림과 반대면 `FLIP1`. 몸에서 떨어진 소품은 자동으로 붙음.
- 마법: `CASTS`(누가 무엇을), `MAGIC_FX`(크기·속도), `assets/fx/*.webp`(5프레임: 비행 2 + 명중 3). 5종 모두 제미나이 그림(`make_fx.py`를 폴더 없이 실행하면 임시본으로 덮어쓰니 주의).
- 쓰러짐: `drawFallen`. 마스터는 화면이 어두워지고 코어 결정이 떠오름(3초, `KO_WAIT` 뒤 결과 화면), 소환수는 속성 색 조각으로 흩어짐(1.9초). 피격 그림이 없으면 기본 그림을 눕혀 표현.

**그림 완료 (2026-12-25)**: 공격 16종, 피격 16종, 마법 5종(fire·moon·crystal·water·bubble)이 모두 제미나이 그림으로 끝남. 지금 밀린 그림 없음.
- moon은 그림에 꼬리와 회전이 들어 있어 `MAGIC_FX.moon.spin`을 0으로 바꿈. 빛기둥이 길어 `make_fx.py`가 가운데를 잘라 줄임. 마법 그림의 반투명 회색 ✦도 자동으로 지움.
- ifrit은 1·3번 뿔이 갈색이라 `make_hit.py`가 기본 그림처럼 금색으로 바꿈. 1번이 적 쪽으로 젖혀진 gnome·golem·griffin·ifrit은 `FLIP1`.

**맵 그림 교체 (2026-12-25, 제미나이 프롬프트 전달함, 그림 기다리는 중)**
- 드라이브 `헥사 에테르 스프라이트/맵 그림` `108b7IH8hKcsCEghquG6D8O4Q8p9FebxO`. 받을 파일 8장: `<맵>_tiles.png`, `<맵>_bg.png` (맵: plains, sky_spire, canyon, eclipse_ruins). 기준은 같은 폴더의 `타일 기준.png`.
- 검수: 1344×756, 타일은 투명 배경·3×2칸(각 448×378)·칸마다 블록 크기와 위치가 기준과 같음·칸 침범 없음, 배경은 글자와 캐릭터 없음·가운데가 복잡하지 않음.
- 적용: 받은 그림을 `maps/`, `tiles/`에 나눠 담고 `optimize_assets.py <폴더> assets` → `sw.js`의 `CACHE` 번호 올리기 → `ship.sh`. 맵 4종을 실제 전투 화면으로 확인.

**역할과 약속 (재영)**
- 제미나이는 그림을 그려 드라이브에 저장, 재영은 프롬프트 전달, Claude는 검수·적용·배포. 배포는 검수에 합격하면 따로 묻지 않고 진행.
- 제미나이용 프롬프트에는 저장 명령(폴더와 파일 이름)을 항상 넣고, 답은 "저장 완료: 파일 이름" 한 줄만 하게 할 것. 첨부는 `피격 모션` 폴더의 `캐릭터 원본 모음.png` 한 장이면 됨. 작업지시서는 각 드라이브 폴더 안에 있음.
- 토큰을 아낄 것: 그림은 비교 그림 한 장으로 보고, 드라이브를 5~10분마다 확인하지 말 것. 대화창 큰 그림은 그대로 둠.
- 밸런스 약점: 엘라 대 세라피나 84%, 8장은 적 체력 조정 뒤 다시 재지 않음.

**이후 계획**: 온라인 대전(방 코드 1:1)은 게임 본편을 다 만든 뒤에 진행하기로 함(재영 결정).

**맵 회전**: `rotateView(±1)` 60도 단위(육각 타일 그림이 맞물리는 각도). 규칙은 원래 좌표, 그리기만 `rotAxial`로 돌린 좌표. 방향은 `viewDir`/`worldDir`로 변환.

**장별 승률 (최신, 새 AI·노움 적용)** 자동 플레이 각 80판, 상점 강화 없음, 플레이어는 예전 AI로 조작: 전략형 1~12장 89 / 95 / 79 / 69 / 68 / 79 / 71 / 72 / 68 / 76 / 71 / 56%, 단순형 50 / 49 / 34 / 28 / 22 / 26 / 21 / 32 / 10 / 34 / 20 / 26%. 아래 1부 수치는 이전 기록.

**밸런스 측정(1부)** (자동 플레이, 장별 112~224판, 상점 강화 없음, 넓어진 맵 기준)
- 전략형 승률: 1장 92 / 2장 98 / 3장 74 / 4장 80 / 최종장 74%
- 단순형 승률: 42 / 50 / 38 / 26 / 25%
- 평균 5~13라운드

**유지비**: 라운드 수입 `mpIncome` = 3 + 마정석×2 - 유지비 합. 음수면 MP가 줄고, 모자라면 `state.starved`(마나 고갈)로 그 라운드 소환수 공격 -25%(`STARVE_ATK`). AI도 유지비를 따져 소환.

**지배 영역(ZOC)**: `getZoc` — 걷는 유닛은 적 바로 옆 칸에 들어서면 이동이 멈춤. 출발 칸과 비행은 제외. 화면에서는 주황색 타일.

**피해 예측**: `forecast` — 넉백·충돌·추락·반격까지 실제와 같은 규칙으로 계산. 전투 규칙을 바꾸면 `performAttack`, `knockbackResult`와 함께 수정해야 표시가 맞음.

**연출·소리**: `strike`(공격 동작 4종, 히트스톱), `fxHit`/`skillFx`/`drawFx`(이펙트), `Sfx`(Web Audio 합성, 음원 파일 없음). 소리 설정은 `hexa_aether_sound`.

**조작·정보창**
- 이동 취소: `state.undo`에 이동 직전 상태 저장. 공격·스킬·소환·턴 종료 시 사라짐. 점령과 보상도 함께 되돌림.
- 정보 카드: `showUnitInfo`, `showTileInfo`, `showSummonInfo`. 길게 누르기(0.38초)는 이동/공격 없이 정보만 표시.
- 탭 판정: `pickTarget`이 캐릭터 몸통을 먼저 확인하고 없으면 타일.

**원본 그림을 새로 받았을 때 처리 순서**
1. `python3 tools/clean_marks.py <원본> <정리본>` — 오른쪽 아래 ✦ 표시 정리
2. `python3 tools/make_variants.py <정리본>` — 맵 4종 임시 타일·배경 생성(새 그림이 있으면 덮어쓰지 않게 생략)
3. `python3 tools/optimize_assets.py <정리본> assets` — 게임용 WebP 생성

**자동 턴 종료**: `isTurnSpent`(이동·공격·스킬·소환이 모두 불가능한지) → `armAutoEnd`가 `updateHUD`마다 확인. 여유 시간은 방향 선택 3초 / 이동을 바꿀 수 있으면 3초 / 그 외 1초. 화면을 만지면 그 차례는 멈추고 [턴 종료]로 직접 넘김. 튜토리얼 중에는 꺼짐.

**홈 화면 앱(PWA)·오프라인**
- `manifest.json`, `sw.js`, `icons/`(`python3 tools/make_icons.py`로 생성).
- Tailwind는 CDN 대신 `tailwind.css`를 사용. **`index.html`에 Tailwind 클래스를 추가/변경하면 `sh tools/build_css.sh`를 꼭 다시 실행.**
- 코드는 인터넷 우선이라 새 배포가 바로 보임. 이미지는 저장본 우선이라 같은 이름으로 교체하면 두 번째 실행부터 보임. 바로 바꾸려면 `sw.js`의 `CACHE` 번호를 올림.
- 같은 `github.io` 주소의 다른 앱과 저장소를 공유하므로 캐시 이름은 `hexa-aether-`로 시작해야 함.

**남은 일**
1. 임시본 맵 4종(`plains`, `sky_spire`, `canyon`, `eclipse_ruins`)의 배경·타일 새 그림 교체 — 그림 필요
2. (선택) `index.html`의 JS를 여러 파일로 분리 — 플레이에는 변화 없음
