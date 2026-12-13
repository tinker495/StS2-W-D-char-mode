# 정록 용, 아셀리게 — 1막 고대의 존재

기준: [카드 기획 시트의 ‘고대’ 탭](https://docs.google.com/spreadsheets/d/1rwlbeGbN32cwy-rOZWJzCIR_Rhyx5rmiezInGhioEq0/edit). 시트의 A–E열은 대화, F–I열은 유물 목록이며 같은 행에 있다는 이유로 두 항목을 연결하지 않는다.

리소스 경로는 [에셋 문서](/docs/characters/aselige/aselige-assets.md), 로컬 설치 범위는 [공통 배포 기록](/docs/deployment-status.md)에서 관리한다.

## 확정한 조우 규칙

- 고대의 전체 표시 이름은 **정록 용, 아셀리게**이다. 한국어 `STS2WD-ASELIGE.title`에 전체 문자열을 저장해 이름만 읽는 화면에서도 호칭이 빠지지 않도록 한다. `.epithet`은 중복 표시를 피하도록 비워 두며, 영문 표시는 `Verdant Dragon, Aselige`로 둔다. 고대 모델은 이 이름으로 등록되어 있다.

- 파티에 모드 캐릭터가 한 명이라도 있으면 1막 시작 고대의 존재를 아셀리게로 대체한다. 혼합 멀티플레이의 기본 캐릭터도 아셀리게를 만난다.
- 기본 캐릭터만 있는 런에서는 니오우를 유지한다. 2막 이후의 고대의 존재는 이 조건으로 교체하지 않는다.
- 모드 캐릭터 판정은 `Realta`, `Althea`, `Mercurius`, `Erenil` 타입을 사용한다. 메르쿠리우스와 에레닐의 저장 ID 및 이름 정책은 [메르쿠리우스 설계](/docs/characters/mercurius/mercurius.md)·[에레닐 설계](/docs/characters/erenil/erenil.md)를 따른다.
- 블리츠에서는 아셀리게와 대화한 뒤 **정록의 인도** 하나만 표시한다. 니오우와 동일하게 카드 10장 중 3장을 골라 덱에 추가하고, 모디파이어의 시작 선택지가 있으면 이어서 진행한다.
- 커스텀·데일리 런에서 모디파이어가 활성화되면 시작 선택지를 제공하는 모디파이어만 순서대로 진행한다. 시작 선택지가 없으면 유물 선택 없이 만남을 마친다.
- 블리츠와 모디파이어가 모두 적용되지 않는 일반 런에서는 각 플레이어가 아래 세 묶음에서 하나씩 선택지를 받는다. 포용의 피리의 자격은 해당 플레이어에게 적용하며, 같은 파티의 다른 캐릭터에게 전파하지 않는다.
- ‘깊은 숨’은 휴식 장소에 **입장하면** 재활성화된다. 체력 회복이나 제련을 선택하기 전에 처리한다. ‘작은 새싹’의 강화는 휴식 장소에서 **체력 회복을 선택했을 때**이며, 단순 입장이나 제련은 포함하지 않는다.
- ‘정록 용의 강림’은 메르쿠리우스 전용 고대 공격이다. 비용 3(2), 소멸이며 모든 적에게 피해 15·자신에게 방어도 15를 제공한 뒤 두 수치가 영구적으로 3 증가한다. 기존 카드 ID는 유지한다.

## 유물과 선택지

일반 후보의 가중치를 2로 두었다. 포용의 피리는 8, 생장하는 축복은 1이다. 조건을 만족하는 후보끼리 가중 추첨하며, ‘50% 낮음’을 별도의 출현 확률 판정으로 사용하지 않는다.

| 묶음 | 유물 / 코드 식별자 | 효과 | 조건 / 가중치 |
|---|---|---|---|
| 1 | 재생의 은총 / `RegenerationGrace` | ?방의 상점·일반 적·이벤트 대신 휴식 장소를 발견할 수 있다. 최대 체력이면 0%, 체력이 절반 이하이면 100%, 그 사이이면 50%. | 2 |
| 1 | 깊은 숨 / `DeepBreath` | 체력을 잃으면 10 회복하고 비활성화된다. 휴식 장소 입장 시 재활성화된다. | 2 |
| 1 | 조화로운 축복 / `HarmoniousBlessing` | 획득 시 병 속의 요정 1개. 포션을 사용할 때마다 최대 체력 +1. | 2 |
| 1 | 생명의 원천 / `LifeSource` | 모든 막의 길이를 한 층 늘리고 보물 상자 바로 뒤에 휴식 장소를 추가한다. 획득한 현재 막도 지도를 다시 만든다. | 2 |
| 1 | 포용의 피리 / `DragonFlute` | 획득 시 정록 용의 강림을 영구 덱에 추가한다. 비용 3(2), 소멸. 광역 피해 15·방어도 15, 사용 후 두 수치 영구 +3. | 메르쿠리우스 전용, 8 |
| 2 | 빛나는 피막 / `ShiningFilm` | 획득 시 덱의 적격 카드 중 무작위로 최대 2장에 발아 1을 영구 부여한다. | 2 |
| 2 | 정화의 숨결 / `PurifyingBreath` | 처음 덱을 재셔플한 뒤 뽑을 더미의 모든 상태이상·저주를 소멸시키고 에너지 1을 얻는다. | 2 |
| 2 | 짙푸른 비늘 / `DeepBlueScales` | 휴식 장소에서 직접 강화한 카드에 안정(보존)을 부여한다. 총 3회. | 2 |
| 2 | 깨끗한 조약돌 / `CleanPebble` | 상태이상·저주 카드가 휘발성을 얻는다. | 2 |
| 3 | 작은 새싹 / `SmallSprout` | 획득 시 빛나는 잎을 영구 덱에 추가한다. 휴식의 체력 회복 선택 시 빛나는 잎을 강화한다. | 1막 과성장, 2 |
| 3 | 커다란 묘목 / `LargeSapling` | 영구 덱에 카드를 3장 추가할 때마다 무작위 카드 1장을 강화한다. | 1막 과성장, 2 |
| 3 | 예쁜 불가사리 / `PrettyStarfish` | 엘리트 카드 보상 중 일반 희귀도 카드에만 호화를 부여한다. | 1막 선착장, 2 |
| 3 | 정갈한 소금 / `NeatlyArrangedSalt` | 영구 덱에 카드를 추가할 때마다 최대 체력 +1. | 1막 선착장, 2 |
| 3 | 생장하는 축복 / `GrowingBlessing` | 일반 전투 2회마다 추가 카드 보상 1회를 얻는다. | 막 조건 없음, 1 |

포용의 피리 자격이 있으면 첫 묶음은 일반 4종의 합계 8과 피리 8이므로 피리의 제시 확률은 50%이다. 과성장·선착장의 세 번째 묶음은 해당 막의 후보 2종과 생장하는 축복으로 구성되어 가중치가 2:2:1이다. 다른 1막이 추가되면 현재 규칙상 세 번째 묶음에는 생장하는 축복만 남는다.

빛나는 잎은 소멸하며 에너지를 1 얻는다. +9까지 강화할 수 있고 강화마다 에너지 획득량 +1이다. 사용자 확정에 따라 비용 0 스킬이다.

## 대화 선택 규칙

방문 횟수는 해당 캐릭터가 아셀리게를 **이전에 방문한 횟수**를 기준으로 한다. 첫 방문은 0, 두 번째는 1이다.

1. 작성된 캐릭터별 첫 방문·두 번째 방문 대화를 우선한다.
2. 레아르타의 이후 방문에는 현재 1막에 맞는 전용 반복 대화를 사용한다.
3. 다른 모드 캐릭터는 작성된 전용 대사가 없으므로 과성장·선착장 공통 대화로 이어진다.
4. 해당 조건이 없으면 공통 대화 `CommonRest`와 `CommonTower` 중 선택한다. 기본 캐릭터의 두 번째 이후 방문도 여기에 해당한다.

게임 기본 `AncientDialogueSet`은 캐릭터 전용 반복과 공통 반복을 같은 추첨 풀에 넣는다. 아셀리게는 시트의 우선순위를 보존하도록 조우마다 후보를 먼저 골라야 한다. 막별로 필터링한 대화 목록을 공용 canonical 모델에 캐시하면 다음 런에 잘못 적용될 수 있다. 별도의 ‘모든 캐릭터 통틀어 최초 방문’ 대사는 작성되지 않았으므로 새로 만들지 않는다.

## Smith integration (agent reference)

In v0.111.1 (`cc1f9462`), `SmithRestSiteOption.OnSelect` upgrades its private `_selection` and then invokes `AfterRestSiteSmith(Player)`. That native hook omits the selected cards. Deep Blue Scales therefore wraps the successful native selection task and reads that exact selection, rather than observing every `CardCmd.Upgrade` call or inferring Smithing from the current room. Cancellation and exceptions do not consume uses; event, relic, combat and state-restoration upgrades remain outside the Smith path. The native `Steady.CanEnchant` check and the three-use saved counter still govern eligibility. Native selection, upgrade, Smith hooks and VFX remain unchanged.

## 구현 세부 사항

- 빛나는 피막은 획득 시 덱의 적격 카드 중 무작위로 최대 2장에 원작의 **발아 1**(`Sown`)을 영구 부여해 각 카드를 전투에서 처음 사용할 때 에너지 1을 얻게 한다. 짙푸른 비늘의 **안정**(`Steady`)은 보존을 부여하는 별개의 인챈트다. [효과 재사용 규칙](/docs/adr/0001-reuse-base-game-effects.md)과 [인챈트 슬롯 규칙](/docs/adr/0003-combat-scoped-enchantments-and-legacy.md)을 따른다.
- 깊은 숨은 원작 `RestSiteRoom`의 `AfterRoomEntered` 훅에서 재활성화한다. 작은 새싹의 잎 강화는 체력 회복 선택만 세며 모방된 휴식 회복은 포함하지 않는다. 저주 판정은 알테아 유물로 추가 분류되는 카드도 포함한다.
- 조화로운 축복은 포션 사용 때마다 최대 체력을 1 높인다. 정갈한 소금은 영구 덱에 카드가 실제로 추가될 때만 최대 체력을 1 높이며, 유물 획득에는 반응하지 않는다. 이 용도로만 사용하던 별도의 유물 획득 후처리 패치는 제거했다.
- 정화의 숨결은 초기 셔플에 발동하지 않는다. 원작의 `CardPile.RandomizeOrderInternal`은 `Hook.ModifyShuffleOrder(..., isInitialShuffle: true)`만 호출하고 `AfterShuffle`은 호출하지 않으며, 실제 재셔플을 마친 `CardPileCmd.Shuffle`만 `Hook.AfterShuffle`을 호출한다. `PlayerCombatState.TurnNumber`는 `1`에서 시작하므로 `> 0` 조건으로는 초기 셔플을 구분할 수 없다.
- 1막 고대 교체는 기본 캐릭터 런으로 누출되지 않는다. `ActModel.DeepCloneFields`가 새 `RoomSet`을 할당하고 `RunState.CreateForNewRun`은 `ToMutable` 복제본을 전달하며, 저장 복원 시 `ActModel.FromSave`도 별도 `RoomSet`을 만든다. 아셀리게 조우 훅은 1막 고대를 교체하기 전에 `run.Acts[0]`에 `AssertMutable`을 호출해 현재 런의 가변 인스턴스만 수정한다.
- 재편 토큰이나 불실 복귀본에 기존 강화 단계를 복원할 때는 `CardModel.UpgradeInternal`과 `FinalizeUpgradeInternal`을 사용해 상태 복원을 실제 강화 효과와 구분한다. 마검의 숙명은 기존 강화 단계와 전투 인챈트를 먼저 복원한 뒤 실제 강화 명령을 한 번 실행한다.
- 생명의 원천은 원래 분기와 보스 연결을 유지하면서 보물방 다음에 휴식 층을 삽입한다. 획득 시 현재 지도를 다시 생성하되 블리츠에서는 지도를 다시 만들지 않는다. 저장된 지도에는 다시 삽입하지 않는다. 같은 파티에 여러 개 있어도 한 층만 추가한다. 일반 런 생성 지도(`StandardActMap`, `SpoilsActMap`, `GoldenPathActMap`)에만 휴식 층을 삽입해 그 외의 특수 지도를 보존한다.
- 블리츠 및 모디파이어 선택 경로는 원작 니오우와 동일하게 런 기록의 고대 유물 선택(`AncientChoices`)에 중복 기록하지 않는다.
- 깊은 숨의 소모 여부, 비늘 사용 횟수, 묘목 진행 횟수, 생장하는 축복의 전투 횟수 및 아직 지급하지 않은 보상 여부를 저장한다. 조화로운 축복의 병 속의 요정은 포션 칸이 찬 경우에도 선택할 수 있게 보상 화면으로 지급한다.
- 레아르타의 선착장 대사 숫자는 이전 아셀리게 방문 횟수 +2로 표시한다. 디펙트의 연출 지시 `<알아듣기 힘든 무작위 문장>`은 임시로 `…?`로 표시한다. 새 음성은 없다.
- 2막 이후 랜덤 고대 풀에는 아셀리게를 넣지 않으며, 선택지 유물 14종은 유물 도감에 노출한다.

Orobas 유물 변형과 아키텍트 대사는 별도 작업이다.

## 대화 원문

아래 행 번호는 시트의 위치이며, 코드 식별자는 `AseligeConversation`과 대응한다. 인용문 내부 표현은 원문을 유지한다.

### IroncladFirstVisit (2행)

```text
Ancient: 경멸받을 존재에게 영혼을 팔았구나. 가엾은 것.
Character: ...
Ancient: 여기서 너를 죽여봤자, 결국 꼭두각시 신세를 면할 수는 없겠지. 내가 조금 도와주마.
```

### SilentFirstVisit (3행)

```text
Ancient: 그 끝없는 향상심이 너를 이 곳으로 불렀군. 가장 위대한 사냥을 바라는가?
Character: ...
Ancient: 피가 아니면 찾지 못할 영광이라. 지독하군.
```

### DefectFirstVisit (4행)

```text
Character: <알아듣기 힘든 무작위 문장>
Ancient: 도와주고는 싶다만, 글쎄... 이런 복잡한 물건은 나보다도, 고브누가 더 잘 다룰텐데...
Ancient: 도움이 되지 못해 미안하구나.
```

### RegentFirstVisit (5행)

```text
Character: “오, 거대한 녹색 용이여! 이 몸은 이 탑을 정복하러 왔노라!”
Ancient: 그렇군. 힘내도록.
Ancient: 귀하의 열의에 예를 표하겠네.
```

### NecrobinderFirstVisit (6행)

```text
Ancient: 도대체 얼마나 많은 죽음을 반복한거지? 차라리, 이 곳에서 사라지는 것이 네게는 안식일지도.
Character: “나는 아직 시작조차 하지 않았다! 만약 막겠다면, 너도 쓰러뜨리겠어!”
Ancient: 너를 막지는 않겠다. 그러나 명심하라, 복수는 너를 구원하지 않는다는 사실을.
```

### CommonUnderdocks (8행)

```text
Ancient: 이렇게 함께 바다를 보니 굉장히 좋은걸?
Ancient: …음, 바다 색이 조금 칙칙하긴 하네.
```

### CommonOvergrowth (9행)

```text
Ancient: 녹음진 숲이라, 비록 내 뜰은 아니지만, 굉장히 좋은 곳 같아.
Ancient: 아니면… 내가 편향된 취향을 가지고 있거나?
```

### CommonRest (10행)

```text
Ancient: 아직 포기하지 않았다고 해도, 다시 시작하기 전에 잠깐 쉬었다 가도 좋겠지.
```

### CommonTower (11행)

```text
Ancient: 이 탑은 아주 오랜 시간을 기다려왔지. 수많은 생명이 태어나 자리잡고 죽어갈 만큼.
Ancient: 과연 그를 거슬러 올라가, 무엇을 찾게 될까?
```

### RealtaFirstVisit (12행)

```text
Ancient: 이 곳이 바로 첨탑이야. 아키텍트의 거처지.
Character: 그런가! 걱정 마시게! 내 이곳의 꼭대기에 올라 그와 대담을 나눠볼테니!
Ancient: 다치지 않게 조심해야해?
```

### RealtaSecondVisit (13행)

```text
Ancient: 상처는 나았지만, 더 할 수 있겠어?
Character: 끄응... 큼. 이, 이정도는 내게 역경도 아니지! 다시 한번 만나보고 오겠네!
Ancient: 그렇다면 이걸 가져가, 도움이 될거야.
```

### RealtaUnderdocks (14행)

```text
Ancient: 바다는 이 번이 [2+방문 횟수]번째랬던가?
Character: 으음, 그렇지. 언제 봐도 신비한 곳일세...
Ancient: 후후, 정말 그렇네.
```

### RealtaOvergrowth (15행)

```text
Ancient: 옛 터전 위로 녹음이 자라난 곳이야. 어쩐지 고향을 생각나게 하지 않니?
Character: 으음, 그럴지도...
Ancient: ...내가 너무 신났나봐.
```
