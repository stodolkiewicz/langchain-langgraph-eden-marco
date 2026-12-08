import os

from dotenv import load_dotenv
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import OpenAIEmbeddings, ChatOpenAI
from langchain_pinecone import PineconeVectorStore
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough

load_dotenv()

print("initializing components...")

embeddings = OpenAIEmbeddings()
llm = ChatOpenAI(model="gpt-5.5")

vectorstore = PineconeVectorStore(
    index_name=os.environ["INDEX_NAME"],
    embedding=embeddings
)

retriever = vectorstore.as_retriever(search_kwargs={"k": 3})

prompt_template = ChatPromptTemplate.from_template(
    """
    Answer the question based only on the following context:
    
    {context}
    
    Question: {question}
    
    Provide a detailed answer: 
    """
)

def format_docs(docs):
    """Format retrieved documents into a single string"""
    return "\n\n".join(doc.page_content for doc in docs)

def retrieval_chain_without_lcel(query: str):
    """
    Simple retrieval chain without LCEL
    Manually retrieves documents, formats them, and generates a response.

    Limitations:
    - Manual step by step execution
    - No built-in streaming support
    - No async support without additional code
    - Harder to compose with other chains
    - More verbose, error-prone
    """
    # 1. Retrieve relevant documents
    docs = retriever.invoke(query)

    # 2. Format documents into context string
    context = format_docs(docs)

    # 3. Format the prompt
    messages = prompt_template.format_messages(
        context=context, question=query
    )

    # 4. Invoke llm with formatted messages
    response = llm.invoke(messages)

    # 5. return the content
    return response.content

def create_retrieval_chain_with_lcel():
    from operator import itemgetter
    retrieval_chain = (
        RunnablePassthrough.assign(
            context=itemgetter("question") | retriever | format_docs
        )
        | prompt_template
        | llm
        | StrOutputParser()
    )

    return retrieval_chain


if __name__ == "__main__":
    # print("Without LCEL")
    query = "what is pinecone in machine learning"
    # result_without_lcel = retrieval_chain_without_lcel(query)
    #
    # print("\nAnswer: ")
    # print(result_without_lcel)

    chain_with_lcel = create_retrieval_chain_with_lcel()
    result_with_lcel = chain_with_lcel.invoke({"question": query})
    print(result_with_lcel)
