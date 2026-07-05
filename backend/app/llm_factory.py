import logging
from typing import List

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_groq import ChatGroq
from langchain_openai import ChatOpenAI
from langchain_core.language_models.chat_models import BaseChatModel

from app.config import settings

logger = logging.getLogger(__name__)

def parse_keys(keys_str: str) -> List[str]:
    if not keys_str:
        return []
    return [k.strip() for k in keys_str.split(",") if k.strip()]

def get_keys_for_agent(all_keys_str: str, agent_index: int, total_agents: int = 6) -> str:
    """
    Distributes a master list of keys across agents using round-robin modulo math.
    """
    keys = parse_keys(all_keys_str)
    if not keys: return ""
    
    agent_keys = []
    if len(keys) <= total_agents:
        # If fewer keys than agents, give this agent exactly 1 key (even if it means sharing)
        agent_keys.append(keys[agent_index % len(keys)])
    else:
        # If more keys than agents, deal them out like a deck of cards
        for i in range(len(keys)):
            if i % total_agents == agent_index:
                agent_keys.append(keys[i])
                
    return ",".join(agent_keys)

def _build_multi_provider_fallbacks(agent_name: str, fallback_order_str: str, 
                                    gemini_keys_str: str, groq_keys_str: str, openrouter_keys_str: str, 
                                    temperature: float = 0):
    
    order = parse_keys(fallback_order_str)
    llms = []
    
    for provider in order:
        provider = provider.lower()
        if provider == "gemini":
            keys = parse_keys(gemini_keys_str)
            for key in keys:
                llms.append(ChatGoogleGenerativeAI(model=settings.gemini_model, api_key=key, temperature=temperature, max_retries=1))
        
        elif provider == "groq":
            keys = parse_keys(groq_keys_str)
            for key in keys:
                llms.append(ChatGroq(model_name=settings.groq_model, api_key=key, temperature=temperature, max_retries=1))
                
        elif provider == "openrouter":
            keys = parse_keys(openrouter_keys_str)
            for key in keys:
                llms.append(ChatOpenAI(
                    model_name=settings.openrouter_model, 
                    api_key=key, 
                    base_url="https://openrouter.ai/api/v1",
                    temperature=temperature,
                    max_retries=1
                ))
    
    if not llms:
        logger.warning(f"No valid LLM configuration found for {agent_name}!")
        return ChatGoogleGenerativeAI(model=settings.gemini_model, temperature=temperature)
        
    primary_llm = llms[0]
    if len(llms) > 1:
        fallback_llms = llms[1:]
        logger.info(f"{agent_name} initialized with {len(llms)} chained API keys across multiple providers.")
        return primary_llm.with_fallbacks(fallback_llms)
    
    logger.info(f"{agent_name} initialized with 1 API key.")
    return primary_llm

def get_router_llm():
    return _build_multi_provider_fallbacks(
        "Router", settings.fallback_order_router, 
        get_keys_for_agent(settings.all_gemini_keys, 0),
        get_keys_for_agent(settings.all_groq_keys, 0),
        get_keys_for_agent(settings.all_openrouter_keys, 0)
    )

def get_appointment_llm():
    return _build_multi_provider_fallbacks(
        "Appointment", settings.fallback_order_appointment, 
        get_keys_for_agent(settings.all_gemini_keys, 1),
        get_keys_for_agent(settings.all_groq_keys, 1),
        get_keys_for_agent(settings.all_openrouter_keys, 1)
    )

def get_billing_llm():
    return _build_multi_provider_fallbacks(
        "Billing", settings.fallback_order_billing, 
        get_keys_for_agent(settings.all_gemini_keys, 2),
        get_keys_for_agent(settings.all_groq_keys, 2),
        get_keys_for_agent(settings.all_openrouter_keys, 2)
    )

def get_pharmacy_llm():
    return _build_multi_provider_fallbacks(
        "Pharmacy", settings.fallback_order_pharmacy, 
        get_keys_for_agent(settings.all_gemini_keys, 3),
        get_keys_for_agent(settings.all_groq_keys, 3),
        get_keys_for_agent(settings.all_openrouter_keys, 3)
    )

def get_faq_llm():
    return _build_multi_provider_fallbacks(
        "FAQ", settings.fallback_order_faq, 
        get_keys_for_agent(settings.all_gemini_keys, 4),
        get_keys_for_agent(settings.all_groq_keys, 4),
        get_keys_for_agent(settings.all_openrouter_keys, 4)
    )

def get_escalation_llm():
    return _build_multi_provider_fallbacks(
        "Escalation", settings.fallback_order_escalation, 
        get_keys_for_agent(settings.all_gemini_keys, 5),
        get_keys_for_agent(settings.all_groq_keys, 5),
        get_keys_for_agent(settings.all_openrouter_keys, 5)
    )
