# 레아르타의 장면과 애니메이션 리소스

전투와 상점은 [기준 원화](base.png)를 파팅한 공통 네이티브 `SpineSprite`(Spine `4.2`) 리그를 사용한다. 전투 대기는 서서 한 손으로 창을 든 자세이고, 상점 대기는 턱을 괴고 쪼그려 앉은 자세다. 장면마다 초기 재생 클립과 액션 종료 후 복귀할 대기 루프를 연결한다. [클립별 동작](animation-art.md) · [제작 소스](animation-sources.md)

<a id="current-scene-and-property-connections"></a>

## 게임에서 불러오는 장면

| 모델 속성 | 장면 | 화면에 표시되는 내용 |
|---|---|---|
| `CustomVisualPath` | [combat.tscn](/Sts2WD/scenes/realta/combat.tscn) | [spine_rig_mount.gd](/Sts2WD/scenes/shared/spine_rig_mount.gd)가 `%Visuals` 자리에 네이티브 `SpineSprite`와 [접지 그림자](/Sts2WD/scenes/realta/ground_contacts.tscn)를 마운트한다. [그림자 스크립트](/Sts2WD/scenes/realta/ground_contacts.gd)가 혼합된 포즈를 읽어 몸통과 두 발, 무릎, 손바닥, 빗자루 솔, 모자 챙 아래에 [공용 그림자](/Sts2WD/scenes/shared/ground_shadow.tscn)를 배치한다. Track 0 `idle_loop` + Track 1 `blink_loop` 대기와 `attack`, `guard`, `hurt`, `cast`, `die`를 재생한다. |
| `CustomMerchantAnimPath` | [merchant.tscn](/Sts2WD/scenes/realta/merchant.tscn) | 같은 Spine 골격·아틀라스와 접지 그림자를 쓰는 상점 변형. `relaxed_loop`를 자동 재생하며 `NMerchantCharacter` 아래에서는 루트 자식으로 승격된다. |
| `CustomRestSiteAnimPath` | [rest_site.tscn](/Sts2WD/scenes/realta/rest_site.tscn) | `ControlRoot/Visuals`에 앉은 그림을 표시한다. 막별 불빛·실시간 모닥불 일렁임과 소등, 좌우 대화 위치는 휴식 장면이 담당한다. |
| `CustomCharacterSelectBg` | [char_select_bg_realta.tscn](/Sts2WD/scenes/realta/char_select_bg_realta.tscn) | 전체 화면 `Background`([char_select_bg.png](/Sts2WD/images/charui/realta/char_select_bg.png)) 위에 단일 `"animation"` 루프를 갖는 최소형 `SpineSprite` 오버레이(`NSpineAutoPlayer` 연동)를 얹어 리본 흔들림, 칼날 광휘, 눈 깜박임, 마력 입자를 재생한다. |

[Realta 모델](/Sts2WDCode/Characters/Realta/Realta.cs)이 이 경로와 `CreatureAnimator` 상태 기계를 정의한다. 전투의 `Bounds`는 x `-120`~`120`, y `-310`~`0`이며 `CenterPos`, `IntentPos`, `OrbPos`, `TalkPos`, `FormVfx`는 게임의 이펙트·의도·대화 위치를 제공한다. 원화의 접지선 중앙 `(576, 1581)`은 게임 좌표 `(0, -7.97)`에 놓인다(8비트 `α > 128` 발끝 하단 `y ≈ -9`). 게임 바닥 기준은 `y = -7.285`이고 원화 1픽셀은 게임의 `137/600`(약 `0.2283`)픽셀에 해당한다. 앞발의 보폭과 창끝은 전투 `Bounds` 밖으로 뻗을 수 있으며, 방별 `Visuals` 스케일·오프셋과 앵커는 위 링크된 `.tscn` 장면이 직접 소유한다. [장면 변환 API](animation-api.md) · [방별 스케일 계약](/docs/research/sts2-cutout-runtime-contract.md#room-scale-and-ground-line-contract)

## 런타임 리소스

전투와 상점 장면은 Spine `4.2.43` 스켈레톤 데이터([realta_skeleton.spjson](/Sts2WD/animations/realta/combat/realta_skeleton.spjson)), 아틀라스 디스크립터([realta_skeleton.spatlas](/Sts2WD/animations/realta/combat/realta_skeleton.spatlas)), 그리고 `2048×2048` Tier 1 BPTC 텍스처([realta_skeleton.png](/Sts2WD/animations/realta/combat/realta_skeleton.png))를 공유한다. 아틀라스에는 몸과 장비, 양손의 자세별 장갑, 여섯 표정의 눈·눈썹과 입, 시전 마법진, 창대에 튀는 불꽃, 찌르기와 베기의 궤적과 섬광을 합쳐 파츠 66개가 들어 있다. 표정별 눈과 입은 원화 1픽셀당 3텍셀로 보관한다.

양쪽 눈은 표정마다 한 장에 담는다. 눈꺼풀을 내리는 동안에는 기본 표정과 상점 표정의 눈 그림에서 눈썹을 머리에 고정하고 속눈썹과 눈동자만 움직인다. 칼날을 돌릴 때는 빗자루창 그림 한 장에서 자루와 칼날을 나눠 칼날의 폭만 좁힌다. 이렇게 같은 그림을 여러 자세에 다시 쓰기 때문에 반쯤 감은 눈이나 옆에서 본 칼날을 아틀라스에 따로 넣지 않는다. 마력 베기에서는 베기 잔광의 푸른 색면과 별빛 한 줄기를 칼날 모양에 맞춰 겹친다. 손끝의 빛이 날을 따라갈 때 두 메시를 날뿌리에서 끝으로 펼친다. 두 겹이 날과 같은 축으로 돌아가므로 창을 휘둘러도 빛이 자루로 밀리지 않는다.

근접 공격과 투척은 자루를 감싸 쥔 오른손 그림을 공유한다. 던질 때는 손가락을 펴고 자루를 다시 받을 때는 손끝부터 오므린다. 방어할 때는 자루를 비스듬히 세운 손으로 바뀐다. 손목은 완갑에 붙고 손가락은 자루를 따라 돈다. 왼손으로 자루를 받칠 때는 같은 장갑 그림에서 자루와 맞닿은 손가락 부분만 떼어 나무 위에 겹친다. 마력 베기에서는 시전용 장갑의 손끝과 날 사이를 가느다란 빛으로 잇는다. 손끝의 빛이 사라지고 왼손으로 자루를 감쌀 때부터 손가락이 나무 앞에 보인다. 상점에서는 오른손으로 턱을 괸다. 왼쪽 완갑과 장갑은 무릎에 얹은 자세로 그린 한 장을 공유한다. 금색 테두리를 따라 두 메시가 맞물려 손끝을 움직여도 손목이 벌어지지 않는다.

[공격 선택 스크립트](/Sts2WD/scenes/realta/attack_motion.gd)가 전투 인물마다 근접 공격과 투척 순서를 따로 정한다. 찌르기는 곧은 빛줄기와 뾰족한 섬광을, 베기는 휘어진 잔광과 부채꼴 불꽃을 쓴다. [투척 스크립트](/Sts2WD/scenes/realta/glaive_flight.gd)는 손에 든 빗자루창과 두 리본을 함께 움직여 칼날이 적에게 닿게 한다. [베기 잔광](/Sts2WD/scenes/realta/glaive_wake.gd)은 돌아오는 칼끝을 따라 휜다. [공격 동작과 타격 시점](animation-art.md#공격과-방어)

캐릭터 선택 화면 오버레이는 [realta_select_atlas.spjson](/Sts2WD/animations/realta/select/realta_select_atlas.spjson), [realta_select_atlas.spatlas](/Sts2WD/animations/realta/select/realta_select_atlas.spatlas), 그리고 `512×512` Tier 2 Lossy WebP 아틀라스([realta_select_atlas.png](/Sts2WD/animations/realta/select/realta_select_atlas.png))를 사용하여 배경 원화 위에 페더링된 리본 패치, 축소된 칼날 날끝 광휘, 눈 깜박임 패치, 마력 입자만 최소 구성으로 구동한다.

휴식 장면은 [기준 원화](base.png)의 색과 명암으로 그린 `500×846` 마스터를 원작 통나무 좌석에 배치한다. `84×46` 눈 깜박임 패치는 마스터의 `(238, 207)`에 겹친다. 후면 그림자와 모닥불 쪽 가장자리 빛은 인물 윤곽에 맞춘 `500×846` 마스크를 쓴다. 네 그림을 같은 `24×36` 메시로 움직여 숨을 쉴 때도 눈꺼풀과 빛이 제자리에 붙어 있고, 엉덩이와 부츠, 통나무를 짚은 손은 접점을 지킨다. 네 막은 각각 환경 색과 실시간 모닥불 일렁임을 입히며, 불이 꺼지면 가장자리 빛이 사라지고 후면 그림자가 남는다. [휴식 마스터](/Sts2WD/animations/realta/rest/rest_master.png) · [눈 깜박임 패치](/Sts2WD/animations/realta/rest/rest_blink_patch.png) · [그림자 마스크](/Sts2WD/animations/realta/rest/rest_cast_shadow.png) · [림 마스크](/Sts2WD/animations/realta/rest/rest_rim_highlight.png) · [휴식 스크립트](/Sts2WD/animations/realta/rest/realta_rest.gd)

초상화·에너지 카운터·선택 화면 리소스는 [UI 목록](ui-assets.md#canonical-base-and-runtime-images)에서, 로컬 설치와 게임 확인 범위는 [공통 배포 기록](/docs/deployment-status.md)에서 확인할 수 있다.
