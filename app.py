import streamlit as st
import json
import uuid
from datetime import datetime
from pathlib import Path

DATA_FILE = Path("todos.json")

CATEGORY_COLORS = {
    "업무": "#3B82F6",
    "개인": "#10B981",
    "공부": "#8B5CF6",
}

CATEGORY_BG = {
    "업무": "#EFF6FF",
    "개인": "#ECFDF5",
    "공부": "#F5F3FF",
}

# 키워드 기반 자동 카테고리 분류
KEYWORDS = {
    "업무": [
        "회의", "보고", "이메일", "출근", "퇴근", "프로젝트", "미팅", "발표",
        "기획", "마감", "고객", "계약", "출장", "협의", "작업", "개발", "코드",
        "리뷰", "배포", "슬랙", "업무", "야근", "보고서", "제안서", "팀장",
        "상사", "동료", "직장", "사무", "결재", "승인", "피드백", "일정",
    ],
    "공부": [
        "공부", "책", "독서", "강의", "학습", "과제", "시험", "노트", "복습",
        "수업", "영어", "코딩", "알고리즘", "자격증", "연구", "강좌", "튜토리얼",
        "읽기", "문제", "풀기", "외우기", "암기", "정리", "요약", "스터디",
        "학원", "교재", "인강", "온라인 강의",
    ],
    "개인": [
        "운동", "청소", "쇼핑", "약속", "병원", "여행", "식사", "요리", "친구",
        "가족", "취미", "영화", "산책", "헬스", "마트", "세탁", "휴식", "게임",
        "드라마", "유튜브", "넷플릭스", "저녁", "점심", "아침", "장보기",
        "약", "진료", "데이트", "생일",
    ],
}


def detect_category(text: str) -> tuple[str, bool]:
    """키워드 매칭으로 카테고리를 감지. (감지된 카테고리, 감지 여부) 반환"""
    scores = {cat: 0 for cat in KEYWORDS}
    for cat, words in KEYWORDS.items():
        for word in words:
            if word in text:
                scores[cat] += len(word)  # 긴 키워드일수록 가중치 높음
    best = max(scores, key=lambda c: scores[c])
    if scores[best] > 0:
        return best, True
    return "업무", False  # 감지 실패 시 기본값


def load_todos():
    if DATA_FILE.exists():
        return json.loads(DATA_FILE.read_text(encoding="utf-8"))
    return []


def save_todos(todos):
    DATA_FILE.write_text(json.dumps(todos, ensure_ascii=False, indent=2), encoding="utf-8")


def add_todo(text, category):
    st.session_state.todos.append({
        "id": str(uuid.uuid4()),
        "text": text,
        "category": category,
        "completed": False,
        "createdAt": datetime.now().isoformat(),
    })
    save_todos(st.session_state.todos)


def delete_todo(todo_id):
    st.session_state.todos = [t for t in st.session_state.todos if t["id"] != todo_id]
    save_todos(st.session_state.todos)


def toggle_todo(todo_id):
    for t in st.session_state.todos:
        if t["id"] == todo_id:
            t["completed"] = not t["completed"]
            break
    save_todos(st.session_state.todos)


def update_todo_text(todo_id, new_text):
    for t in st.session_state.todos:
        if t["id"] == todo_id and new_text.strip():
            t["text"] = new_text.strip()
            break
    save_todos(st.session_state.todos)


# ── 초기화 ──────────────────────────────────────────────────
if "todos" not in st.session_state:
    st.session_state.todos = load_todos()
if "editing_id" not in st.session_state:
    st.session_state.editing_id = None
if "last_detected" not in st.session_state:
    st.session_state.last_detected = None  # (text, category) 마지막 감지 결과

# ── 페이지 설정 ─────────────────────────────────────────────
st.set_page_config(page_title="할 일 관리", page_icon="📋", layout="centered")

st.markdown("""
<style>
  .stApp { background: #F3F4F6; }
  .block-container { max-width: 640px !important; padding-top: 2rem !important; }

  .header-card {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    border-radius: 16px;
    padding: 24px 28px 20px;
    color: white;
    margin-bottom: 16px;
  }
  .header-card h1 { font-size: 22px; font-weight: 700; margin: 0 0 12px; }
  .header-card .progress-text { font-size: 13px; opacity: 0.9; margin-bottom: 8px; }
  .progress-wrap {
    background: rgba(255,255,255,0.25);
    border-radius: 99px;
    height: 8px;
  }
  .progress-fill {
    background: white;
    border-radius: 99px;
    height: 8px;
  }

  .badge {
    display: inline-block;
    font-size: 11px;
    font-weight: 600;
    padding: 2px 10px;
    border-radius: 99px;
  }
  .auto-badge {
    display: inline-block;
    font-size: 11px;
    padding: 3px 10px;
    border-radius: 99px;
    background: #FEF3C7;
    color: #92400E;
    font-weight: 600;
  }
  .todo-text-done { text-decoration: line-through; color: #9CA3AF; }

  .empty-box {
    text-align: center;
    padding: 48px 24px;
    color: #9CA3AF;
    font-size: 14px;
    background: white;
    border-radius: 12px;
  }
  .empty-icon { font-size: 36px; display: block; margin-bottom: 8px; }

  /* form 안 버튼 여백 제거 */
  div[data-testid="stForm"] { border: none !important; padding: 0 !important; }
</style>
""", unsafe_allow_html=True)


# ── 진행률 계산 ─────────────────────────────────────────────
todos = st.session_state.todos
total = len(todos)
done_count = sum(1 for t in todos if t["completed"])
pct = round((done_count / total) * 100) if total > 0 else 0

# ── 헤더 ────────────────────────────────────────────────────
st.markdown(f"""
<div class="header-card">
  <h1>📋 할 일 관리</h1>
  <div class="progress-text">{done_count} / {total} 완료 ({pct}%)</div>
  <div class="progress-wrap">
    <div class="progress-fill" style="width:{pct}%"></div>
  </div>
</div>
""", unsafe_allow_html=True)


# ── 카테고리 탭 ─────────────────────────────────────────────
def cat_label(cat):
    items = [t for t in todos if t["category"] == cat]
    d = sum(1 for t in items if t["completed"])
    return f"{cat} {d}/{len(items)}"

tab_labels = [f"전체 {done_count}/{total}", cat_label("업무"), cat_label("개인"), cat_label("공부")]
tab_all, tab_work, tab_personal, tab_study = st.tabs(tab_labels)

TAB_MAP = {"전체": tab_all, "업무": tab_work, "개인": tab_personal, "공부": tab_study}


# ── 할 일 입력 (st.form으로 Enter 버그 수정) ──────────────────
with st.form("add_form", clear_on_submit=True):
    col1, col2, col3 = st.columns([5, 2, 1.2])
    with col1:
        new_text = st.text_input(
            "할 일 입력",
            placeholder="할 일을 입력하세요...",
            label_visibility="collapsed",
        )
    with col2:
        auto_detect = st.checkbox("✨ 자동 분류", value=True, help="키워드로 카테고리를 자동 감지합니다")
    with col3:
        submitted = st.form_submit_button("+ 추가", use_container_width=True, type="primary")

    if submitted and new_text.strip():
        text = new_text.strip()
        if auto_detect:
            category, detected = detect_category(text)
            st.session_state.last_detected = (text, category, detected)
        else:
            category = "업무"
            st.session_state.last_detected = None
        add_todo(text, category)
        st.rerun()

# 자동 감지 결과 알림 (폼 바깥에서 표시)
if st.session_state.last_detected:
    text_shown, cat_shown, was_detected = st.session_state.last_detected
    if was_detected:
        color = CATEGORY_COLORS[cat_shown]
        bg = CATEGORY_BG[cat_shown]
        st.markdown(
            f'<div style="font-size:12px;color:#6B7280;margin-bottom:4px">'
            f'✨ <b>"{text_shown}"</b> → '
            f'<span class="badge" style="background:{bg};color:{color}">{cat_shown}</span> 으로 자동 분류됐어요</div>',
            unsafe_allow_html=True,
        )
    st.session_state.last_detected = None


# ── 할 일 목록 렌더 함수 ─────────────────────────────────────
def render_todos(filter_cat):
    filtered = [t for t in todos if filter_cat == "전체" or t["category"] == filter_cat]
    filtered.sort(key=lambda t: t["completed"])

    if not filtered:
        icon = "✅" if total == 0 else "🔍"
        msg = ("할 일이 없습니다.<br>새로운 할 일을 추가해보세요."
               if total == 0
               else f"<b>{filter_cat}</b> 카테고리에 할 일이 없습니다.")
        st.markdown(f'<div class="empty-box"><span class="empty-icon">{icon}</span>{msg}</div>',
                    unsafe_allow_html=True)
        return

    for todo in filtered:
        tid = todo["id"]
        color = CATEGORY_COLORS[todo["category"]]
        bg = CATEGORY_BG[todo["category"]]

        col_check, col_text, col_badge, col_edit, col_del = st.columns([0.5, 5, 1.5, 0.8, 0.8])

        with col_check:
            checked = st.checkbox("", value=todo["completed"], key=f"chk_{tid}",
                                  label_visibility="collapsed")
            if checked != todo["completed"]:
                toggle_todo(tid)
                st.rerun()

        with col_text:
            if st.session_state.editing_id == tid:
                new_val = st.text_input("수정", value=todo["text"], key=f"edit_{tid}",
                                        label_visibility="collapsed")
            else:
                text_class = "todo-text-done" if todo["completed"] else ""
                st.markdown(
                    f'<span class="{text_class}" style="font-size:14px;line-height:2.2">'
                    f'{todo["text"]}</span>',
                    unsafe_allow_html=True,
                )

        with col_badge:
            st.markdown(
                f'<span class="badge" style="background:{bg};color:{color}">'
                f'{todo["category"]}</span>',
                unsafe_allow_html=True,
            )

        with col_edit:
            if st.session_state.editing_id == tid:
                if st.button("저장", key=f"save_{tid}", use_container_width=True):
                    update_todo_text(tid, new_val)
                    st.session_state.editing_id = None
                    st.rerun()
            else:
                if not todo["completed"]:
                    if st.button("✏️", key=f"edit_btn_{tid}", use_container_width=True):
                        st.session_state.editing_id = tid
                        st.rerun()

        with col_del:
            if st.button("🗑", key=f"del_{tid}", use_container_width=True):
                delete_todo(tid)
                if st.session_state.editing_id == tid:
                    st.session_state.editing_id = None
                st.rerun()


# ── 탭별 렌더링 ──────────────────────────────────────────────
for cat, tab in TAB_MAP.items():
    with tab:
        render_todos(cat)
