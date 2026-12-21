
from datetime import datetime
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

FiniteFloat = Annotated[float, Field(strict=True, allow_inf_nan=False)]


class Quantity(BaseModel):
    model_config = ConfigDict(extra="forbid")

    value: FiniteFloat
    unit: str = Field(min_length=1)


class Stream(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str = Field(min_length=1)  # stream identifier
    mass_flow: Quantity  # total mass flowrate (e.g. value in kg/s)
    composition: dict[str, FiniteFloat] | None = None  # species name -> mass fraction (0..1)


class MixerInputs(BaseModel):
    model_config = ConfigDict(extra="forbid")

    streams: list[Stream] = Field(min_length=1)  # inlet streams to mix


class Task(BaseModel):
    model_config = ConfigDict(extra="forbid")

    task_id: str = Field(min_length=1)  # unique task identifier
    task_type: Literal["mixer"]  # problem/tool category
    description: str = Field(min_length=1)  # problem statement
    inputs: MixerInputs  # validated mixer input streams
    expected_output_unit: str | None = Field(default=None, min_length=1)  # target output flow unit


class ToolCall(BaseModel):
    model_config = ConfigDict(extra="forbid")

    call_id: str = Field(min_length=1)  # unique tool invocation identifier
    tool_name: str = Field(min_length=1)  # registered tool name (e.g. "mixer")
    tool_version: str = Field(min_length=1)  # version of tool implementation called
    arguments: MixerInputs  # validated tool input payload


class ToolResult(BaseModel):
    model_config = ConfigDict(extra="forbid")

    status: Literal["ok", "error"]  # execution outcome
    outputs: dict[str, Quantity] = Field(default_factory=dict)  # solved quantities by output name
    residuals: dict[str, FiniteFloat] = Field(default_factory=dict)  # balance/solver residuals by check name
    assumptions: list[str] = Field(default_factory=list)  # modeling assumptions applied
    error_type: str | None = Field(default=None, min_length=1)  # structured error class on failure
    error_message: str | None = Field(default=None, min_length=1)  # failure detail on error

    @model_validator(mode="after")
    def check_error_fields(self) -> "ToolResult":
        if self.status == "error" and (self.error_type is None or self.error_message is None):
            raise ValueError("error_type and error_message are required when status == 'error'")
        if self.status == "ok" and (self.error_type is not None or self.error_message is not None):
            raise ValueError("error_type and error_message must be None when status == 'ok'")
        return self


class ValidationReport(BaseModel):
    model_config = ConfigDict(extra="forbid")

    passed: bool  # overall physical and unit validation outcome
    constraints_checked: list[str] = Field(default_factory=list)  # checks evaluated
    warnings: list[str] = Field(default_factory=list)  # non-fatal issues or tolerance notes
    errors: list[str] = Field(default_factory=list)  # blocking physical or schema violations


class EvaluationResult(BaseModel):
    model_config = ConfigDict(extra="forbid")

    passed: bool  # overall benchmark evaluation outcome
    metrics: dict[str, FiniteFloat] = Field(default_factory=dict)  # numeric evaluation scores (e.g. relative_error)
    failure_category: str | None = Field(default=None, min_length=1)  # failure taxonomy label when failed
    notes: str | None = Field(default=None, min_length=1)  # optional evaluator commentary


class RunRecord(BaseModel):
    model_config = ConfigDict(extra="forbid")

    run_id: str = Field(min_length=1)  # unique run identifier
    timestamp: datetime  # execution timestamp (UTC ISO-8601)
    task_id: str = Field(min_length=1)  # identifier of executed task
    task_hash: str = Field(pattern=r"^[0-9a-f]{64}$")  # SHA-256 hex digest of canonical task JSON
    tool_call: ToolCall  # validated tool invocation record
    tool_result: ToolResult  # solver outputs, residuals, and status
    validation_report: ValidationReport  # physical and unit validation result
    runtime_ms: FiniteFloat = Field(ge=0.0)  # wall-clock runtime in milliseconds
    python_version: str = Field(min_length=1)  # Python runtime version
    package_versions: dict[str, str] = Field(default_factory=dict)  # package name -> version mapping
