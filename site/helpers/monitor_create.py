import copy
import json


WRITABLE_FIELDS = (
    "name", "description", "disabled", "ruleKind", "definition", "actionRules",
    "aiTriagingMode", "aiSreTriggerLevels", "aiSreMaxInvestigationsPerMonitor",
    "aiSreInvestigationWindowSeconds",
)


def strip_nulls(obj):
    if isinstance(obj, list):
        return [strip_nulls(value) for value in obj]
    if isinstance(obj, dict):
        return {key: strip_nulls(value) for key, value in obj.items() if value is not None}
    return obj


def transform_for_create(data: dict) -> dict:
    if data.get("ruleKind") == "Composite":
        raise ValueError("Composite monitors cannot be recreated with POST /v1/monitors.")
    for rule in data.get("actionRules") or []:
        webhook = ((rule.get("definition") or {}).get("webhook") or {})
        headers = webhook.get("headers") or []
        entries = headers.values() if isinstance(headers, dict) else headers
        if any(isinstance(header, dict) and header.get("redact") for header in entries):
            raise ValueError("Redacted webhook headers require their original values before recreation.")

    body = strip_nulls(copy.deepcopy({key: data[key] for key in WRITABLE_FIELDS if key in data}))
    body["name"] = (body.get("name") or "") + " (auto-generated)"
    if "definition" in body:
        definition = body["definition"]
        definition.pop("layout", None)
        query = definition.get("inputQuery")
        if query:
            query.pop("layout", None)
            for stage in query.get("stages") or []:
                stage.pop("layout", None)
                if isinstance(stage.get("input"), list):
                    stage["input"] = stage["input"][0] if stage["input"] else None
                if isinstance(stage.get("input"), dict):
                    stage["input"].pop("datasetPath", None)
                    stage["input"].pop("stageId", None)
    if "actionRules" in body:
        cleaned_rules = []
        for rule in body["actionRules"]:
            cleaned = {}
            if "definition" in rule:
                definition = rule["definition"]
                definition.pop("actionId", None)
                if not definition.get("name") and definition.get("type"):
                    action_type = definition["type"]
                    if action_type == "Email":
                        addresses = (definition.get("email") or {}).get("addresses") or []
                        definition["name"] = f"Email {addresses[0] if addresses else 'action'}"
                    elif action_type == "Webhook":
                        definition["name"] = "Webhook action"
                    else:
                        definition["name"] = f"{action_type} action"
                cleaned["definition"] = definition
            elif "actionId" in rule:
                cleaned["actionId"] = rule["actionId"]
            for key in ("levels", "conditions", "sendEndNotifications", "sendRemindersInterval"):
                if key in rule:
                    cleaned[key] = rule[key]
            cleaned_rules.append(cleaned)
        body["actionRules"] = cleaned_rules
    return body


def monitor_health(data: dict) -> str:
    return data.get("health") or ("Disabled" if data.get("disabled") else "Unknown")


def create_warning(data: dict) -> str | None:
    try:
        transform_for_create(data)
    except ValueError as error:
        return str(error)
    return None


def build_curl(data: dict, host: str, customer_id: str) -> str:
    body_json = json.dumps(transform_for_create(data), indent=2).replace("'", "'\\''")
    return (
        f"curl https://{host}/v1/monitors \\\n"
        "  --request POST \\\n"
        "  --header 'Content-Type: application/json' \\\n"
        f'  --header "Authorization: Bearer {customer_id} $OBSERVE_TOKEN" \\\n'
        f"  --data '{body_json}'"
    )


def build_powershell(data: dict, host: str, customer_id: str) -> str:
    body_json = json.dumps(transform_for_create(data), indent=2).replace("`", "``").replace("'", "''")
    return (
        "Invoke-RestMethod `\n"
        f"  -Uri 'https://{host}/v1/monitors' `\n"
        "  -Method Post `\n"
        "  -Headers @{\n"
        "    'Content-Type' = 'application/json'\n"
        f'    "Authorization" = "Bearer {customer_id} $env:OBSERVE_TOKEN"\n'
        "  } `\n"
        f"  -Body '{body_json}'"
    )