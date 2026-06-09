"""
简化版RAG智能问答系统 - 演示模式
使用模拟数据展示完整的交互流程
"""

import os
import time
import streamlit as st

# 页面配置
st.set_page_config(
    page_title="RAG智能问答系统",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 模拟知识库数据
SIMULATED_DOCUMENTS = [
    {
        "title": "自然语言处理技术概述.pdf",
        "content": "自然语言处理（Natural Language Processing，简称NLP）是人工智能的重要分支，它研究如何让计算机理解、解释和生成人类语言。NLP结合了计算机科学、语言学和机器学习等多个领域的知识，旨在实现人与计算机之间的自然语言交互。"
    },
    {
        "title": "NLP核心技术.pdf",
        "content": "词向量（Word Embedding）是NLP中的核心技术，它将词语转换为低维稠密向量，能够捕捉词语之间的语义关系。常用的词向量模型包括Word2Vec、GloVe和BERT等。这些模型通过大规模语料库训练，能够学习到词语的上下文信息。"
    },
    {
        "title": "Transformer架构详解.pdf",
        "content": "Transformer是一种基于自注意力机制的深度学习架构，由Google在2017年提出。它采用编码器-解码器结构，通过多头注意力机制并行处理输入序列，大大提升了序列建模的效率和性能。Transformer是当前NLP领域最主流的架构。"
    },
    {
        "title": "BERT模型介绍.pdf",
        "content": "BERT（Bidirectional Encoder Representations from Transformers）是Google在2018年提出的预训练模型。它采用双向Transformer架构，通过掩码语言模型（MLM）和下一句预测（NSP）任务进行预训练，能够学习到深层的语言表示。BERT在多种NLP任务上取得了突破性进展。"
    },
    {
        "title": "NLP应用场景.pdf",
        "content": "自然语言处理技术广泛应用于多个领域，包括机器翻译、文本分类、情感分析、问答系统、语音识别、信息抽取等。随着深度学习技术的发展，NLP在智能客服、智能搜索、内容推荐等实际场景中发挥着越来越重要的作用。"
    }
]

# 模拟问答对
SIMULATED_QA = {
    "什么是自然语言处理？": {
        "answer": "自然语言处理（Natural Language Processing，简称NLP）是人工智能的重要分支，它研究如何让计算机理解、解释和生成人类语言。NLP结合了计算机科学、语言学和机器学习等多个领域的知识，旨在实现人与计算机之间的自然语言交互。",
        "sources": ["自然语言处理技术概述.pdf"]
    },
    "NLP有哪些主要应用？": {
        "answer": "自然语言处理技术广泛应用于多个领域，包括机器翻译、文本分类、情感分析、问答系统、语音识别、信息抽取等。随着深度学习技术的发展，NLP在智能客服、智能搜索、内容推荐等实际场景中发挥着越来越重要的作用。",
        "sources": ["NLP应用场景.pdf"]
    },
    "什么是词向量？": {
        "answer": "词向量（Word Embedding）是NLP中的核心技术，它将词语转换为低维稠密向量，能够捕捉词语之间的语义关系。常用的词向量模型包括Word2Vec、GloVe和BERT等。这些模型通过大规模语料库训练，能够学习到词语的上下文信息。",
        "sources": ["NLP核心技术.pdf"]
    },
    "什么是Transformer模型？": {
        "answer": "Transformer是一种基于自注意力机制的深度学习架构，由Google在2017年提出。它采用编码器-解码器结构，通过多头注意力机制并行处理输入序列，大大提升了序列建模的效率和性能。Transformer是当前NLP领域最主流的架构。",
        "sources": ["Transformer架构详解.pdf"]
    },
    "BERT模型的特点是什么？": {
        "answer": "BERT（Bidirectional Encoder Representations from Transformers）是Google在2018年提出的预训练模型。它采用双向Transformer架构，通过掩码语言模型（MLM）和下一句预测（NSP）任务进行预训练，能够学习到深层的语言表示。BERT在多种NLP任务上取得了突破性进展。",
        "sources": ["BERT模型介绍.pdf"]
    },
    "今天天气怎么样？": {
        "answer": "文档中未找到相关答案。",
        "sources": []
    },
    "如何制作红烧肉？": {
        "answer": "文档中未找到相关答案。",
        "sources": []
    }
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
            st.metric("文本块数量", len(SIMULATED_DOCUMENTS) * 5)
        else:
            st.warning("⚠️ 知识库未初始化")
            st.info("请点击下方按钮构建知识库")
        
        st.markdown("---")
        st.markdown("### 🔧 操作")
        
        if st.button("🔨 构建知识库", type="primary"):
            st.session_state.kb_initialized = True
            st.session_state.document_count = len(SIMULATED_DOCUMENTS)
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
    
    # 问题输入框
    with st.form("qa_form"):
        question = st.text_input(
            "输入您的问题",
            placeholder="例如：什么是自然语言处理？",
            key="question_input"
        )
        submitted = st.form_submit_button("🔍 提问", type="primary")
    
    if submitted and question.strip():
        process_question(question.strip())
    
    # 显示最新回答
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

def _normalize_question(q: str) -> str:
    """标准化问题，去除标点符号"""
    import re
    # 去除常见标点符号和空白字符
    return re.sub(r'[?。！？，,、]', '', q).strip()

def process_question(question: str):
    """处理用户提问"""
    with st.spinner("正在检索相关文档并生成回答..."):
        # 模拟检索和回答
        time.sleep(1)
        
        # 查找匹配的问答
        answer_data = SIMULATED_QA.get(question, None)
        
        if answer_data:
            answer = answer_data["answer"]
            sources = answer_data["sources"]
        else:
            # 如果没有精确匹配，尝试模糊匹配（去除标点后比较）
            normalized_question = _normalize_question(question)
            answer_data = None
            for key in SIMULATED_QA.keys():
                if _normalize_question(key) == normalized_question:
                    answer_data = SIMULATED_QA[key]
                    break
            
            if answer_data:
                answer = answer_data["answer"]
                sources = answer_data["sources"]
            else:
                # 尝试关键词匹配
                answer = "文档中未找到相关答案。"
                sources = []
        
        # 记录对话历史
        st.session_state.chat_history.append({
            "question": question,
            "answer": answer,
            "sources": sources,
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
            st.metric("文档总数", len(SIMULATED_DOCUMENTS))
        with col2:
            st.metric("文本块总数", len(SIMULATED_DOCUMENTS) * 5)
        
        st.markdown("#### 文档列表")
        for doc in SIMULATED_DOCUMENTS:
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
        st.info("已加载5份自然语言处理相关文档：")
        for i, doc in enumerate(SIMULATED_DOCUMENTS, 1):
            st.text(f"{i}. {doc['title']}")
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