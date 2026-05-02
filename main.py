import os
import json
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv
import vertexai
from vertexai.generative_models import GenerativeModel, GenerationConfig

from models import ArchitectSpec, ProjectState
from engine import next_question, get_missing_fields

load_dotenv()

app = FastAPI()

# Enable CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure Vertex AI
project_id = os.getenv("PROJECT_ID", "codelabs-builds-0326")
location = os.getenv("LOCATION", "us-central1")
vertexai.init(project=project_id, location=location)

model = GenerativeModel("gemini-1.5-flash")

class AnswerRequest(BaseModel):
    spec: ArchitectSpec
    answer: str
    node: str

@app.post("/init")
async def init_project():
    spec = ArchitectSpec()
    question_data = next_question(spec)
    return {
        "spec": spec,
        "question": question_data,
        "missing": get_missing_fields(spec)
    }

@app.post("/answer")
async def process_answer(req: AnswerRequest):
    prompt = f"""
    You are the 'Response Updater' for the Architect system.
    Your job is to take a user's natural language answer and map it into a structured JSON update for a specification.
    
    Current Node: {req.node}
    User Answer: "{req.answer}"
    
    Current Spec Goal: {req.spec.goal}
    
    Return a JSON object that represents the updated fields for this node.
    - If node is GOAL, return {{"goal": "..."}}
    - If node is TYPE, return {{"type_hypothesis": ["..."]}}
    - If node is INPUTS, return {{"inputs": ["...", "..."]}}
    - If node is UI, return {{"ui": ["..."]}}
    - If node is ACTIONS, return {{"behavior": {{"actions": ["verb ...", "verb ..."]}}}}
    - If node is STATE, return {{"state": ["...", "..."]}}
    - If node is VALIDATION, return {{"behavior": {{"validation": ["...", "..."]}}}}
    - If node is API, return {{"behavior": {{"api_calls": ["..."]}}}}
    - If node is RESPONSES, return {{"behavior": {{"responses": {{"success": "...", "failure": "..."}}}}}}
    - If node is OUTPUTS, return {{"outputs": ["..."]}}
    
    Rules:
    1. Only update the fields related to the Current Node.
    2. Be concise. Actions should be verbs.
    3. Return ONLY valid JSON.
    """
    
    try:
        response = model.generate_content(
            prompt, 
            generation_config=GenerationConfig(response_mime_type="application/json")
        )
        update_data = json.loads(response.text)
        
        new_spec_dict = req.spec.dict()
        
        if req.node == "GOAL":
            new_spec_dict["goal"] = update_data.get("goal", req.spec.goal)
        elif req.node == "TYPE":
            new_spec_dict["type_hypothesis"] = update_data.get("type_hypothesis", req.spec.type_hypothesis)
        elif req.node == "INPUTS":
            new_spec_dict["inputs"] = update_data.get("inputs", req.spec.inputs)
        elif req.node == "UI":
            new_spec_dict["ui"] = update_data.get("ui", req.spec.ui)
        elif req.node == "STATE":
            new_spec_dict["state"] = update_data.get("state", req.spec.state)
        elif req.node == "OUTPUTS":
            new_spec_dict["outputs"] = update_data.get("outputs", req.spec.outputs)
        elif req.node in ["ACTIONS", "VALIDATION", "API", "RESPONSES"]:
            behavior_update = update_data.get("behavior", {})
            if "actions" in behavior_update:
                new_spec_dict["behavior"]["actions"] = behavior_update["actions"]
            if "validation" in behavior_update:
                new_spec_dict["behavior"]["validation"] = behavior_update["validation"]
            if "api_calls" in behavior_update:
                new_spec_dict["behavior"]["api_calls"] = behavior_update["api_calls"]
            if "responses" in behavior_update:
                new_spec_dict["behavior"]["responses"] = behavior_update["responses"]

        new_spec = ArchitectSpec(**new_spec_dict)
        question_data = next_question(new_spec)
        
        return {
            "spec": new_spec,
            "question": question_data,
            "missing": get_missing_fields(new_spec)
        }
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
