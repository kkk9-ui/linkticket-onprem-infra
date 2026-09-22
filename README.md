# LINKTICKET Django 스켈레톤

이 디렉터리는 "LINKTICKET 개발 기능 명세서 v2.0 (통합본)"(+ v2.3 수정본 반영)을 코드로
옮긴 **뼈대(skeleton)**다. 목적은 하나뿐이다:

> **모델/시리얼라이저/뷰/URL/서비스 함수의 이름을 이 저장소가 "정답"으로 고정한다.**
> 팀원 5명이 서로 다른 PC에서 서로 다른 AI 도구로 이어서 개발하더라도,
> 이 스켈레톤 위에 코드를 채워 넣는 이상 이름이 갈라질 수 없다.

명세서 문서(마크다운/Claude Docs)는 "설계 의도"를 설명하지만, AI에게 매번 새로 해석시키면
`member_id` vs `memberId` vs `user_id`, `hold_seat` vs `reserve_seat_temp` 같은 사소한
불일치가 반드시 발생한다. 이 스켈레톤은 그 해석 단계 자체를 없앤다.

## 팀 사용 규칙 (필독)

1. **이 스켈레톤을 그대로 공유 저장소(Git)에 커밋한다.** 브랜치를 나누더라도 이 구조는
   건드리지 않는다.
2. **어떤 AI 도구를 쓰든, 프롬프트에 반드시 다음을 포함시킨다.**
   > "아래는 우리 팀이 이미 확정한 Django 스켈레톤이다. 새로 설계하지 말고, 이 파일들의
   > 기존 클래스/함수/필드 이름과 시그니처를 그대로 사용해서 **내부 구현부만** 채워라.
   > 이름이 명세서와 다르면 반드시 스켈레톤 쪽을 따른다."
   그리고 채우려는 파일(예: `payments/services.py`)의 **현재 내용 전체**를 함께 붙여넣는다.
3. **함수 시그니처(인자 이름, 인자 순서, 반환 타입)를 바꾸지 않는다.** 시그니처를 바꿔야 할
   필요가 생기면, 개인 판단으로 바꾸지 말고 반드시 팀에 공유 후 이 스켈레톤과
   "네이밍 컨벤션 규칙" 문서를 함께 갱신한다.
4. **새 앱/모델/필드가 필요하면** 이 README와 네이밍 컨벤션 문서에 먼저 규칙을 추가하고,
   그 규칙에 맞춰 스켈레톤에 반영한 뒤 배포한다. "일단 로컬에서 편하게 이름 짓고 나중에
   맞춘다"는 방식은 금지한다 — 그 순간 팀 간 불일치가 시작된다.
5. **각 서비스 함수 docstring의 "참조: 명세서 X.X절"을 지우지 않는다.** 구현 중 명세서와
   충돌이 발견되면 그 자리에 `# TODO(spec-conflict): ...` 주석을 남기고 팀에 알린다.

## 앱 구조 및 담당 테이블

| 앱 (Django app) | 담당 DB 테이블 | 핵심 책임 |
|---|---|---|
| `accounts` | `member` | 인증(Custom User Model), 회원 CRUD, 권한(CUSTOMER/STAFF/ADMIN) |
| `catalog` | `performance`, `performance_schedule`, `seat` | 공연/회차/좌석 조회, Redis 기반 좌석 임시선점 |
| `reservations` | `reservation`, `reservation_seat` | 예매 생성/취소, 좌석-예매 매핑 |
| `payments` | `payment` | 결제 확정/환불 — 전체 트랜잭션의 오케스트레이션 허브 |
| `tickets` | `ticket` | QR 토큰 발급/해시/검표 |
| `coupons` | `coupon` | 쿠폰 검증/사용/환불 시 복원 |
| `events` | `event`, `event_reward`, `digital_collectible` | 사회공헌 이벤트, 리워드, Digital Collectible 발급 |
| `notices` | `notice` | 공지/이벤트/안내/점검 공지사항 (v2.3 `notice_type` 반영) |
| `common` | (테이블 없음) | 공통 예외, 응답 포맷, 권한, Redis 클라이언트/키 규칙 |

## 앱 간 의존 방향 (순환 참조 금지)

```
accounts ─┬─▶ catalog ─▶ reservations ─┬─▶ payments ──▶ tickets
          │                            ├─▶ tickets
          │                            └─▶ coupons
          ├─▶ events (accounts만 참조)
          └─▶ notices (accounts만 참조)
```

`payments/services.py`가 `catalog`, `reservations`, `tickets`, `coupons`의 서비스 함수를
호출하는 최상위 오케스트레이터다. **역방향 import(예: `tickets`가 `payments`를 import)는
금지** — 순환 참조가 발생한다. 새 의존성이 필요하면 먼저 이 다이어그램을 갱신한다.

## 실행 전 반드시 채워야 하는 것

이 스켈레톤은 **완성된 Django 프로젝트가 아니다.** `django-admin startapp`으로 각 앱을
생성한 뒤 아래 파일들을 이 스켈레톤 내용으로 덮어써야 한다. 의도적으로 포함하지 않은 것:

- `manage.py`, `config/settings.py`, `config/wsgi.py`, `config/asgi.py`
- 각 앱의 `__init__.py`, `apps.py`, `admin.py`, `migrations/`, `tests.py`
- `requirements.txt` (django, djangorestframework, redis, mysqlclient/PyMySQL 등)

### `settings.py`에 반드시 들어가야 하는 항목

```python
AUTH_USER_MODEL = "accounts.Member"

INSTALLED_APPS = [
    ...,
    "rest_framework",
    "accounts",
    "catalog",
    "reservations",
    "payments",
    "tickets",
    "coupons",
    "events",
    "notices",
]

REST_FRAMEWORK = {
    "EXCEPTION_HANDLER": "common.exception_handler.linkticket_exception_handler",
    "DEFAULT_AUTHENTICATION_CLASSES": [
        "rest_framework.authentication.SessionAuthentication",
        # 팀 확정 시 TokenAuthentication 또는 JWT로 교체
    ],
}

# WAS Zone(10.10.2.0/24) 내 was-redis(10.10.2.6) 참조.
# common/redis_client.py의 기본값과 반드시 일치시킬 것.
REDIS_URL = "redis://10.10.2.6:6379/0"

# DB Zone(10.10.1.0/24): db-master(10.10.1.2) / MaxScale은 WAS Zone(10.10.2.5)에서 프록시
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.mysql",
        "HOST": "10.10.2.5",  # was-maxscale 경유, db-master 직접 접속 금지
        "PORT": 3306,
        "NAME": "linkticket",
        # USER/PASSWORD는 Ansible Vault로 관리 (평문 커밋 금지)
    }
}
```

## 파일 트리

```
common/
  error_codes.py       공통 오류코드 상수 + STATUS_CODE_MAP
  exceptions.py         LinkTicketError 및 14개 서브클래스
  response.py           success_response / error_response
  exception_handler.py  DRF EXCEPTION_HANDLER
  permissions.py        IsAdmin / IsStaffOrAdmin / IsOwner
  redis_client.py        redis-py 클라이언트 싱글턴
  redis_keys.py          Redis 키 생성 함수 + TTL/제한값 상수

accounts/{models,serializers,views,urls}.py
catalog/{models,serializers,services,views,urls}.py
reservations/{models,serializers,services,views,urls}.py
payments/{models,serializers,services,views,urls}.py
tickets/{models,serializers,services,views,urls}.py
coupons/{models,serializers,services,views,urls}.py
events/{models,serializers,services,views,urls}.py
notices/{models,serializers,views,urls}.py

config/urls.py   루트 URLConf (/api/ 프리픽스, /admin-site/는 Django 기본 admin)
```

## 다음 단계

- [ ] `django-admin startapp`으로 8개 앱 생성 후 위 파일들로 덮어쓰기
- [ ] `settings.py` 작성 및 Ansible Vault로 DB/Redis 시크릿 분리
- [ ] 이 스켈레톤과 짝을 이루는 **"LINKTICKET 네이밍 컨벤션 규칙"** 문서(별도 산출물)를
      항상 함께 참조 — 함수 시그니처 표, 클래스 네이밍 규칙, URL name= 규칙이 이 코드와
      1:1로 매칭되어야 한다.
