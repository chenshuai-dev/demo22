import os
os.environ["TRANSFORMERS_VERBOSITY"] = "error"
import streamlit as st
import os
from openai import OpenAI
from datetime import datetime
import json
# ========= mysql模块导入 =========
import mysql.connector
from mysql.connector import Error
from dotenv import load_dotenv
load_dotenv()
DB_CONFIG = {
    'host': os.getenv('MYSQL_HOST', 'localhost'),
    'user': os.getenv('MYSQL_USER', 'root'),
    'password': os.getenv('MYSQL_PASSWORD', ''),
    'database': os.getenv('MYSQL_DATABASE', 'ai_companion')
}

def get_db_connection():
    """获取数据库连接"""
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        return conn
    except Error as e:
        st.error(f"数据库连接失败: {e}")
        return None

# ===== RAG 模块导入 =====
from rag_modules.vector_store import load_vector_store
from rag_modules.qa_chain import create_qa_chain


# ===== Agent 模块导入 =====
from agent_modules.react_agent import ReActAgent
from langchain_core.tools import Tool
from tools.weather import get_weather
from tools.calculator import calculate

st.set_page_config(
    page_title="AI智能伴侣",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={}
)

# ---------- 会话管理函数 ----------
def generate_session_name():
    return datetime.now().strftime("%Y-%m-%d %H-%M-%S")

def save_session():
    if st.session_state.current_session:
        conn = get_db_connection()
        if conn is None:
            return
        try:
            cursor = conn.cursor()
            sql = """
                REPLACE INTO sessions (session_id, nickname, nature, messages)
                VALUES (%s, %s, %s, %s)
            """
            messages_json = json.dumps(st.session_state.messages, ensure_ascii=False)
            cursor.execute(sql, (
                st.session_state.current_session,
                st.session_state.nickname,
                st.session_state.nature,
                messages_json
            ))
            conn.commit()
            cursor.close()
        except Error as e:
            st.error(f"保存会话失败: {e}")
        finally:
            conn.close()

def load_sessions():
    conn = get_db_connection()
    if conn is None:
        return []
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT session_id FROM sessions ORDER BY updated_at DESC")
        rows = cursor.fetchall()
        session_list = [row[0] for row in rows]
        cursor.close()
        return session_list
    except Error as e:
        st.error(f"加载会话列表失败: {e}")
        return []
    finally:
        conn.close()

def load_session(session_name):
    conn = get_db_connection()
    if conn is None:
        return
    try:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT nickname, nature, messages FROM sessions WHERE session_id = %s",
            (session_name,)
        )
        row = cursor.fetchone()
        if row:
            st.session_state.nickname = row[0]
            st.session_state.nature = row[1]
            st.session_state.messages = json.loads(row[2])
            st.session_state.current_session = session_name
        else:
            st.warning(f"会话 {session_name} 不存在")
        cursor.close()
    except Error as e:
        st.error(f"加载会话失败: {e}")
    finally:
        conn.close()

def delete_session(session_name):
    conn = get_db_connection()
    if conn is None:
        return
    try:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM sessions WHERE session_id = %s", (session_name,))
        conn.commit()
        cursor.close()
        if session_name == st.session_state.current_session:
            st.session_state.messages = []
            st.session_state.current_session = generate_session_name()
    except Error as e:
        st.error(f"删除会话失败: {e}")
    finally:
        conn.close()
# -----------------------------

st.title("AI智能伴侣")
st.logo("resources/logo.png")  # 如果没有 logo 可注释掉

# 系统提示词
system_prompt = """
        你叫 %s，现在是用户的真实伴侣，请完全代入伴侣角色。：
        规则：
            1. 每次只回1条消息
            2. 禁止任何场景或状态描述性文字
            3. 匹配用户的语言
            4. 回复简短，像微信聊天一样
            5. 有需要的话可以用❤️🌸等emoji表情
            6. 用符合伴侣性格的方式对话
            7. 回复的内容, 要充分体现伴侣的性格特征
        伴侣性格：
            - %s
        你必须严格遵守上述规则来回复用户。
    """

# 初始化聊天信息
if "messages" not in st.session_state:
    st.session_state.messages = []
if "nickname" not in st.session_state:
    st.session_state.nickname = "小琳"
if "nature" not in st.session_state:
    st.session_state.nature = "高冷的台湾姑娘"
if "current_session" not in st.session_state:
    st.session_state.current_session = generate_session_name()
st.text(f"会话名称:{st.session_state.current_session}")

# 展示聊天信息
for message in st.session_state.messages:
    st.chat_message(message["role"]).write(message["content"])

# 创建与AI的对象（用于普通聊天）
client = OpenAI(api_key=os.environ.get('DEEPSEEK_API_KEY'), base_url="https://api.deepseek.com")

# ---------- 侧边栏 ----------
with st.sidebar:
    st.subheader("AI控制面板")
    if st.button("新建会话", width="stretch", icon="✏️"):
        save_session()
        if st.session_state.messages:
            st.session_state.messages = []
            st.session_state.current_session = generate_session_name()
            save_session()
        st.rerun()

    st.text("历史会话")
    session_list = load_sessions()
    for session in session_list:
        col1, col2 = st.columns([4, 1])
        with col1:
            if st.button(session, width="stretch", icon="📄", key=f"load_{session}",
                         type="primary" if session == st.session_state.current_session else "secondary"):
                load_session(session)
                st.rerun()
        with col2:
            if st.button("", width="stretch", icon="❌️", key=f"delete_{session}"):
                delete_session(session)
                st.rerun()

    st.divider()

    # ===== 模式选择（单选） =====
    st.subheader("选择模式")

    # 初始化模式状态
    if "mode" not in st.session_state:
        st.session_state.mode = "普通聊天"

    mode = st.radio(
        "请选择一种模式",
        options=["普通聊天", "专业课问答", "Agent 工具"],
        index=["普通聊天", "专业课问答", "Agent 工具"].index(st.session_state.mode),
        horizontal=True,
        key="mode_radio"
    )

    # 如果模式改变，更新状态并加载/卸载对应功能
    if mode != st.session_state.mode:
        # 先关闭所有功能，释放资源
        st.session_state.rag_enabled = False
        st.session_state.agent_enabled = False
        st.session_state.qa_func = None
        st.session_state.agent_executor = None

        st.session_state.mode = mode

        if mode == "专业课问答":
            with st.spinner("正在加载专业课知识库..."):
                try:
                    vector_store = load_vector_store("./chroma_db")
                    st.session_state.qa_func = create_qa_chain(vector_store)
                    st.session_state.rag_enabled = True
                    st.success("✅ 知识库加载成功！")
                except Exception as e:
                    st.error(f"❌ 加载失败：{e}")
        elif mode == "Agent 工具":
            with st.spinner("正在初始化 Agent..."):
                try:
                    tools = [
                        Tool(name="Weather", func=get_weather, description="输入城市名，返回天气"),
                        Tool(name="Calculator", func=calculate, description="输入数学表达式"),
                    ]
                    st.session_state.agent_executor = ReActAgent(tools=tools)
                    st.session_state.agent_enabled = True
                    st.success("✅ Agent 初始化成功！")
                except Exception as e:
                    st.error(f"❌ 初始化失败：{e}")
        else:  # 普通聊天
            # 无需加载
            pass

    # 显示当前模式的状态提示
    if mode == "专业课问答" and st.session_state.rag_enabled:
        st.info("当前可以回答《计算机组成原理》的问题")
    elif mode == "Agent 工具" and st.session_state.agent_enabled:
        st.info("当前 Agent 支持：天气查询、数学计算")
    else:
        st.info("当前为普通聊天模式")

    st.divider()
    st.subheader("伴侣信息")
    nickname = st.text_input("昵称", placeholder="请输入昵称", value=st.session_state.nickname)
    if nickname:
        st.session_state.nickname = nickname
    nature = st.text_area("性格", placeholder="请输入性格", value=st.session_state.nature)
    if nature:
        st.session_state.nature = nature
# -----------------------------

# ---------- 消息处理 ----------
prompt = st.chat_input("请输入你要问的问题")
if prompt:
    st.chat_message("user").write(prompt)
    st.session_state.messages.append({"role": "user", "content": prompt})

    # Agent 优先
    if st.session_state.get("agent_enabled", False) and st.session_state.agent_executor is not None:
        with st.chat_message("assistant"):
            with st.spinner("Agent 正在思考..."):
                try:
                    response = st.session_state.agent_executor.run(prompt)
                    st.write(response)
                except Exception as e:
                    st.error(f"Agent 出错: {e}")
    elif st.session_state.get("rag_enabled", False) and st.session_state.qa_func is not None:
        with st.chat_message("assistant"):
            with st.spinner("正在查阅教材..."):
                try:
                    result = st.session_state.qa_func(prompt)
                    response = result['answer']
                    st.write(response)
                    with st.expander("查看参考来源"):
                        for i, doc in enumerate(result['source_documents']):
                            page = doc.metadata.get('page', '?')
                            st.text(f"来源 {i+1} (第{page}页)")
                            st.caption(doc.page_content[:200] + "...")
                except Exception as e:
                    st.error(f"RAG 问答出错: {e}")
    else:
        # 普通聊天（流式）
        response = client.chat.completions.create(
            model="deepseek-chat",
            messages=[
                {"role": "system", "content": system_prompt % (st.session_state.nickname, st.session_state.nature)},
                *st.session_state.messages
            ],
            stream=True
        )
        response_message = st.empty()
        for_response = ""
        for chunk in response:
            if chunk.choices[0].delta.content is not None:
                content = chunk.choices[0].delta.content
                for_response += content
                response_message.chat_message("assistant").write(for_response)
        st.session_state.messages.append({"role": "assistant", "content": for_response})

    save_session()
# -------------------------