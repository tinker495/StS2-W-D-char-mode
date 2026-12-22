# 공통 배포 상태

현재 로컬 게임에 설치된 배포의 범위와 확인한 사항을 기록한다. 새 설치를 완료하면 이전 항목을 누적하지 않고 현재 상태를 갱신한다. 캐릭터별 에셋 경로와 적용 범위는 각 에셋 가이드에서 관리한다. [빌드·설치 절차](/.agents/skills/build-install/SKILL.md)

## 현재 로컬 설치

2026-12-22 KST에 `main`의 `5ce1f5c`와 에레닐의 미커밋 변경을 포함한 Release를 Steam 게임 폴더의 `mods/Sts2WD`에 설치했다. 대상 게임은 v0.115.0이다.

### 설치 파일 식별

빌드 시점에 커밋하지 않은 소스도 포함되므로 설치본을 식별할 때는 리소스와 C# 소스의 Git 트리, 실제 패키지의 해시를 함께 사용한다.

| 대상 | 식별값 |
|---|---|
| `Sts2WD` 리소스 트리 | `75ed30c18154963aaaf051e4ac8bfaf76f219bda` |
| `Sts2WDCode` 소스 트리 | `09be5f0bfcd6773906f60e1b12cdc04050e918c7` |
| 설치된 DLL의 SHA-256 | `1F5941478616A851E7FF5A7496ECFF97DC55309B173ACF4B3ED13968D00956C7` |
| 설치된 PCK의 SHA-256 | `EE23C85F8548441EBA2CE5E5C11F51C7623F4CED79554CD66811FA020F7A049C` |

### 확인한 범위

- 게임을 종료한 상태에서 기존 모드를 백업하고 검사를 마친 패키지를 그대로 설치했다. 정적 검사 5종과 빌드, 리소스 가져오기와 내보내기, PCK 검사를 통과했다. 설치한 DLL·PCK·JSON의 SHA-256은 각각 빌드 결과와 일치했다.
- 설치한 것과 같은 PCK를 게임 엔진에서 불러와 에레닐의 전투 자세 4,611프레임을 검사했고 실패는 없었다. [전투 동작](characters/erenil/animation-art.md#전투)은 전투 리소스와 코드가 같은 직전 빌드에서 세 가지 검의 94개 장면으로 재생해 주문이 끝까지 이어지는지 확인했다. 빠른 모드와 즉시 모드, 좌우 반전, 연타에서는 바뀐 주문만 따로 보았다.
- [선택 화면](characters/erenil/selection-art.md)은 1920 × 1080에서 한 주기를 재생했다. 다른 해상도에서는 다시 열지 않았다.
- 일반 Steam 플레이와 온라인 협동, 이전 게임 버전은 확인하지 않았다.

현재 캐릭터별 리소스는 각 가이드에서 확인할 수 있다. [레아르타](characters/realta/realta-assets.md), [알테아](characters/althea/althea-assets.md), [메르쿠리우스](characters/mercurius/mercurius-assets.md), [에레닐](characters/erenil/erenil-assets.md), [아셀리게](characters/aselige/aselige-assets.md)
