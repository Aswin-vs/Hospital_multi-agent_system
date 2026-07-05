import random
from langchain_google_genai import ChatGoogleGenerativeAI
from app.config import settings
import logging

logger = logging.getLogger(__name__)

def _build_fallback_llms(model_name: str, temperature: float = 0):
    """
    Builds a list of Gemini LLMs using the primary key and the fallback key list.
    If multiple keys are provided, it chains them using Langchain's with_fallbacks().
    """
    keys = []
    
    # 1. Add the primary key if it exists
    if settings.google_api_key:
        keys.append(settings.google_api_key.strip())
        
    # 2. Add any additional keys from the list
    if settings.google_api_key_list:
        extra_keys = [k.strip() for k in settings.google_api_key_list.split(",") if k.strip()]
        keys.extend(extra_keys)
        
    # Deduplicate keys to avoid redundant instances
    unique_keys = list(dict.fromkeys(keys))
    
    if not unique_keys:
        logger.warning("No Google API keys found in environment variables!")
        return ChatGoogleGenerativeAI(model=model_name, temperature=temperature)
        
    # Create an LLM instance for each key
    llms = [
        ChatGoogleGenerativeAI(
            model=model_name, 
            temperature=temperature, 
            api_key=key,
            max_retries=1 # Fail fast so it falls back to the next key quickly
        )
        for key in unique_keys
    ]
    
    # If we only have 1 key, just return it
    if len(llms) == 1:
        return llms[0]
        
    # If we have multiple keys, we randomly shuffle them so all keys share the load equally
    # (Otherwise the first key would always get hit until it breaks)
    random.shuffle(llms)
    
    # Use Langchain's brilliant .with_fallbacks()
    # If llms[0] hits a 429 RESOURCE_EXHAUSTED, it immediately routes to llms[1], and so on!
    primary_llm = llms[0]
    fallback_llms = llms[1:]
    
    logger.info(f"Initialized LLM with {len(unique_keys)} keys for load balancing/fallbacks.")
    return primary_llm.with_fallbacks(fallback_llms)

def get_agent_llm():
    return _build_fallback_llms(settings.gemini_model_agent, temperature=0)

def get_router_llm():
    return _build_fallback_llms(settings.gemini_model_router, temperature=0)
