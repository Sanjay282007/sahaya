import os
from functools import lru_cache
from langchain_groq import ChatGroq
from dotenv import load_dotenv

load_dotenv()


@lru_cache(maxsize=1)
def get_primary_llm() -> ChatGroq:
    return ChatGroq(
        model="llama-3.3-70b-versatile",
        temperature=0.4,
        api_key=os.environ["GROQ_API_KEY"],
    )


@lru_cache(maxsize=1)
def get_fallback_llm() -> ChatGroq:
    return ChatGroq(
        model="llama-3.1-8b-instant",
        temperature=0.4,
        api_key=os.environ["GROQ_API_KEY"],
    )


def get_llm(use_fallback: bool = False) -> ChatGroq:
    if use_fallback:
        return get_fallback_llm()
    return get_primary_llm()
