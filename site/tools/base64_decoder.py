import streamlit as st

from helpers.dashboard_codec import decode_dashboard


st.subheader("Base64 Decoder")
st.caption("Decode a copied dashboard or base64 JSON. v2 is the default; v0 legacy definitions remain supported.")

version = st.selectbox("Dashboard definition", ["v2 (default, v0 fallback)", "v0 only"])
encoded = st.text_area("Encoded String", height=200, placeholder="Paste base64-encoded string or Observe dashboard here...")
decode_clicked = st.button("Decode", type="primary", icon=":material/lock_open:")

if decode_clicked and encoded.strip():
    try:
        decoded, name, detected, mismatch = decode_dashboard(encoded, "v0" if version == "v0 only" else "v2")
        st.session_state["decoded_output"] = decoded
        st.session_state["decoded_name"] = name
        st.session_state["decoded_version"] = detected
        st.session_state["decoded_name_mismatch"] = mismatch
        st.session_state["decode_error"] = None
    except (ValueError, TypeError) as error:
        st.session_state["decode_error"] = str(error)
        st.session_state["decoded_output"] = None
elif decode_clicked:
    st.warning("Paste a base64-encoded dashboard first.")

if st.session_state.get("decode_error"):
    st.error(f"Failed to decode: {st.session_state['decode_error']}")

if st.session_state.get("decoded_output"):
    st.caption(f"Dashboard: {st.session_state['decoded_name'] or '(unnamed)'} · Definition: {st.session_state['decoded_version']}")
    if st.session_state.get("decoded_name_mismatch"):
        st.warning("The wrapper title differs from the dashboard name in JSON; showing the JSON name.")
    st.code(st.session_state["decoded_output"], language="json")