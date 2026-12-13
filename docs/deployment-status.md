# 공통 배포 상태

현재 로컬 게임에 설치된 배포의 범위와 확인한 사항을 기록한다. 새 설치를 완료하면 이전 항목을 누적하지 않고 현재 상태를 갱신한다. 캐릭터별 에셋 경로와 적용 범위는 각 에셋 가이드에서 관리한다. [빌드·설치 절차](/.agents/skills/build-install/SKILL.md)

## 현재 로컬 설치

2026-12-14 KST에 `codex/realta-glaive-motion`의 Release 빌드를 Steam 게임 폴더의 `mods/Sts2WD`에 설치했다. 게임 버전은 v0.115.0(`5b7e59a8`), 빌드 환경은 .NET SDK 9.0.318, MegaDot 4.5.1.m.14, BaseLib 3.4.8이다. 창작마당에서 설치한 BaseLib는 3.4.10이다.

### 설치 파일 식별

이 기록을 제품 소스와 같은 커밋에 담으므로 런타임 리소스와 C# 소스는 각각의 Git 트리로 식별한다. DLL의 `AssemblyInformationalVersion`에는 빌드한 커밋이 들어간다.

| 대상 | 식별값 |
|---|---|
| `Sts2WD` 리소스 트리 | `b860437ff44b42f87aa431677d218fbcc0b2981f` |
| `Sts2WDCode` 소스 트리 | `a4e13f935a546639efd7e7b3e53105653fcae5c1` |
| PCK에 포함된 [레아르타 전투 리그](/Sts2WD/animations/realta/combat/realta_skeleton.spjson)의 SHA-256 | `BD0415BE54F832817AF60E8D47EE4A73084D2607C67AA6B5F432ABF713410693` |

### 확인한 범위

- 게임 종료 상태에서 `dev.ps1 deploy -ExecutionContextLabel escalated`로 기존 파일을 백업했다. 정적 검사 5종과 Release 빌드, 리소스 가져오기, 패키지 내보내기를 통과했다. Stage 2에서 PCK 519개 항목을 확인했고 위반은 없었다. 설치된 DLL·PCK·JSON의 SHA-256은 각각 빌드 결과와 일치했다. PDB는 없다.
- 설치한 게임·모드·창작마당 BaseLib를 격리 환경에서 불러와 [레아르타 전투 동작](characters/realta/animation-art.md)을 확인했다. 방어도 획득과 피해 0에는 방어 동작이 없었다. 공격을 전부 막으면 방어하고 체력을 잃으면 피격됐다. 주문 공격과 스킬은 효과 발동 여부에 따라 동작이 달라졌다.
- 설치 PCK에서 마력 베기를 보통·빠름으로 재생해 24fps와 60fps에서 자세와 타격 시점을 확인했다. 게임을 직접 플레이하거나 온라인 멀티플레이와 이전 버전을 확인하지 않았다. 모드 활성화 설정은 변경하지 않았다.

현재 캐릭터별 리소스는 각 가이드에서 확인할 수 있다. [레아르타](characters/realta/realta-assets.md), [알테아](characters/althea/althea-assets.md), [메르쿠리우스](characters/mercurius/mercurius-assets.md), [에레닐](characters/erenil/erenil-assets.md), [아셀리게](characters/aselige/aselige-assets.md)
