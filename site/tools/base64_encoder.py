import streamlit as st

from helpers.dashboard_codec import encode_dashboard


st.subheader("Base64 Encoder")
st.caption("Encode dashboard JSON for Observe. v2 is the default; v0 legacy definitions remain supported.")

version = st.selectbox("Dashboard definition", ["v2 (default, v0 fallback)", "v0 only"])
raw = st.text_area("Dashboard JSON", height=300, placeholder="Paste a v2 dashboard resource or v0 dashboard JSON here...")
fallback_name = st.text_input("Dashboard name (only if JSON has no name)", placeholder="Required for bare v2 definitions")
encode_clicked = st.button("Encode", type="primary", icon=":material/lock:")

if encode_clicked and raw.strip():
    try:
        result, name, detected = encode_dashboard(raw, "v0" if version == "v0 only" else "v2", fallback_name)
        st.session_state["encoded_output"] = result
        st.session_state["encoded_name"] = name
        st.session_state["encoded_version"] = detected
        st.session_state["encode_error"] = None
    except (ValueError, TypeError) as error:
        st.session_state["encode_error"] = str(error)
        st.session_state["encoded_output"] = None
elif encode_clicked:
    st.warning("Paste dashboard JSON to encode first.")

if st.session_state.get("encode_error"):
    st.error(f"Failed to encode: {st.session_state['encode_error']}")

if st.session_state.get("encoded_output"):
    st.caption(f"Dashboard: {st.session_state['encoded_name']} · Definition: {st.session_state['encoded_version']}")
    st.code(st.session_state["encoded_output"], language="text")