# 동물별 다운로드

복슬복슬펫 v1은 동물 1종당 2,900원이다. 배포 단위는 **기본 게임 ZIP + 동물별 팩 16개**이며, 전체 동물 팩을 한 ZIP으로 묶어 판매하지 않는다. 이용권은 구매 계정으로 확인하고 파일 보유만으로 부여하지 않는다.

## 배포 구조

- 기본 게임 ZIP: DesktopFriends.exe, DesktopFriends.pck, 필요한 addons와 라이선스. 동물 팩 ZIP/PCK를 포함하지 않는다. 이 도구는 기본 게임 ZIP을 생성하지 않는다.
- 각 동물: `pet-<species>.pck` 및 `복슬복슬펫-<버전>-<species>.zip`. ZIP에는 해당 PCK와 `INSTALL.txt`만 들어간다.
- `manifest.json`: 기본 PCK 해시, 버전 라벨, 종별 PCK/ZIP 파일명·바이트 크기·SHA256·필수 리소스 경로.
- `SHA256SUMS.txt`: 16개 PCK, 16개 ZIP, manifest의 SHA256.
- 16종 ID는 입력 PCK의 `scripts/animal_catalog.gd`의 `IDS`에서 읽는다. 현재 rabbit, otter, squirrel, hedgehog, raccoon, fox, bear, owl, cat, puppy, hamster, panda, red_panda, lamb, koala, penguin이다.

## 생성

저장소 루트에서 실행한다. Python 표준 라이브러리만 사용한다. Godot import나 원본 아트 변환은 없다.

```powershell
& 'C:\Users\rlagk\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' -X utf8 -B tools/build_animal_packs.py --input 'C:\Users\rlagk\Documents\복슬복슬펫\0.33.0-small-preview' --output 'C:\Users\rlagk\Documents\복슬복슬펫\output\animal-packs-20261208' --version '0.33.0-small-preview'
```

출력은 새 폴더 또는 빈 폴더여야 한다. 재실행은 다른 출력 폴더를 지정한다. `--input`에는 기본 PCK 경로도 가능하며, 이때 인접한 `animal-packs/`를 읽는다. 분리된 위치는 `--pack-dir <경로>`로 지정한다. 작은 기본 PCK 하나만 있고 외부 15개 팩이 없으면 실패한다. `--version`은 산출물 이름에 쓰는 명시적 라벨이며 실행 파일 버전을 변경하지 않는다. 현재 설치 폴더명은 최신 수정 내역을 나타내는 정식 출시 버전이 아니다.

기존 `tools/build_small_packs.py`는 과거 스냅샷을 변환하고 토끼를 기본 PCK에 포함하며 15개 외부 팩을 만든다. `design/cat-arms-v1/package17.py`, `copy_packs17.py`와 `design/raccoon-color-v1/build16.py`, `copy_packs16.py`는 해당 종만 패치하고 나머지 팩을 복사한다. 새 도구는 이 PCK 형식과 복사 방식을 정리했다. 해당 과거 빌드/게시 도구를 실행하지 않는다.

설치본 manifest와 크기·해시가 일치하는 외부 팩은 **바이트 그대로 복사**한다. 재패킹하면 기본 PCK에 내장된 해시 검사가 실패할 수 있다. 토끼는 기본 PCK에서 종별 리소스와 rabbit-frame-pilot-v9를 추출한다. 파일별 MD5, 출력 ZIP CRC·PCK 해시, 작업 전후 입력 SHA256을 검사한다. 원본 PCK·설치본·저장 데이터는 수정하지 않는다. 입력이 작업 중 바뀌면 실패하며 새 출력 폴더로 다시 생성한다.

### 기존 기본 게임과의 호환 범위

현재 기본 PCK에는 토끼 그림, 전체 이미지 별칭 인덱스 및 일부 종별 보정 리소스가 남아 있다. 토끼 팩도 생성하지만 기존 클라이언트는 토끼를 기본 동물로 취급해 다운로드하지 않는다. 이 작업은 다운로드 산출물을 16종으로 나눈 것이며, 기존 기본 게임에서 유료 리소스를 제거하거나 토끼 다운로드 동작을 변경한 것은 아니다. 토끼까지 필수 다운로드로 전환하려면 별도의 기본 게임 재빌드와 로더/서버 manifest 동기화가 필요하다.

외부 팩은 이 기본 PCK의 이미지 인덱스와 함께 사용해야 한다. 출력 manifest는 배포 검토용이며 기본 PCK의 `assets/animal-packs.json`을 자동 교체하지 않는다. 새 서버 등록 시 기본 게임의 크기·해시와 일치해야 한다.

## 격리 headless 검증

```powershell
& 'C:\Users\rlagk\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' -X utf8 -B tools/verify_animal_packs.py --base 'C:\Users\rlagk\Documents\복슬복슬펫\0.33.0-small-preview\DesktopFriends.pck' --packs 'C:\Users\rlagk\Documents\복슬복슬펫\output\animal-packs-20261208' --work 'C:\Users\rlagk\Documents\복슬복슬펫\output\animal-packs-validation-20261208' --godot 'C:\Users\rlagk\Downloads\Godot_v4.7.2-stable_win64.exe\Godot_v4.7.2-stable_win64_console.exe'
```

새 검증 폴더를 작업 디렉터리와 `--path`로 사용하며 APPDATA/LOCALAPPDATA를 그 아래로 격리한다. 실제 사용자 저장을 읽지 않는다. 저장소 루트에서 `Godot --import`를 실행하지 않고, 저장소에서 `--animal-pack-dir`를 넘기지 않는다. 16종을 런타임의 `mount_verified`로 검사하고 잘못된 해시 거부, 이미지 디코드, 설치본 `commerce_access_test`를 확인한다. 권한 콜백을 지원하는 로더에서는 무권한 거부도 검사하며 구형 로더에서는 명시적으로 건너뛴다. 토끼만 검증 프로세스 메모리에 manifest 항목을 추가한다. 구매 권한은 테스트 콜백이며 실제 구매/인증 E2E나 화면 검수가 아니다. 로그 및 results.json은 검증 폴더에 저장한다. Windows 샌드박스의 인증서 저장소 읽기 오류는 오프라인 검사 결과와 분리하여 기록하며, 그 외 오류와 성공 표식 누락은 실패로 처리한다. 검증 프로세스는 `--quit-after 600`으로 자체 종료하도록 한다.

## 홈페이지 전용 전달

팩 PCK/ZIP은 비공개 저장소에 두고 홈페이지 인증 API `/api/game/pet-pack?animal=<id>` → `/api/game/pet-pack/file?animal=<id>`를 통해서만 제공한다. 서버는 구매 종별 권한을 확인하고 클라이언트는 크기·SHA256을 재확인한다. **공개 GitHub 저장소 및 GitHub Releases에 팩을 올리지 않는다.** 기본 게임과 팩을 합친 공개 ZIP도 만들지 않는다. 기존 공개 자산의 회수는 이 로컬 작업에 포함하지 않는다. 생성/검증 도구에는 업로드 기능이 없다.

주의: 이번 입력 설치본의 animal_pack_manager는 현재 저장소와 달리 권한 콜백이 없는 구형 구현이며 내장 manifest에는 과거 GitHub 다운로드 URL이 남아 있다. 팩 생성만으로 설치본의 다운로드 경로가 인증 API로 바뀌지 않는다. 홈페이지 전용 배포에는 현재 구매용 클라이언트와 서버를 별도로 검증해야 한다. 이 도구는 원본을 변경하지 않으므로 설치본을 자동 업그레이드하지 않는다.

## .gitignore 제안 (미적용)

```gitignore
*.pck
*.pck.r*
animal-packs/
animal-packs-*/
```

`builds/`는 이미 무시된다. 위 제안은 기존 추적 파일을 자동 해제하지 않는다. 다른 폴더명에 만든 ZIP은 별도로 확인해야 한다. 이 작업에서는 `.gitignore`를 수정하지 않는다.
