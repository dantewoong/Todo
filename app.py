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


def load_todos():
    if DATA_FILE.exists():
        return json.loads(DATA_FILE.read_text(encoding="utf-8"))
    return []


def save_todos(todos):
    DATA_FILE.write_text(json.dumps(todos, ensure_ascii=False, indent=2), encoding="utf-8")


def add_todo(text, category):
    todos = st.session_state.todos
    todos.append({
        "id": str(uuid.uuid4()),
        "text": text,
        "category": category,
        "completed": False,
        "createdAt": datetime.now().isoformat(),
    })
    save_todos(todos)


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

# ── 페이지 설정 ─────────────────────────────────────────────
st.set_page_config(page_title="할 일 관리", page_icon="📋", layout="centered")

st.markdown("""
<style>
  /* 전체 배경 */
  .stApp { background: #F3F4F6; }

  /* 메인 컨테이너 너비 제한 */
  .block-container { max-width: 640px !important; padding-top: 2rem !important; }

  /* 헤더 카드 */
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
    transition: width 0.4s ease;
  }

  /* 카테고리 배지 */
  .badge {
    display: inline-block;
    font-size: 11px;
    font-weight: 600;
    padding: 2px 10px;
    border-radius: 99px;
  }

  /* 할 일 카드 */
  .todo-card {
    background: white;
    border-radius: 12px;
    padding: 12px 16px;
    margin-bottom: 8px;
    box-shadow: 0 1px 3px rgba(0,0,0,0.07);
    display: flex;
    align-items: center;
    gap: 12px;
  }
  .todo-text-done { text-decoration: line-through; color: #9CA3AF; }

  /* 빈 상태 */
  .empty-box {
    text-align: center;
    padding: 48px 24px;
    color: #9CA3AF;
    font-size: 14px;
    background: white;
    border-radius: 12px;
  }
  .empty-icon { font-size: 36px; display: block; margin-bottom: 8px; }

  /* 버튼 스타일 정리 */
  div[data-testid="stHorizontalBlock"] button { border-radius: 8px !important; }
</style>
""", unsafe_allow_html=True)


# ── 진행률 계산 ─────────────────────────────────────────────
todos = st.session_state.todos
total = len(todos)
done = sum(1 for t in todos if t["completed"])
pct = round((done / total) * 100) if total > 0 else 0

# ── 헤더 ────────────────────────────────────────────────────
st.markdown(f"""
<div class="header-card">
  <h1>📋 할 일 관리</h1>
  <div class="progress-text">{done} / {total} 완료 ({pct}%)</div>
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

tab_labels = [f"전체 {done}/{total}", cat_label("업무"), cat_label("개인"), cat_label("공부")]
tab_all, tab_work, tab_personal, tab_study = st.tabs(tab_labels)

TAB_MAP = {
    "전체": tab_all,
    "업무": tab_work,
    "개인": tab_personal,
    "공부": tab_study,
}

# ── 할 일 입력 ───────────────────────────────────────────────
with st.container():
    col1, col2, col3 = st.columns([5, 2, 1])
    with col1:
        new_text = st.text_input("할 일 입력", placeholder="할 일을 입력하세요...", label_visibility="collapsed", key="new_text_input")
    with col2:
        new_cat = st.selectbox("카테고리", ["업무", "개인", "공부"], label_visibility="collapsed", key="new_cat_select")
    with col3:
        if st.button("+ 추가", use_container_width=True, type="primary"):
            if new_text.strip():
                add_todo(new_text.strip(), new_cat)
                st.rerun()

# Enter 키로도 추가 가능하도록 form 없이 처리
if new_text and st.session_state.get("_last_input") != new_text:
    st.session_state["_last_input"] = new_text


# ── 할 일 목록 렌더 함수 ─────────────────────────────────────
def render_todos(filter_cat):
    filtered = [t for t in todos if filter_cat == "전체" or t["category"] == filter_cat]
    # 미완료 먼저, 완료 하단
    filtered.sort(key=lambda t: t["completed"])

    if not filtered:
        icon = "✅" if total == 0 else "🔍"
        msg = "할 일이 없습니다.<br>새로운 할 일을 추가해보세요." if total == 0 else f"<strong>{filter_cat}</strong> 카테고리에 할 일이 없습니다."
        st.markdown(f'<div class="empty-box"><span class="empty-icon">{icon}</span>{msg}</div>', unsafe_allow_html=True)
        return

    for todo in filtered:
        tid = todo["id"]
        color = CATEGORY_COLORS[todo["category"]]
        bg = CATEGORY_BG[todo["category"]]
        text_class = "todo-text-done" if todo["completed"] else ""

        col_check, col_text, col_badge, col_edit, col_del = st.columns([0.5, 5, 1.5, 0.8, 0.8])

        with col_check:
            checked = st.checkbox("", value=todo["completed"], key=f"chk_{tid}", label_visibility="collapsed")
            if checked != todo["completed"]:
                toggle_todo(tid)
                st.rerun()

        with col_text:
            if st.session_state.editing_id == tid:
                new_val = st.text_input("수정", value=todo["text"], key=f"edit_{tid}", label_visibility="collapsed")
            else:
                text_display = f'~~{todo["text"]}~~' if todo["completed"] else todo["text"]
                st.markdown(f'<span class="{text_class}" style="font-size:14px;line-height:2">{todo["text"]}</span>', unsafe_allow_html=True)

        with col_badge:
            st.markdown(
                f'<span class="badge" style="background:{bg};color:{color}">{todo["category"]}</span>',
                unsafe_allow_html=True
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
