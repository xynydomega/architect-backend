from pydantic import BaseModel, Field
from typing import List, Dict, Optional

class Behavior(BaseModel):
    validation: List[str] = Field(default_factory=list)
    actions: List[str] = Field(default_factory=list)
    api_calls: List[str] = Field(default_factory=list)
    responses: Dict[str, str] = Field(default_factory=dict)

class ArchitectSpec(BaseModel):
    goal: str = ""
    type_hypothesis: List[str] = Field(default_factory=list)
    inputs: List[str] = Field(default_factory=list)
    outputs: List[str] = Field(default_factory=list)
    ui: List[str] = Field(default_factory=list)
    state: List[str] = Field(default_factory=list)
    behavior: Behavior = Field(default_factory=Behavior)

class ProjectState(BaseModel):
    current_spec: ArchitectSpec = Field(default_factory=ArchitectSpec)
    missing_fields: List[str] = Field(default_factory=list)
    user_intent_trace: List[str] = Field(default_factory=list)
