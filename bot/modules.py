from langgraph.graph import StateGraph,START,END
from pydantic import Field
from typing import TypedDict, Annotated
from langgraph.graph.message import add_messages
from langchain_core.messages import BaseMessage,HumanMessage
from langchain_groq import ChatGroq
from langgraph.checkpoint.memory import InMemorySaver
from dotenv import load_dotenv

load_dotenv()

llm = ChatGroq(
    model="deepseek-r1-distill-llama-70b",
    temperature=0,
    max_tokens=None,
    reasoning_format="parsed",
    timeout=None,
    max_retries=2,
)

class chatbotState(TypedDict):
    messages : Annotated[list[BaseMessage],add_messages]

def chat_node(state:chatbotState):
    message = state['messages']
    res = llm.invoke(message)
    return {'messages':[res]}


graph = StateGraph(chatbotState)

graph.add_node('chat_node',chat_node)

graph.add_edge(START,'chat_node')
graph.add_edge('chat_node',END)

inmemorysaver = InMemorySaver()

chatbot = graph.compile(checkpointer=inmemorysaver)

# while True:
#     user_message = input('Enter message:\n')
#     if user_message == 'a':
#         break
#     print(f'User : {user_message}\n')
#     print(f"AI : {chatbot.invoke({'messages':[HumanMessage(content=user_message)]})}")
    