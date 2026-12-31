"""Streamlit presentation for the Chat Assistant."""

import os

import streamlit as st

from berlin_day_planner.chat_assistant.application.chat_assistant import (
    ChatRequest,
)

def _secret(name):
    """Get an API key from Streamlit secrets or environment variables."""

    try:
        if name in st.secrets:
            return str(st.secrets[name])
    except Exception:
        pass

    return os.environ.get(name)


def _provider_settings(pdict):
    """Display LLM settings and return the selected provider configuration."""

    providers = pdict["llm_providers"]

    with st.sidebar.expander("Chat assistant (LLM settings)"):
        names = list(providers.keys())

        provider = st.selectbox(
            "Provider",
            names,
            index=names.index(pdict["llm_default"]),
            key="llm_provider",
        )

        spec = providers[provider]

        model = st.text_input(
            "Model",
            spec["model"],
            key="llm_model_" + provider,
        )

        base_url = st.text_input(
            "Base URL",
            spec["base_url"],
            key="llm_url_" + provider,
            disabled=not spec.get("editable_url", False),
        )

        api_key = _secret(spec["secret"])

        if api_key:
            st.caption("API key found (" + spec["secret"] + ").")
        else:
            api_key = st.text_input(
                "API key",
                type="password",
                key="llm_key_" + provider,
                help="Or set " + spec["secret"] + " in .streamlit/secrets.toml",
            )

        st.caption(
            "Sent to the provider: your question and the aggregated numbers "
            "of the dashboard."
        )

    return provider, model, base_url, api_key

def _render_history():
    """Display previous chat messages and provide a clear button."""

    if "chat_messages" not in st.session_state:
        st.session_state["chat_messages"] = []

    if st.button("Clear chat"):
        st.session_state["chat_messages"] = []
        st.rerun()

    for message in st.session_state["chat_messages"]:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

def _render_chat_input(
    chat_assistant,
    exploration_result,
    quality_report,
    model,
    pdict,
    day_plan=None,
    disabled=False,
):
    """Accept a question and display the streamed LLM response."""

    question = st.chat_input(
        "Ask something about the places in Berlin...",
        disabled=disabled,
    )

    if not question:
        return

    st.session_state["chat_messages"].append(
        {"role": "user", "content": question}
    )

    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):
        try:
            request = ChatRequest(
                exploration_result=exploration_result,
                quality_report=quality_report,
                history=st.session_state["chat_messages"],
                model=model,
                max_tokens=pdict["llm_max_tokens"],
                max_history=pdict["llm_max_history"],
                day_plan=day_plan,
            )

            result = chat_assistant.execute(request)
            answer = st.write_stream(result.chunks)

        except Exception as exc:
            st.session_state["chat_messages"].pop()
            st.error(
                f"Chat request failed: {type(exc).__name__}: {str(exc)[:300]}"
            )
            return

    if answer:
        st.session_state["chat_messages"].append(
            {"role": "assistant", "content": answer}
        )


def render_chat(
    exploration_result,
    quality_report,
    pdict,
    chat_assistant_factory,
    day_plan=None,
):
    """Render the Chat Assistant interface."""

    st.divider()
    st.subheader("Chat Assistant")

    provider, model, base_url, api_key = _provider_settings(pdict)

    _render_history()

    if not api_key:
        st.info(
            "Enter an API key in the sidebar to start chatting."
        )
        return

    if not model:
        st.warning("Please enter a model name in the sidebar.")
        return

    chat_assistant = chat_assistant_factory(
    api_key=api_key,
    base_url=base_url,
    )

    _render_chat_input(
        chat_assistant=chat_assistant,
        exploration_result=exploration_result,
        quality_report=quality_report,
        model=model,
        pdict=pdict,
        day_plan=day_plan,
    )
