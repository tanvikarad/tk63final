from enum import Enum
from pydantic import (
    BaseModel,
    Field,
    ConfigDict,
    model_validator,
    field_validator
)
from typing import List, Optional
from uuid import UUID
from datetime import datetime


class CalculationType(str, Enum):
    ADDITION = "addition"
    SUBTRACTION = "subtraction"
    MULTIPLICATION = "multiplication"
    DIVISION = "division"


class CalculationBase(BaseModel):
    type: CalculationType = Field(
        ...,
        description="Type of calculation to perform",
        examples=["addition"]
    )
    a: Optional[float] = None
    b: Optional[float] = None
    inputs: Optional[List[float]] = Field(
        None,
        description="List of numeric inputs for the calculation",
        examples=[[10.5, 3, 2]],
        min_length=2
    )

    @field_validator("type", mode="before")
    @classmethod
    def validate_type(cls, v):
       
        aliases = {
            "add": CalculationType.ADDITION.value,
            "sub": CalculationType.SUBTRACTION.value,
            "subtract": CalculationType.SUBTRACTION.value,
            "mul": CalculationType.MULTIPLICATION.value,
            "multiply": CalculationType.MULTIPLICATION.value,
            "div": CalculationType.DIVISION.value,
            "divide": CalculationType.DIVISION.value,
        }
        allowed = {e.value for e in CalculationType}
        if not isinstance(v, str):
            raise ValueError(
                f"Type must be one of: {', '.join(sorted(allowed))}"
            )
        normalized = v.lower()
        normalized = aliases.get(normalized, normalized)
        if normalized not in allowed:
            raise ValueError(
                f"Type must be one of: {', '.join(sorted(allowed))}"
            )
        return normalized

    @field_validator("inputs", mode="before")
    @classmethod
    def check_inputs_is_list(cls, v):

        if v is not None and not isinstance(v, list):
            raise ValueError("Input should be a valid list")
        return v

    @model_validator(mode='after')
    def validate_inputs(self) -> "CalculationBase":

        if self.inputs is None:
            if self.a is None or self.b is None:
                raise ValueError("Provide either inputs or both a and b")
            self.inputs = [self.a, self.b]
        elif len(self.inputs) < 2:
            raise ValueError("At least two numbers are required for calculation")

        if self.a is None:
            self.a = self.inputs[0]
        elif self.a != self.inputs[0]:
            raise ValueError("a must match the first input")
        if self.b is None:
            self.b = self.inputs[1]
        elif self.b != self.inputs[1]:
            raise ValueError("b must match the second input")

        if self.type == CalculationType.DIVISION:
            if any(x == 0 for x in self.inputs[1:]):
                raise ValueError("Cannot divide by zero")
        return self

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "examples": [
                {"type": "addition", "a": 10.5, "b": 3},
                {"type": "division", "inputs": [100, 2]}
            ]
        }
    )


class CalculationCreate(CalculationBase):
    
    user_id: UUID = Field(
        ...,
        description="UUID of the user who owns this calculation",
        examples=["123e4567-e89b-12d3-a456-426614174000"]
    )

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "type": "addition",
                "a": 10.5,
                "b": 3,
                "inputs": [10.5, 3, 2],
                "user_id": "123e4567-e89b-12d3-a456-426614174000"
            }
        }
    )


class CalculationUpdate(BaseModel):
    a: Optional[float] = None
    b: Optional[float] = None
    inputs: Optional[List[float]] = Field(
        None,
        description="Updated list of numeric inputs for the calculation",
        examples=[[42, 7]],
        min_length=2
    )

    @model_validator(mode='after')
    def validate_inputs(self) -> "CalculationUpdate":
        if self.inputs is not None:
            if len(self.inputs) < 2:
                raise ValueError("At least two numbers are required for calculation")
            if self.a is not None and self.a != self.inputs[0]:
                raise ValueError("a must match the first input")
            if self.b is not None and self.b != self.inputs[1]:
                raise ValueError("b must match the second input")
            if self.a is None:
                self.a = self.inputs[0]
            if self.b is None:
                self.b = self.inputs[1]
        elif self.a is not None or self.b is not None:
            if self.a is None or self.b is None:
                raise ValueError("Both a and b are required")
            self.inputs = [self.a, self.b]
        return self

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={"example": {"inputs": [42, 7]}}
    )


class CalculationResponse(CalculationBase):
    
    id: UUID = Field(
        ...,
        description="Unique UUID of the calculation",
        examples=["123e4567-e89b-12d3-a456-426614174999"]
    )
    user_id: UUID = Field(
        ...,
        description="UUID of the user who owns this calculation",
        examples=["123e4567-e89b-12d3-a456-426614174000"]
    )
    created_at: datetime = Field(
        ...,
        description="Time when the calculation was created"
    )
    updated_at: datetime = Field(
        ...,
        description="Time when the calculation was last updated"
    )
    result: float = Field(
        ...,
        description="Result of the calculation",
        examples=[15.5]
    )

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "id": "123e4567-e89b-12d3-a456-426614174999",
                "user_id": "123e4567-e89b-12d3-a456-426614174000",
                "type": "addition",
                "a": 10.5,
                "b": 3,
                "inputs": [10.5, 3, 2],
                "result": 15.5,
                "created_at": "2025-01-01T00:00:00",
                "updated_at": "2025-01-01T00:00:00"
            }
        }
    )


class CalculationRead(CalculationResponse):
    pass
