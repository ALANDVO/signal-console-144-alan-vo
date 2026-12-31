
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field, ConfigDict, validator
from datetime import datetime


class SkillBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    display_name: str = Field(..., min_length=1, max_length=255)
    description: str = Field(..., min_length=1)
    category: str = Field(..., min_length=1, max_length=100)
    version: str = Field(default="1.0.0", min_length=1, max_length=50)
    json_schema: str = Field(
        ..., 
        validation_alias="schema", 
        serialization_alias="schema",
        min_length=1
    )
    is_active: bool = True

    model_config = ConfigDict(populate_by_name=True)

    @validator("json_schema", pre=True)
    @classmethod
    def validate_json_schema(cls, v: str) -> str:
        """Validate that json_schema is valid JSON with the expected structure."""
        import json
        try:
            schema = json.loads(v)
        except (json.JSONDecodeError, ValueError) as e:
            raise ValueError(f"Skill schema is not valid JSON: {e}")
        
        if not isinstance(schema, dict):
            raise ValueError("Skill schema must be a JSON object")
        
        # Validate test_cases structure if present
        test_cases = schema.get("test_cases")
        if test_cases is not None:
            if not isinstance(test_cases, list):
                raise ValueError("Skill schema 'test_cases' must be an array")
            
            for i, tc in enumerate(test_cases):
                if not isinstance(tc, dict):
                    raise ValueError(f"Test case at index {i} must be an object")
                if "input" not in tc:
                    raise ValueError(f"Test case at index {i} must contain 'input' field")
                if "expected_output" not in tc:
                    raise ValueError(f"Test case at index {i} must contain 'expected_output' field")
                if "evaluation_type" not in tc:
                    raise ValueError(f"Test case at index {i} must contain 'evaluation_type' field")
                if tc["evaluation_type"] not in ("exact_match", "regex", "similarity"):
                    raise ValueError(
                        f"Test case at index {i} has invalid evaluation_type: {tc['evaluation_type']}"
                    )
        return v


class SkillCreate(SkillBase):
    pass


class SkillUpdate(BaseModel):
    display_name: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = Field(None, min_length=1)
    category: Optional[str] = Field(None, min_length=1, max_length=100)
    version: Optional[str] = Field(None, min_length=1, max_length=50)
    json_schema: Optional[str] = Field(
        None, 
        validation_alias="schema", 
        serialization_alias="schema",
        min_length=1
    )
    is_active: Optional[bool] = None

    model_config = ConfigDict(populate_by_name=True)


class SkillResponse(SkillBase):
    model_config = ConfigDict(from_attributes=True, populate_by_name=True)

    id: int
    created_at: datetime
    updated_at: datetime


class EvaluationBase(BaseModel):
    model_config = ConfigDict(protected_namespaces=())

    skill_id: int
    model_name: str = Field(..., min_length=1, max_length=255)
    model_version: str = Field(..., min_length=1, max_length=100)
    provider: str = Field(..., min_length=1, max_length=100)
    sample_size: int = Field(default=5, ge=1, le=100)


class EvaluationCreate(EvaluationBase):
    model_config = ConfigDict(protected_namespaces=())

    pass


class EvaluationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True, populate_by_name=True, protected_namespaces=())

    id: int
    skill_id: int
    model_name: str
    model_version: str
    provider: str
    status: str
    score: Optional[float] = None
    confidence_lower: Optional[float] = None
    confidence_upper: Optional[float] = None
    sample_size: int
    passed: Optional[bool] = None
    error_message: Optional[str] = None
    metadata: Optional[str] = Field(None, validation_alias="eval_metadata")
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    created_at: datetime


class DriftReportResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    skill_id: int
    baseline_model: str
    baseline_version: str
    compare_model: str
    compare_version: str
    regression_detected: bool
    effect_size: Optional[float] = None
    p_value: Optional[float] = None
    confidence_level: float
    details: str
    created_at: datetime


class AuditLogResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: Optional[str] = None
    action: str
    resource_type: str
    resource_id: Optional[str] = None
    details: Optional[str] = None
    ip_address: Optional[str] = None
    user_agent: Optional[str] = None
    created_at: datetime


class HealthResponse(BaseModel):
    status: str
    version: str
    environment: str


class PaginatedResponse(BaseModel):
    items: List[Any]
    total: int
    page: int
    page_size: int
    total_pages: int

