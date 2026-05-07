# Atlassian MCP Server (Jira & Confluence)

이 프로젝트는 Gemini Enterprise와 같은 AI 에이전트가 **Jira**와 **Confluence**에 접근하여 업무를 자동화할 수 있도록 돕는 MCP(Model Context Protocol) 서버입니다.

기획서를 분석하여 Jira 티켓을 자동으로 생성하고, 업무 현황을 요약하여 컨플루언스에 게시하는 등의 복합적인 워크플로우를 수행할 수 있습니다.

---

## 🚀 주요 기능

### 1. Confluence (컨플루언스) 연동
* **`list_confluence_spaces`**: 컨플루언스의 모든 스페이스(공간) 목록 및 키(Key) 조회.
* **`search_confluence`**: 키워드 또는 CQL을 사용한 페이지 검색.
* **`get_confluence_page`**: 특정 페이지의 본문 내용(XHTML 스토리지 포맷) 조회.
* **`create_confluence_page`**: 특정 스페이스에 새로운 페이지 생성 (보고서 작성 등).

### 2. Jira (지라) 연동
* **`list_jira_projects`**: 지라의 모든 프로젝트 목록 및 키(Key) 조회.
* **`search_jira_issues`**: JQL을 사용한 이슈(티켓) 검색.
* **`get_jira_issue`**: 특정 이슈의 상세 정보(요약, 상태, 설명 등) 조회.
* **`create_jira_issue`**: 새로운 지라 티켓(Task, Bug 등) 생성.

---

## ⚙️ 환경 설정

프로젝트 루트에 `.env` 파일을 생성하고 아래와 같이 Atlassian 계정 정보를 입력합니다.

```text
JIRA_URL=https://여러분읜_도메인.atlassian.net
JIRA_EMAIL=여러분읜_아틀라시안_이메일
JIRA_API_TOKEN=발급받은_API_토큰
```

> [!IMPORTANT]
> API 토큰은 [Atlassian 계정 관리](https://id.atlassian.com/manage-profile/security/api-tokens)에서 생성할 수 있습니다.

---

## 💻 실행 및 배포 방법

### 1. 로컬에서 실행하기

의존성 패키지를 설치한 후 서버를 실행합니다.

```bash
# 패키지 설치
pip install -r requirements.txt

# 서버 실행
python server.py
```
서버가 정상적으로 실행되면 `http://0.0.0.0:8080/mcp` 경로로 접속이 가능해집니다.

### 2. Google Cloud Run에 배포하기

Gemini Enterprise에서 접근할 수 있도록 퍼블릭 URL을 제공하는 Cloud Run에 배포합니다.

```bash
gcloud run deploy slack-mcp-server \
  --source . \
  --set-env-vars JIRA_URL="https:// 여러분읜_도메인.atlassian.net",JIRA_EMAIL="여러분읜_이메일",JIRA_API_TOKEN="여러분읜_토큰"
```
*(배포가 완료되면 출력되는 `Service URL`을 복사해 둡니다.)*

---

## 🤖 Gemini Enterprise에서 사용하기

1. **데이터 스토어 등록**:
   * Gemini Enterprise 설정에서 새로운 데이터 스토어(MCP)를 추가합니다.
   * URL 입력란에 Cloud Run 배포 주소 뒤에 **/mcp**를 붙여서 입력합니다.
   * 예: `https://easy-work-mcp-server-xxxx.run.app/mcp`
   * 설명(Description) 란에는 서버의 역할을 영어로 적어줍니다. (아래 텍스트 복사)
     ```text
     This MCP server connects to Atlassian services (Jira and Confluence). It provides tools to read and search Confluence pages, and create new pages. It also includes tools to search, retrieve, and create Jira issues.
     ```

2. **활용 예시 프롬프트**:
   * **기획서 분석 및 티켓 생성**: *"컨플루언스에서 '카메라 개발 계획' 문서를 검색해서 읽은 뒤, 그 내용을 바탕으로 Jira에 티켓들을 생성해줘."*
   * **업무 현황 보고 및 게시**: *"Jira에서 오늘 완료된 티켓들을 가져와서 업무 현황 보고서를 작성해줘. 단, 컨플루언스에 바로 올리지 말고 나에게 먼저 초안을 보여주고 컨플루언스 공간 키(Space Key)를 물어봐줘. 내가 검토 후 승인하면 그때 컨플루언스에 올려줘."*
