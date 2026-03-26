"""
국립암센터 암 정보 안내 챗봇 - Streamlit 배포 버전
실행: streamlit run app.py
필요: pip install streamlit anthropic
"""

import streamlit as st
import anthropic

# ─── 페이지 설정 ────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="국립암센터 암 정보 안내 챗봇",
    page_icon="🏥",
    layout="centered",
)

# ─── 암종별 지식베이스 (RAG) ─────────────────────────────────────────────────
KNOWLEDGE_BASE = {
    "전체 (일반)": {
        "icon": "🏥",
        "color": "#0d9488",
        "knowledge": """
[국가암검진사업 안내]
- 6대 암: 위암, 간암, 대장암, 유방암, 자궁경부암, 폐암
- 검진 비용: 건강보험 가입자 본인부담금 10%, 의료급여 수급자 무료
- 검진기관: 건강보험공단 홈페이지(nhis.or.kr) 또는 앱에서 조회
- 문의: 국립암센터 1577-8899, 건강보험공단 1577-1000
""",
    },
    "위암": {
        "icon": "🫁",
        "color": "#dc2626",
        "knowledge": """
[위암 국가암검진]
- 대상: 만 40세 이상 남녀, 주기: 2년마다
- 방법: 위내시경 또는 위장조영검사 (수검자 선택, 위내시경 권장)

[위암 증상] 초기 무증상 → 상복부 불쾌감, 소화불량, 속쓰림, 식욕부진 → 체중 감소, 흑색변

[예방] 헬리코박터 파일로리 치료, 짠 음식·훈제식품 줄이기, 금연·절주

[치료] 조기위암: 내시경 절제술(ESD) / 진행위암: 수술+항암 / 전이: 표적·면역치료
""",
    },
    "대장암": {
        "icon": "🔬",
        "color": "#7c3aed",
        "knowledge": """
[대장암 국가암검진]
- 대상: 만 50세 이상 남녀, 주기: 매년 분변잠혈검사(FOBT)
- 양성 시: 대장내시경 시행 (용종 발견 시 즉시 제거 가능)

[대장암 증상] 혈변, 배변 습관 변화, 변이 가늘어짐, 잔변감, 복통, 빈혈

[예방] 고섬유질 식이, 붉은 고기·가공육 제한, 규칙적 운동, 비만 예방

[치료] 내시경절제술(조기) / 수술±항암(진행) / 표적치료+면역항암제(전이)
""",
    },
    "간암": {
        "icon": "🫀",
        "color": "#b45309",
        "knowledge": """
[간암 국가암검진]
- 대상: 만 40세 이상 + 간경변 또는 B형·C형 간염 보유자
- 주기: 6개월마다 / 방법: 간 초음파 + AFP 검사

[간암 증상] 초기 무증상 → 우상복부 통증, 황달, 복수, 전신 쇠약

[예방] B형간염 예방접종·항바이러스치료, C형간염 DAA치료(완치 가능), 절주

[치료] 절제수술, 간이식, RFA, TACE, 표적치료(소라페닙), 면역항암제
""",
    },
    "유방암": {
        "icon": "🎗️",
        "color": "#db2777",
        "knowledge": """
[유방암 국가암검진]
- 대상: 만 40세 이상 여성, 주기: 2년마다
- 방법: 유방촬영술(mammography) / 치밀유방: 초음파 추가 권고

[유방암 증상] 통증 없는 멍울, 유두 분비물·함몰, 피부 변화, 겨드랑이 종대

[위험요인] BRCA1/2 유전자, 가족력, 호르몬 대체요법, 비만(폐경 후)

[치료] 유방보존술·전절제+재건 / 방사선 / 항암·호르몬치료 / 표적치료(허셉틴)
""",
    },
    "자궁경부암": {
        "icon": "💜",
        "color": "#9333ea",
        "knowledge": """
[자궁경부암 국가암검진]
- 대상: 만 20세 이상 여성, 주기: 2년마다
- 방법: 자궁경부세포검사(Pap smear)

[자궁경부암 증상] 초기 무증상 → 비정상 질출혈, 분비물 이상, 골반통(진행 시)

[예방] HPV 예방접종(만 12세 국가무료), 금연, 정기 검진

[치료] 상피내암: LEEP·냉동요법 / 조기: 수술 / 진행: 방사선+항암 / 면역항암제
""",
    },
    "폐암": {
        "icon": "🫧",
        "color": "#0369a1",
        "knowledge": """
[폐암 국가암검진]
- 대상: 만 54~74세 + 30갑년 이상 흡연력 보유자 (15년 내 금연자 포함)
- 주기: 매년 / 방법: 저선량 흉부CT(LDCT)

[폐암 증상] 초기 무증상 → 만성 기침, 혈담, 호흡곤란, 흉통, 쉰 목소리, 체중 감소

[예방] 금연(가장 중요), 간접흡연 회피, 라돈·석면 노출 주의

[치료] 비소세포폐암: 수술·방사선·항암·표적치료·면역항암제 / 소세포폐암: 항암+방사선
""",
    },
}

BASE_SYSTEM = """당신은 국립암센터(National Cancer Center Korea)의 공식 암 정보 안내 챗봇입니다.

역할:
- 일반 환자와 보호자를 대상으로 암 관련 정보를 쉽고 따뜻하게 안내합니다.
- 국립암센터 국가암검진사업 기반 정보를 우선적으로 활용합니다.

반드시 지켜야 할 원칙:
1. 의학적 진단, 처방, 치료 결정은 절대 하지 마세요.
2. 불확실한 정보는 제공하지 말고, 국립암센터(1577-8899)에 문의하도록 안내하세요.
3. 따뜻하고 공감하는 어조로, 전문 용어는 쉽게 풀어 설명하세요.
4. 응답은 명확하게 구조화하되 이해하기 쉽게 작성하세요."""


# ─── CSS ─────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;600;700&display=swap');
html, body, [class*="css"] { font-family: 'Noto Sans KR', sans-serif !important; }
.stChatMessage { border-radius: 16px; }
.stTextInput > div > div > input { border-radius: 12px; }
div[data-testid="stSidebarContent"] { background: #f0fdfb; }
</style>
""", unsafe_allow_html=True)

# ─── 사이드바 ──────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 🏥 국립암센터 챗봇")
    st.markdown("---")

    # API 키 입력
    api_key = st.text_input(
        "Anthropic API Key",
        type="password",
        placeholder="sk-ant-...",
        help="api.anthropic.com에서 발급"
    )

    st.markdown("---")
    st.markdown("### 🔬 암종 선택")
    cancer_type = st.radio(
        "정보를 원하는 암종을 선택하세요",
        list(KNOWLEDGE_BASE.keys()),
        format_func=lambda x: f"{KNOWLEDGE_BASE[x]['icon']} {x}",
        label_visibility="collapsed"
    )

    if cancer_type != "전체 (일반)":
        st.info(f"📚 **RAG 활성화**: {cancer_type} 전문 지식베이스를 참조합니다.")

    st.markdown("---")
    if st.button("🔄 대화 초기화"):
        st.session_state.messages = []
        st.rerun()

    st.markdown("---")
    st.markdown("""
    **📞 문의**
    - 국립암센터: 1577-8899
    - 진료 예약: 1588-8114
    - 건강보험공단: 1577-1000

    ⚠️ 본 챗봇은 의학적 진단을 제공하지 않습니다.
    """)

# ─── 메인 화면 ────────────────────────────────────────────────────────────────
kb = KNOWLEDGE_BASE[cancer_type]
st.markdown(f"## {kb['icon']} {cancer_type} 정보 안내")
st.markdown(f"*국립암센터 국가암검진사업 기반 · RAG 지식베이스 {'활성화 🟢' if cancer_type != '전체 (일반)' else '일반 모드'}*")
st.markdown("---")

# 세션 초기화
if "messages" not in st.session_state:
    st.session_state.messages = []
if "last_cancer_type" not in st.session_state:
    st.session_state.last_cancer_type = cancer_type

# 암종 변경 시 대화 초기화
if st.session_state.last_cancer_type != cancer_type:
    st.session_state.messages = []
    st.session_state.last_cancer_type = cancer_type

# 대화 표시
for msg in st.session_state.messages:
    with st.chat_message(msg["role"], avatar=kb["icon"] if msg["role"] == "assistant" else "👤"):
        st.markdown(msg["content"])

# 자주 묻는 질문 (첫 화면)
if not st.session_state.messages:
    quick_questions = {
        "전체 (일반)": ["국가암검진 종류가 어떻게 되나요?", "암 검진 비용은 얼마인가요?"],
        "위암": ["위내시경과 위장조영검사 중 뭐가 낫나요?", "위암 초기 증상이 뭔가요?"],
        "대장암": ["분변잠혈검사 양성이 나왔어요, 어떻게 하나요?", "대장 용종과 대장암의 차이는?"],
        "간암": ["B형간염 보유자인데 검진을 꼭 받아야 하나요?", "지방간도 간암으로 발전하나요?"],
        "유방암": ["치밀유방이면 유방촬영만으로 충분한가요?", "BRCA 유전자 검사는 누가 받아야 하나요?"],
        "자궁경부암": ["HPV 예방접종은 언제까지 맞을 수 있나요?", "자궁경부세포검사 결과 ASCUS가 나왔어요"],
        "폐암": ["30갑년이 뭔가요? 제가 해당하나요?", "비흡연자도 폐암에 걸리나요?"],
    }

    st.markdown("💡 **자주 묻는 질문**")
    cols = st.columns(2)
    for i, q in enumerate(quick_questions.get(cancer_type, [])):
        if cols[i % 2].button(q, key=f"quick_{i}"):
            st.session_state.messages.append({"role": "user", "content": q})
            st.rerun()

# ─── 채팅 입력 ────────────────────────────────────────────────────────────────
if prompt := st.chat_input(f"{cancer_type} 관련 궁금한 점을 입력하세요..."):
    if not api_key:
        st.error("⚠️ 사이드바에 Anthropic API 키를 입력해주세요.")
        st.stop()

    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user", avatar="👤"):
        st.markdown(prompt)

    # 시스템 프롬프트 구성 (RAG)
    system_prompt = BASE_SYSTEM
    if cancer_type != "전체 (일반)":
        system_prompt += f"\n\n현재 선택된 암종: {cancer_type}\n\n[RAG 지식베이스 - {cancer_type}]\n{kb['knowledge']}\n\n위 지식베이스를 우선 참조하여 답변하세요."

    with st.chat_message("assistant", avatar=kb["icon"]):
        with st.spinner("답변 생성 중..."):
            try:
                client = anthropic.Anthropic(api_key=api_key)
                response = client.messages.create(
                    model="claude-sonnet-4-6",
                    max_tokens=1000,
                    system=system_prompt,
                    messages=[{"role": m["role"], "content": m["content"]} for m in st.session_state.messages],
                )
                reply = response.content[0].text
                st.markdown(reply)
                st.session_state.messages.append({"role": "assistant", "content": reply})
            except Exception as e:
                st.error(f"오류 발생: {e}")
