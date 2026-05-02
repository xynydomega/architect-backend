from models import ArchitectSpec, ProjectState

def next_question(spec: ArchitectSpec) -> dict:
    """
    Deterministic decision tree for the next question based on the priority order.
    Returns a dict with 'node', 'question', and 'chips'.
    """
    if not spec.goal:
        return {
            "node": "GOAL",
            "question": "What are you trying to build?",
            "chips": ["Login System", "Task Manager", "E-commerce Page"]
        }

    if not spec.type_hypothesis:
        return {
            "node": "TYPE",
            "question": f"Got it. Is '{spec.goal}' a screen, a specific feature, or a full system?",
            "chips": ["Screen", "Feature", "Full System"]
        }

    if not spec.inputs:
        return {
            "node": "INPUTS",
            "question": f"For this {spec.type_hypothesis[0].lower()}, what data does the user provide?",
            "chips": ["Email + Password", "Text search", "User Profile Info"]
        }

    if not spec.ui:
        return {
            "node": "UI",
            "question": "How should users interact with this? (e.g., Form, Chat, Single Button)",
            "chips": ["Form", "Chat style", "Multi-step wizard"]
        }

    if not spec.behavior.actions:
        return {
            "node": "ACTIONS",
            "question": "When the user interacts with the UI, what should happen step-by-step?",
            "chips": ["Validate -> Submit", "Search -> Display", "Click -> Redirect"]
        }

    if not spec.state:
        return {
            "node": "STATE",
            "question": "What states can this system be in during execution?",
            "chips": ["idle, loading, success, error", "active, paused, finished"]
        }

    if not spec.behavior.validation:
        return {
            "node": "VALIDATION",
            "question": "What must be checked before the system proceeds?",
            "chips": ["Required fields", "Format (Email/Phone)", "Permissions"]
        }

    if not spec.behavior.api_calls:
        return {
            "node": "API",
            "question": "Does this need to communicate with a server? If yes, how?",
            "chips": ["REST API", "GraphQL", "No server needed"]
        }

    if not spec.behavior.responses:
        return {
            "node": "RESPONSES",
            "question": "What should happen on success and failure?",
            "chips": ["Show Toast", "Redirect", "Alert Message"]
        }

    if not spec.outputs:
        return {
            "node": "OUTPUTS",
            "question": "What is the final result the system produces?",
            "chips": ["Auth Token", "Data Record", "Confirmation Screen"]
        }

    return {"node": "COMPLETE", "question": "The specification is complete!", "chips": []}

def get_missing_fields(spec: ArchitectSpec) -> list:
    missing = []
    if not spec.goal: missing.append("goal")
    if not spec.type_hypothesis: missing.append("type_hypothesis")
    if not spec.inputs: missing.append("inputs")
    if not spec.ui: missing.append("ui")
    if not spec.behavior.actions: missing.append("actions")
    if not spec.state: missing.append("state")
    if not spec.behavior.validation: missing.append("validation")
    if not spec.behavior.api_calls: missing.append("api_calls")
    if not spec.behavior.responses: missing.append("responses")
    if not spec.outputs: missing.append("outputs")
    return missing
