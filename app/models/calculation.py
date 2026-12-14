
from datetime import datetime
import uuid
from typing import List, Optional
from sqlalchemy import Column, String, DateTime, ForeignKey, JSON, Float
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship, declared_attr
from app.database import Base

#abstract base class for all calculation types, providing common attributes and methods
class AbstractCalculation:

    @declared_attr
    def __tablename__(cls):
        return 'calculations'

    @declared_attr
    def id(cls):
        return Column(
            UUID(as_uuid=True),
            primary_key=True,
            default=uuid.uuid4,
            nullable=False
        )

    @declared_attr
    def user_id(cls):
        return Column(
            UUID(as_uuid=True),
            ForeignKey('users.id', ondelete='CASCADE'),
            nullable=False,
            index=True
        )

    @declared_attr
    def type(cls):
        return Column(
            String(50),
            nullable=False,
            index=True
        )

    @declared_attr
    def a(cls):
        return Column(Float, nullable=True)

    @declared_attr
    def b(cls):
        return Column(Float, nullable=True)

    @declared_attr
    def inputs(cls):
        return Column(
            JSON,
            nullable=False
        )

    @declared_attr
    def result(cls):
        return Column(
            Float,
            nullable=True
        )

    @declared_attr
    def created_at(cls):
        return Column(
            DateTime,
            default=datetime.utcnow,
            nullable=False
        )

    @declared_attr
    def updated_at(cls):
        return Column(
            DateTime,
            default=datetime.utcnow,
            onupdate=datetime.utcnow,
            nullable=False
        )

    @declared_attr
    def user(cls):
        return relationship("User", back_populates="calculations")

    #classmethod to create a new calculation instance based on the type and inputs

    @classmethod
    def create(
        cls,
        calculation_type: str,
        user_id: uuid.UUID,
        inputs: Optional[List[float]] = None,
        *,
        a: Optional[float] = None,
        b: Optional[float] = None,
    ) -> "Calculation":

        if inputs is None:
            if a is None or b is None:
                raise ValueError("Provide either inputs or both a and b")
            inputs = [a, b]
        elif a is not None or b is not None:
            if a is None or b is None:
                raise ValueError("Both a and b are required")
            if len(inputs) < 2 or inputs[0] != a or inputs[1] != b:
                raise ValueError("a and b must match the first two inputs")

        calculation_aliases = {
            "add": "addition",
            "addition": "addition",
            "sub": "subtraction",
            "subtract": "subtraction",
            "subtraction": "subtraction",
            "mul": "multiplication",
            "multiply": "multiplication",
            "multiplication": "multiplication",
            "div": "division",
            "divide": "division",
            "division": "division",
        }
        normalized_type = calculation_type.lower()
        normalized_type = calculation_aliases.get(
            normalized_type,
            normalized_type,
        )
        calculation_classes = {
            'addition': Addition,
            'subtraction': Subtraction,
            'multiplication': Multiplication,
            'division': Division,
        }
        calculation_class = calculation_classes.get(normalized_type)
        if not calculation_class:
            raise ValueError(
                f"Unsupported calculation type: {calculation_type}"
            )
        calculation = calculation_class(user_id=user_id, inputs=inputs)
        calculation.result = calculation.get_result()
        return calculation

    def get_result(self) -> float:
        
        raise NotImplementedError(
            "Subclasses must implement get_result() method"
        )

    def __repr__(self):
        return f"<Calculation(type={self.type}, inputs={self.inputs})>"

#Concrete Calculation class that inherits from both Base and AbstractCalculation
class Calculation(Base, AbstractCalculation):
    __mapper_args__ = {
        "polymorphic_on": "type",
        "polymorphic_identity": "calculation",
    }

    def __init__(self, **kwargs):
        inputs = kwargs.get("inputs")
        if inputs is None and ("a" in kwargs or "b" in kwargs):
            if kwargs.get("a") is None or kwargs.get("b") is None:
                raise ValueError("Both a and b are required")
            kwargs["inputs"] = [kwargs["a"], kwargs["b"]]
        elif isinstance(inputs, (list, tuple)):
            inputs = list(inputs)
            kwargs["inputs"] = inputs
            if inputs:
                if "a" in kwargs and kwargs["a"] != inputs[0]:
                    raise ValueError("a must match the first input")
                kwargs.setdefault("a", inputs[0])
            if len(inputs) > 1:
                if "b" in kwargs and kwargs["b"] != inputs[1]:
                    raise ValueError("b must match the second input")
                kwargs.setdefault("b", inputs[1])
        super().__init__(**kwargs)


class Addition(Calculation):
    
    __mapper_args__ = {"polymorphic_identity": "addition"}

    def get_result(self) -> float:
        
        if not isinstance(self.inputs, list):
            raise ValueError("Inputs must be a list of numbers.")
        if len(self.inputs) < 2:
            raise ValueError(
                "Inputs must be a list with at least two numbers."
            )
        return sum(self.inputs)


class Subtraction(Calculation):
    
    __mapper_args__ = {"polymorphic_identity": "subtraction"}

    def get_result(self) -> float:
        
        if not isinstance(self.inputs, list):
            raise ValueError("Inputs must be a list of numbers.")
        if len(self.inputs) < 2:
            raise ValueError(
                "Inputs must be a list with at least two numbers."
            )
        result = self.inputs[0]
        for value in self.inputs[1:]:
            result -= value
        return result


class Multiplication(Calculation):

    __mapper_args__ = {"polymorphic_identity": "multiplication"}

    def get_result(self) -> float:
        
        if not isinstance(self.inputs, list):
            raise ValueError("Inputs must be a list of numbers.")
        if len(self.inputs) < 2:
            raise ValueError(
                "Inputs must be a list with at least two numbers."
            )
        result = 1
        for value in self.inputs:
            result *= value
        return result


class Division(Calculation):
    
    __mapper_args__ = {"polymorphic_identity": "division"}

    def get_result(self) -> float:
        
        if not isinstance(self.inputs, list):
            raise ValueError("Inputs must be a list of numbers.")
        if len(self.inputs) < 2:
            raise ValueError(
                "Inputs must be a list with at least two numbers."
            )
        result = self.inputs[0]
        for value in self.inputs[1:]:
            if value == 0:
                raise ValueError("Cannot divide by zero.")
            result /= value
        return result
