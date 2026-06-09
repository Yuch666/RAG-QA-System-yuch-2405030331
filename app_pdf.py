"""
RAG智能问答系统 - 基于真实PDF文档内容
"""

import os
import time
import re
import streamlit as st
from pypdf import PdfReader

# 页面配置
st.set_page_config(
    page_title="RAG智能问答系统",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded"
)

def extract_pdf_content(pdf_path):
    """提取PDF文件内容"""
    try:
        reader = PdfReader(pdf_path)
        text = ""
        for page in reader.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n\n"
        return text.strip()
    except Exception as e:
        print(f"提取PDF内容失败 {pdf_path}: {e}")
        return ""

def load_all_pdfs():
    """加载所有PDF文档"""
    pdf_files = [f for f in os.listdir('.') if f.endswith('.pdf')]
    documents = []
    
    for pdf_file in pdf_files:
        content = extract_pdf_content(pdf_file)
        if content:
            documents.append({
                "title": pdf_file,
                "content": content
            })
    return documents

# 加载PDF文档
PDF_DOCUMENTS = load_all_pdfs()

def build_knowledge_base(documents):
    """构建知识库索引"""
    knowledge_base = []
    
    for doc in documents:
        content = doc["content"]
        # 按段落分割
        paragraphs = re.split(r'\n\n+', content)
        for para in paragraphs:
            para = para.strip()
            if len(para) > 50:
                knowledge_base.append({
                    "text": para,
                    "source": doc["title"]
                })
    return knowledge_base

KNOWLEDGE_BASE = build_knowledge_base(PDF_DOCUMENTS)

def search_knowledge(query, top_k=3):
    """搜索知识库，返回最相关的内容（支持中文）"""
    query = query.lower().strip()
    results = []
    
    if not query:
        return []
    
    for item in KNOWLEDGE_BASE:
        text_lower = item["text"].lower()
        # 计算匹配得分
        score = 0
        
        # 方法1: 检查整个查询是否在文本中
        if query in text_lower:
            score += 10
        
        # 方法2: 使用滑动窗口匹配连续字符（处理中文）
        query_chars = list(query)
        text_chars = list(text_lower)
        match_count = 0
        
        for i in range(len(text_chars) - len(query_chars) + 1):
            if text_chars[i:i+len(query_chars)] == query_chars:
                match_count += 1
        
        if match_count > 0:
            score += match_count * 5
        
        # 方法3: 统计查询字符在文本中的出现次数
        for char in query_chars:
            if char in text_lower:
                score += 1
        
        if score > 0:
            results.append({
                "score": score,
                "text": item["text"],
                "source": item["source"]
            })
    
    # 按得分排序
    results.sort(key=lambda x: x["score"], reverse=True)
    return results[:top_k]

def generate_answer(query):
    """生成回答"""
    results = search_knowledge(query)
    
    if not results:
        return {
            "answer": "文档中未找到相关答案。",
            "sources": []
        }
    
    # 构建回答
    answer_parts = []
    sources = set()
    
    for result in results:
        answer_parts.append(result["text"])
        sources.add(result["source"])
    
    # 合并回答（取前两个最相关的段落）
    final_answer = "\n\n".join([r["text"] for r in results[:2]])
    
    return {
        "answer": final_answer,
        "sources": list(sources)
    }

# 自定义CSS样式
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        color: #1E88E5;
        text-align: center;
        margin-bottom: 1rem;
    }
    .chat-message {
        padding: 1rem;
        border-radius: 0.5rem;
        margin-bottom: 0.5rem;
    }
    .user-message {
        background-color: #E3F2FD;
        border-left: 4px solid #1E88E5;
    }
    .assistant-message {
        background-color: #F5F5F5;
        border-left: 4px solid #757575;
    }
    .source-box {
        padding: 0.5rem;
        background-color: #FFF8E1;
        border-radius: 0.3rem;
        font-size: 0.9rem;
        margin-top: 0.5rem;
    }
</style>
""", unsafe_allow_html=True)

def init_session_state():
    """初始化会话状态"""
    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []
    if "kb_initialized" not in st.session_state:
        st.session_state.kb_initialized = False
    if "document_count" not in st.session_state:
        st.session_state.document_count = 0

def sidebar_section():
    """侧边栏区域"""
    with st.sidebar:
        st.markdown("### 📋 系统配置")
        st.markdown("---")
        
        st.markdown("---")
        st.markdown("### 📊 知识库状态")
        if st.session_state.kb_initialized:
            st.success("✅ 知识库已初始化")
            st.metric("文档数量", st.session_state.document_count)
            st.metric("文本块数量", len(KNOWLEDGE_BASE))
        else:
            st.warning("⚠️ 知识库未初始化")
            st.info("请点击下方按钮构建知识库")
        
        st.markdown("---")
        st.markdown("### 🔧 操作")
        
        if st.button("🔨 构建知识库", type="primary"):
            st.session_state.kb_initialized = True
            st.session_state.document_count = len(PDF_DOCUMENTS)
            st.success("✅ 知识库构建成功！")
            time.sleep(1)
            st.rerun()
        
        if st.button("🗑️ 清空对话历史", type="secondary"):
            st.session_state.chat_history = []
            st.success("对话历史已清空")
            time.sleep(1)
            st.rerun()
        
        st.markdown("---")
        st.markdown("### 📖 使用说明")
        st.markdown("""
1. 点击"构建知识库"
2. 在问答区输入问题
3. 查看回答和来源文档
        """)

def qa_interaction_section():
    """问答交互区域"""
    st.markdown("### 💬 问答交互")
    
    if not st.session_state.kb_initialized:
        st.warning("⚠️ 请先构建知识库")
        return
    
    with st.form("qa_form"):
        question = st.text_input(
            "输入您的问题",
            placeholder="例如：什么是自然语言处理？",
            key="question_input"
        )
        submitted = st.form_submit_button("🔍 提问", type="primary")
    
    if submitted and question.strip():
        process_question(question.strip())
    
    if st.session_state.chat_history:
        latest = st.session_state.chat_history[-1]
        st.markdown("#### 本次回答")
        st.markdown(f"""
<div class="chat-message user-message">
    <strong>👤 用户 ({latest.get('timestamp', '')}):</strong><br>
    {latest['question']}
</div>
        """, unsafe_allow_html=True)
        st.markdown(f"""
<div class="chat-message assistant-message">
    <strong>🤖 系统:</strong><br>
    {latest['answer']}
</div>
        """, unsafe_allow_html=True)
        if latest.get("sources"):
            with st.expander("📚 参考来源"):
                for i, source in enumerate(latest["sources"]):
                    st.markdown(f"""
<div class="source-box">
    <strong>[{i+1}] {source}</strong>
</div>
                    """, unsafe_allow_html=True)

def process_question(question: str):
    """处理用户提问"""
    with st.spinner("正在检索相关文档并生成回答..."):
        time.sleep(1)
        
        result = generate_answer(question)
        
        st.session_state.chat_history.append({
            "question": question,
            "answer": result["answer"],
            "sources": result["sources"],
            "timestamp": time.strftime("%H:%M:%S")
        })
        
        st.success("回答生成完毕！")

def chat_history_section():
    """对话历史展示区域"""
    st.markdown("### 📜 对话历史")
    
    if not st.session_state.chat_history:
        st.info("暂无对话记录")
        return
    
    for item in reversed(st.session_state.chat_history):
        st.markdown(f"""
<div class="chat-message user-message">
    <strong>👤 用户 ({item.get('timestamp', '')}):</strong><br>
    {item['question']}
</div>
        """, unsafe_allow_html=True)
        st.markdown(f"""
<div class="chat-message assistant-message">
    <strong>🤖 系统:</strong><br>
    {item['answer']}
</div>
        """, unsafe_allow_html=True)
        if item.get("sources"):
            with st.expander("📚 参考来源"):
                for source in item["sources"]:
                    st.markdown(f"<div class='source-box'>{source}</div>", unsafe_allow_html=True)
        st.markdown("---")

def knowledge_base_status_section():
    """知识库状态展示区域"""
    st.markdown("### 📊 知识库详情")
    
    if st.session_state.kb_initialized:
        col1, col2 = st.columns(2)
        with col1:
            st.metric("文档总数", len(PDF_DOCUMENTS))
        with col2:
            st.metric("文本块总数", len(KNOWLEDGE_BASE))
        
        st.markdown("#### 文档列表")
        for doc in PDF_DOCUMENTS:
            st.text(f"📄 {doc['title']}")
    else:
        st.info("知识库尚未初始化")

def main():
    """主函数"""
    init_session_state()
    
    st.markdown("<h1 class='main-header'>📚 RAG智能问答系统</h1>", unsafe_allow_html=True)
    st.markdown("<p style='text-align: center; color: #757575;'>基于本地知识库的检索增强生成问答系统</p>", unsafe_allow_html=True)
    
    sidebar_section()
    
    st.markdown("---")
    
    tab1, tab2, tab3 = st.tabs(["📁 文档管理", "💬 问答交互", "📊 知识库状态"])
    
    with tab1:
        st.markdown("### 📁 文档管理")
        if PDF_DOCUMENTS:
            st.info(f"已加载 {len(PDF_DOCUMENTS)} 份自然语言处理相关文档：")
            for i, doc in enumerate(PDF_DOCUMENTS, 1):
                st.text(f"{i}. {doc['title']}")
        else:
            st.warning("未找到PDF文档")
        if not st.session_state.kb_initialized:
            st.warning("请在侧边栏点击'构建知识库'按钮")
    
    with tab2:
        qa_interaction_section()
        st.markdown("---")
        chat_history_section()
    
    with tab3:
        knowledge_base_status_section()

if __name__ == "__main__":
    main()