from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

import streamlit as st

from chat import run_model_tool_loop, load_tool_declarations, write_transcript
from env_loader import load_lab_env
from providers import make_provider
from tools import to_openai_tools
from versioning import artifact_version_dict, build_artifact_version

ROOT = Path(__file__).parent
load_lab_env(ROOT)

st.set_page_config(page_title="Research Agent", layout="wide")

st.title("🔬 Day 04 Research Agent")

# Sidebar: version & provider config
with st.sidebar:
    st.header("Config")
    version = st.text_input("Version", value="v1", help="Artifact version label (v0, v1, v2, v3)")
    provider_name = st.selectbox("Provider", ["openrouter", "openai", "anthropic", "gemini"], index=0)
    model = st.text_input("Model", value="openai/gpt-4o-mini", help="Model name for the provider")
    max_tool_rounds = st.slider("Max tool rounds", 1, 10, 4)

    system_prompt_path = ROOT / "artifacts" / "system_prompt.md"
    tools_path = ROOT / "artifacts" / "tools.yaml"

    st.divider()
    st.caption("Artifacts")
    st.code(f"prompt: {system_prompt_path.name}\ntools: {tools_path.name}")

    st.divider()
    st.caption("Version Comparison")
    compare_versions = st.multiselect(
        "Select versions to compare",
        ["v0", "v1", "v2", "v3"],
        default=["v0", "v1"],
        help="Run the same prompt across multiple versions to see improvement",
    )

# Init session state
if "messages" not in st.session_state:
    st.session_state.messages = []
if "transcript_log" not in st.session_state:
    st.session_state.transcript_log = []
if "comparison_results" not in st.session_state:
    st.session_state.comparison_results = {}

# Display chat history
for msg in st.session_state.messages:
    role = msg["role"]
    with st.chat_message(role):
        st.markdown(msg["content"])
        if msg.get("tool_events"):
            with st.expander(f"🔧 Tool trace ({len(msg['tool_events'])} events)"):
                for evt in msg["tool_events"]:
                    tool = evt.get("tool", "unknown")
                    args = evt.get("args", {})
                    result = evt.get("result", {})
                    error = result.get("error") if isinstance(result, dict) else None
                    st.json({"tool": tool, "args": args, "error": error, "result": result})

# Version comparison section
if compare_versions:
    st.divider()
    st.subheader("📊 Version Comparison")
    if st.button("Run comparison for selected versions"):
        prompt = st.session_state.messages[-1]["content"] if st.session_state.messages else None
        if not prompt:
            st.warning("Please send a message first before running comparison.")
        else:
            system_prompt = system_prompt_path.read_text(encoding="utf-8")
            tool_declarations = load_tool_declarations(tools_path)
            openai_tools = to_openai_tools(tool_declarations)

            for ver in compare_versions:
                with st.spinner(f"Running {ver}..."):
                    provider = make_provider(provider_name)
                    result = run_model_tool_loop(
                        provider=provider,
                        messages=[{"role": "system", "content": system_prompt}, {"role": "user", "content": prompt}],
                        tools=openai_tools,
                        model=model,
                        max_tool_rounds=max_tool_rounds,
                    )
                    st.session_state.comparison_results[ver] = result

            # Display comparison
            cols = st.columns(len(compare_versions))
            for idx, ver in enumerate(compare_versions):
                with cols[idx]:
                    res = st.session_state.comparison_results.get(ver)
                    if res:
                        st.markdown(f"### {ver}")
                        st.markdown(f"**Status:** {res.get('status', 'N/A')}")
                        st.markdown(f"**Response:** {res.get('assistant_text', '')[:500]}")
                        rounds = res.get("rounds", [])
                        st.markdown(f"**Rounds:** {len(rounds)}")
                        for rnd in rounds:
                            calls = rnd.get("tool_calls", [])
                            for call in calls:
                                st.markdown(f"- `{call.get('name')}`({json.dumps(call.get('args'), ensure_ascii=False)})")
                            errors = [e for e in rnd.get("tool_results", []) if e.get("result", {}).get("error")]
                            if errors:
                                st.markdown(f"  ⚠️ {len(errors)} error(s)")

# Chat input
if prompt := st.chat_input("Ask a research question..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # Load artifacts
    system_prompt = system_prompt_path.read_text(encoding="utf-8")
    tool_declarations = load_tool_declarations(tools_path)
    openai_tools = to_openai_tools(tool_declarations)
    provider = make_provider(provider_name)

    # Run agent loop
    with st.spinner("Agent is thinking..."):
        result = run_model_tool_loop(
            provider=provider,
            messages=[{"role": "system", "content": system_prompt}, {"role": "user", "content": prompt}],
            tools=openai_tools,
            model=model,
            max_tool_rounds=max_tool_rounds,
        )

    # Display assistant response
    with st.chat_message("assistant"):
        st.markdown(result.get("assistant_text", ""))

        # Show rounds detail
        rounds = result.get("rounds", [])
        if rounds:
            with st.expander(f"📋 Rounds ({len(rounds)})"):
                for rnd in rounds:
                    st.write(f"**Round {rnd.get('round')}**")
                    st.json({"tool_calls": rnd.get("tool_calls"), "tool_results": rnd.get("tool_results")})

    # Show tool events
    tool_events = result.get("tool_events", [])
    if tool_events:
        with st.expander(f"🔧 Tool events ({len(tool_events)})"):
            for evt in tool_events:
                st.json(evt)

    # Save message to history
    st.session_state.messages.append({
        "role": "assistant",
        "content": result.get("assistant_text", ""),
        "tool_events": tool_events,
        "rounds": rounds,
    })

    # Save transcript
    artifact_version = build_artifact_version(version, system_prompt_path, tools_path)
    transcript = {
        "transcript_id": f"{version}_{provider_name}_{datetime.now().strftime('%Y%m%dT%H%M%S')}",
        **artifact_version_dict(artifact_version),
        "provider": provider_name,
        "model": model,
        "prompt": prompt,
        "result": result,
        "rounds": rounds,
        "tool_events": tool_events,
    }
    transcripts_dir = ROOT / "transcripts"
    transcripts_dir.mkdir(parents=True, exist_ok=True)
    ts_path = transcripts_dir / f"{version}_{provider_name}_{datetime.now().strftime('%Y%m%dT%H%M%S')}.transcript.json"
    write_transcript(ts_path, transcript)
    st.session_state.transcript_log.append(str(ts_path))

    # Display artifact version and transcript info
    st.divider()
    st.caption(f"Artifact version: {artifact_version.get('artifact_version', 'N/A')} | Prompt hash: {artifact_version.get('prompt_hash', 'N/A')[:16]}... | Tools hash: {artifact_version.get('tools_hash', 'N/A')[:16]}...")
    st.caption(f"Transcript saved to `{ts_path.name}`")

    st.success("Done!")