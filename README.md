# 📊 종로구 상권 분석 대시보드

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-000000?style=for-the-badge&logo=flask&logoColor=white)
![Oracle](https://img.shields.io/badge/Oracle-F80000?style=for-the-badge&logo=oracle&logoColor=white)
![HTML5](https://img.shields.io/badge/HTML5-E34F26?style=for-the-badge&logo=html5&logoColor=white)
![CSS3](https://img.shields.io/badge/CSS3-1572B6?style=for-the-badge&logo=css3&logoColor=white)

## ✨ 프로젝트 개요

이 프로젝트는 Python Flask 웹 애플리케이션으로, 종로구의 음식점 데이터를 기반으로 최적의 창업 입지를 추천하는 대시보드입니다. 사용자의 다양한 조건(업종, 연도, 고객층, 예산)에 맞춰 실시간으로 SQL 쿼리를 생성하고, 결과를 시각화하여 보여줍니다.

---

## 🛠️ 주요 기능

-   **동적 필터링**: 음식점 대분류에 따라 상세 업태 목록을 API 호출로 가져옵니다.
-   **다중 기준 분석**: 유동인구, 임대료, 경쟁 업체 수를 복합적으로 고려하여 최적의 지역을 추천합니다.
-   **유연한 SQL**: 사용자의 선택(예: `가성비` vs `유동인구`)에 따라 SQL 쿼리의 우선순위(`ORDER BY`)가 동적으로 변경됩니다.
-   **통합 데이터 조회**: '전체' 카테고리 선택 시 `UNION ALL`을 사용하여 여러 테이블의 데이터를 통합 조회합니다.
-   **SQL 놀이터**: 데이터베이스에 직접 `SELECT` 쿼리를 실행해볼 수 있는 안전한 환경을 제공합니다. (보안을 위해 `SELECT`만 허용)

---

## ⚙️ 시작하기

### 📋 사전 준비

1.  **Python 3.x** 설치
2.  **Oracle Database** 접속 정보 준비 (사용자, 비밀번호, DSN)
3.  **Oracle Instant Client** 설치 및 경로 설정 (Windows 환경의 경우 `app.py`에 경로를 지정)
4.  `queries.py` 파일에 `GET_TYPES_SQL` 및 `ANALYSIS_SQL_TEMPLATE` 정의

### 📦 의존성 설치

`requirements.txt` 파일에 필요한 라이브러리를 명시한 후 설치합니다.

```bash
pip install flask oracledb
```
<img width="700" height="715" alt="image" src="https://github.com/user-attachments/assets/91cbf879-7dcd-41c7-ac6a-954034874bf4" />
