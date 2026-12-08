# 식탁 메뉴 이미지 아이콘

## 변경

사용자가 첨부한 식탁 메뉴의 텍스트 전용 버튼에 각각 다른 음식 그림을 추가했다. 내장 image_gen으로 수프·든든한 밥 접시·찻잔과 토끼 쿠키·딸기 음료를 개별 생성했다. 투명 PNG와 전체 프롬프트는 `assets/ui-cozy-v1/MEAL-ICON-PROMPTS.md`에 기록했다.

- 기본 먹이: `Food.icon_for(species, default_meal)`의 기존 종별 먹이 그림.
- Species0 기본 요리: `meal-basic.png`.
- Species1 든든한 한 끼: `meal-hearty.png`.
- Species2 간식과 차: `meal-snack.png`.
- Species3 별미와 음료: `meal-special.png`.

`friend_menu.gd`에서 팝업 경로로 연결한다. 그림 44px, 버튼 높이 60px, 본문 기존 14px, 글씨 가운데 정렬을 유지한다. 식탁 카테고리 화면은 기존 함께하기와 같은 646px 높이로 맞추고 기존 화면 경계 제한과 스크롤을 유지한다. `ui_icons.gd`에서 알파 여백을 제외한 그림 크기를 정규화한다. 음식 해금 조건·선택 신호·식탁 이용 동작은 변경하지 않는다.

## 실행 및 확인

`design/wardrobe-v3/actions/launch.gd -- --food-menu`로 새 메뉴를 연다. 별도 검수 저장을 사용하며 일반 플레이 저장은 초기화하지 않는다. 네이티브 실화면 캡처 경로는 `builds/wardrobe-menu-v3/food-menu.png`, 로그는 같은 폴더 `food-menu.log`이다.

이번 변경은 로컬 소스에 적용했으며 GitHub·홈페이지·구매 다운로드는 배포하지 않았다. Windows 모든 배율에서의 실측은 미완료다.

실제 네이티브 메뉴(수달)에서 종별 생연어와 생성한 네 아이콘을 확인했다. 첫 610px 시안에서 마지막 버튼 하단 잘림을 발견해 646px로 수정했고, 최종 캡처에서 다섯 버튼과 하단 메뉴가 모두 보이는 것을 확인했다. 실행 로그에 스크립트 오류가 없고 `git diff --check`도 통과했다. 기능 변경이 없는 이미지·레이아웃 작업이므로 별도 회귀 테스트를 추가하지 않았다.
