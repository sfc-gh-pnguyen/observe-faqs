import io

import requests
import streamlit as st
import yaml


def list_datasets(customer_id: str, domain: str, token: str) -> list[dict]:
    host = f"{customer_id}.{domain}.observeinc.com" if domain else f"{customer_id}.observeinc.com"
    headers = {"Authorization": f"Bearer {customer_id} {token}"}
    datasets = []
    offset = 0
    while True:
        response = requests.get(
            f"https://{host}/v1/datasets",
            params={"limit": 100, "offset": offset},
            headers=headers,
            timeout=30,
        )
        response.raise_for_status()
        page = response.json()["datasets"]
        datasets.extend(page)
        if len(page) < 100:
            break
        offset += len(page)
    return datasets


def dataset_to_dict(dataset: dict) -> dict:
    fields = (
        "id", "label", "description", "kind", "icon", "definitionType", "source",
        "lastUpdateSource", "fieldList", "labelField", "primaryKey", "candidateKeys",
        "foreignKeys", "relatedKeys", "groupingKey", "correlationTags", "interfaces",
        "contentType", "accelerationType", "accelerationInfo", "createdAt", "updatedAt",
    )
    return {key: dataset[key] for key in fields if dataset.get(key) is not None}


def build_combined_yaml(datasets: list[dict]) -> tuple[str, int]:
    records = [dataset_to_dict(dataset) for dataset in datasets if not dataset.get("managedBy")]
    output = io.StringIO()
    yaml.safe_dump_all(records, output, allow_unicode=True, default_flow_style=False, sort_keys=False)
    return output.getvalue(), len(records)


st.subheader("Export Dataset Details")
st.caption("Exports documented dataset metadata via `GET /v1/datasets` (paginated). "
           "The public REST response does not include dataset OPAL, so this is not a full definition backup.")

with st.form("dataset_details_form"):
    col1, col2, col3 = st.columns([1, 0.5, 2])
    with col1:
        customer_id = st.text_input("Customer ID", placeholder="1234567890")
    with col2:
        domain = st.text_input("Domain (optional)", placeholder="abc")
    with col3:
        token = st.text_input("Bearer Token", placeholder="Paste Observe token here", type="password")
    submitted = st.form_submit_button("Fetch Dataset Details", type="primary")

if submitted:
    if not customer_id or not token:
        st.error("Customer ID and Bearer Token are required.")
    else:
        with st.spinner("Fetching datasets…"):
            try:
                datasets = list_datasets(customer_id.strip(), domain.strip(), token.strip())
                yaml_str, count = build_combined_yaml(datasets)
                st.session_state["dataset_details_yaml"] = yaml_str
                st.session_state["dataset_details_count"] = count
                st.session_state["dataset_details_error"] = None
            except requests.HTTPError as error:
                st.session_state["dataset_details_yaml"] = None
                st.session_state["dataset_details_error"] = f"HTTP {error.response.status_code}: {error.response.text}"
            except Exception as error:
                st.session_state["dataset_details_yaml"] = None
                st.session_state["dataset_details_error"] = str(error)

if st.session_state.get("dataset_details_error"):
    st.error(st.session_state["dataset_details_error"])

if st.session_state.get("dataset_details_yaml") is not None:
    yaml_str = st.session_state["dataset_details_yaml"]
    count = st.session_state["dataset_details_count"]
    st.download_button("Download YAML", yaml_str, file_name="observe_datasets.yaml", mime="text/yaml")
    st.caption(f"{count} dataset{'s' if count != 1 else ''}")
    st.code(yaml_str, language="yaml")