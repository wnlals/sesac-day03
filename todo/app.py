from __future__ import annotations

import calendar
import html
import sqlite3
from datetime import date
from pathlib import Path

import streamlit as st


APP_DIR = Path(__file__).resolve().parent
DB_PATH = APP_DIR / "todos.db"
KOREAN_WEEKDAYS = ("월", "화", "수", "목", "금", "토", "일")

st.set_page_config(page_title="할 일", page_icon="✅", layout="wide")


def connect_db() -> sqlite3.Connection:
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def initialize_db() -> None:
    with connect_db() as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS todos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                due_date TEXT NOT NULL,
                completed INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
            """
        )


def fetch_todos(day: date | None = None) -> list[sqlite3.Row]:
    with connect_db() as connection:
        if day is None:
            return list(connection.execute("SELECT * FROM todos ORDER BY id"))
        return list(
            connection.execute(
                "SELECT * FROM todos WHERE due_date = ? ORDER BY id", (day.isoformat(),)
            )
        )


def set_selected_day(day: date) -> None:
    st.session_state.selected_day = day.isoformat()
    st.session_state.calendar_month = day.replace(day=1).isoformat()


def change_month(offset: int) -> None:
    current = date.fromisoformat(st.session_state.calendar_month)
    month_index = current.year * 12 + current.month - 1 + offset
    year, month_zero_based = divmod(month_index, 12)
    st.session_state.calendar_month = date(year, month_zero_based + 1, 1).isoformat()


def update_completion(todo_id: int, key: str) -> None:
    completed = int(st.session_state[key])
    with connect_db() as connection:
        connection.execute("UPDATE todos SET completed = ? WHERE id = ?", (completed, todo_id))


def create_todo(title: str, due_day: date) -> None:
    with connect_db() as connection:
        connection.execute(
            "INSERT INTO todos (title, due_date) VALUES (?, ?)",
            (title, due_day.isoformat()),
        )


def update_todo(todo_id: int, title: str, due_day: date) -> None:
    with connect_db() as connection:
        connection.execute(
            "UPDATE todos SET title = ?, due_date = ? WHERE id = ?",
            (title, due_day.isoformat(), todo_id),
        )


def delete_todo(todo_id: int) -> None:
    with connect_db() as connection:
        connection.execute("DELETE FROM todos WHERE id = ?", (todo_id,))


initialize_db()

today = date.today()
if "selected_day" not in st.session_state:
    st.session_state.selected_day = today.isoformat()
if "calendar_month" not in st.session_state:
    st.session_state.calendar_month = today.replace(day=1).isoformat()
if "add_form_version" not in st.session_state:
    st.session_state.add_form_version = 0
if "edit_version" not in st.session_state:
    st.session_state.edit_version = 0

selected_day = date.fromisoformat(st.session_state.selected_day)
calendar_month = date.fromisoformat(st.session_state.calendar_month)

st.markdown(
    """
    <style>
      html, body, [data-testid="stAppViewContainer"], [data-testid="stMarkdownContainer"] {
        color: #202a36;
      }
      [data-testid="stWidgetLabel"] { color: #202a36 !important; }
      div[data-testid="stButton"] > button {
        white-space: pre-wrap;
        height: auto;
        min-height: 2.7rem;
        padding: .3rem .15rem;
        line-height: 1.2;
      }
      div[data-testid="stButton"] > button p {
        white-space: pre-wrap !important;
        overflow: visible !important;
        text-overflow: clip !important;
        line-height: 1.2;
        margin: 0;
      }
      div[data-testid="stButton"] > button[kind="secondary"] { color: #243247; }
      .todo-title { white-space: pre-wrap; overflow-wrap: anywhere; padding-top: .35rem; }
      .todo-done { color: #7b8794; text-decoration: line-through; }
      .day-heading { text-align: center; font-weight: 700; padding: .35rem 0; }
      .calendar-caption { color: #526172; font-size: .85rem; }
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("할 일")

title_key = f"new_title_{st.session_state.add_form_version}"
due_key = f"new_due_{selected_day.isoformat()}"
with st.form("add_todo_form", clear_on_submit=False):
    title_col, date_col, button_col = st.columns([5, 2, 1])
    with title_col:
        new_title = st.text_input("할 일 제목", key=title_key, placeholder="할 일을 적어 주세요")
    with date_col:
        new_due_day = st.date_input("마감 날짜", value=selected_day, key=due_key)
    with button_col:
        st.markdown("<div style='height: 1.72rem'></div>", unsafe_allow_html=True)
        add_clicked = st.form_submit_button("추가", use_container_width=True)

if add_clicked:
    clean_title = new_title.strip()
    if not clean_title:
        st.warning("할 일 제목을 적어 주세요.")
    else:
        create_todo(clean_title, new_due_day)
        set_selected_day(new_due_day)
        st.session_state.add_form_version += 1
        st.rerun()

selected_day = date.fromisoformat(st.session_state.selected_day)
calendar_month = date.fromisoformat(st.session_state.calendar_month)
all_todos = fetch_todos()
todo_counts: dict[str, int] = {}
for todo in all_todos:
    due = todo["due_date"]
    todo_counts[due] = todo_counts.get(due, 0) + 1

calendar_col, list_col = st.columns([1.35, 1], gap="large")
with calendar_col:
    nav_left, month_label, nav_today, nav_right = st.columns([2, 3.3, 1.3, 2])
    with nav_left:
        if st.button("이전 달", use_container_width=True):
            change_month(-1)
            st.rerun()
    with month_label:
        st.markdown(
            f"<h3 style='text-align:center;margin:.2rem 0'>{calendar_month.year}년 {calendar_month.month}월</h3>",
            unsafe_allow_html=True,
        )
    with nav_today:
        if st.button("오늘", use_container_width=True):
            set_selected_day(today)
            st.rerun()
    with nav_right:
        if st.button("다음 달", use_container_width=True):
            change_month(1)
            st.rerun()

    weekday_cols = st.columns(7, gap="small")
    for index, weekday in enumerate(("일", "월", "화", "수", "목", "금", "토")):
        weekday_cols[index].markdown(f"<div class='day-heading'>{weekday}</div>", unsafe_allow_html=True)

    month_grid = calendar.Calendar(firstweekday=6).monthdayscalendar(
        calendar_month.year, calendar_month.month
    )
    for week in month_grid:
        week_cols = st.columns(7, gap="small")
        for index, day_number in enumerate(week):
            if not day_number:
                week_cols[index].markdown("&nbsp;", unsafe_allow_html=True)
                continue
            current_day = date(calendar_month.year, calendar_month.month, day_number)
            iso_day = current_day.isoformat()
            labels = [str(day_number)]
            if current_day == today:
                labels.append("오늘")
            if todo_counts.get(iso_day, 0):
                labels.append(f"{todo_counts[iso_day]}개")
            is_selected = iso_day == st.session_state.selected_day
            button_type = "primary" if is_selected else "secondary"
            if week_cols[index].button(
                "\n".join(labels),
                key=f"calendar_{iso_day}",
                type=button_type,
                use_container_width=True,
            ):
                set_selected_day(current_day)
                st.rerun()

with list_col:
    selected_day = date.fromisoformat(st.session_state.selected_day)
    weekday = KOREAN_WEEKDAYS[selected_day.weekday()]
    st.subheader(f"{selected_day.month}월 {selected_day.day}일({weekday}) 할 일")
    day_todos = fetch_todos(selected_day)
    completed_count = sum(int(todo["completed"]) for todo in day_todos)
    st.caption(f"완료 {completed_count}개 / 전체 {len(day_todos)}개")
    view = st.selectbox("보기", ("전체", "진행 중", "완료"), key="todo_view")

    if not day_todos:
        st.info("이 날짜에는 할 일이 없습니다.")
    else:
        visible_todos = [
            todo
            for todo in day_todos
            if view == "전체"
            or (view == "진행 중" and not todo["completed"])
            or (view == "완료" and todo["completed"])
        ]
        if not visible_todos:
            if view == "진행 중":
                st.info("진행 중인 할 일이 없습니다.")
            elif view == "완료":
                st.info("완료한 할 일이 없습니다.")
        for todo in visible_todos:
            todo_id = int(todo["id"])
            checkbox_key = f"completed_{todo_id}"
            st.session_state[checkbox_key] = bool(todo["completed"])
            row = st.container(border=True)
            with row:
                check_col, text_col, edit_col, delete_col = st.columns([0.55, 5.45, 1.2, 1.2])
                check_col.checkbox(
                    "완료",
                    key=checkbox_key,
                    label_visibility="collapsed",
                    on_change=update_completion,
                    args=(todo_id, checkbox_key),
                )
                title_class = "todo-title todo-done" if todo["completed"] else "todo-title"
                text_col.markdown(
                    f"<div class='{title_class}'>{html.escape(todo['title'])}</div>",
                    unsafe_allow_html=True,
                )
                if edit_col.button("수정", key=f"edit_{todo_id}", use_container_width=True):
                    st.session_state.edit_id = todo_id
                    st.session_state.edit_version += 1
                    st.rerun()
                if delete_col.button("삭제", key=f"delete_{todo_id}", use_container_width=True):
                    st.session_state.delete_id = todo_id
                    st.rerun()


if st.session_state.get("edit_id") is not None:
    edit_id = int(st.session_state.edit_id)
    current_todo = next((item for item in fetch_todos() if int(item["id"]) == edit_id), None)
    if current_todo is None:
        del st.session_state.edit_id
        st.rerun()

    @st.dialog("할 일 수정")
    def edit_dialog(todo: sqlite3.Row) -> None:
        version = st.session_state.edit_version
        edit_title_key = f"edit_title_{todo['id']}_{version}"
        edit_date_key = f"edit_date_{todo['id']}_{version}"
        edited_title = st.text_input("할 일 제목", value=todo["title"], key=edit_title_key)
        edited_day = st.date_input(
            "마감 날짜", value=date.fromisoformat(todo["due_date"]), key=edit_date_key
        )
        save_col, cancel_col = st.columns(2)
        if save_col.button("저장", key="save_edit", use_container_width=True):
            clean_title = edited_title.strip()
            if not clean_title:
                st.warning("할 일 제목을 적어 주세요.")
            else:
                update_todo(int(todo["id"]), clean_title, edited_day)
                st.session_state.edit_id = None
                set_selected_day(edited_day)
                st.rerun()
        if cancel_col.button("취소", key="cancel_edit", use_container_width=True):
            st.session_state.edit_id = None
            st.rerun()

    edit_dialog(current_todo)


if st.session_state.get("delete_id") is not None:
    delete_id = int(st.session_state.delete_id)
    current_todo = next((item for item in fetch_todos() if int(item["id"]) == delete_id), None)
    if current_todo is None:
        del st.session_state.delete_id
        st.rerun()

    @st.dialog("할 일 삭제")
    def delete_dialog(todo: sqlite3.Row) -> None:
        st.write("이 할 일을 삭제할까요?")
        st.write(todo["title"])
        delete_col, cancel_col = st.columns(2)
        if delete_col.button("삭제", key="confirm_delete", use_container_width=True):
            delete_todo(int(todo["id"]))
            st.session_state.delete_id = None
            st.rerun()
        if cancel_col.button("취소", key="cancel_delete", use_container_width=True):
            st.session_state.delete_id = None
            st.rerun()

    delete_dialog(current_todo)
