from uuid import uuid4

import pytest

from app.models.calculation import (
    Addition,
    Calculation,
    Division,
    Multiplication,
    Subtraction,
)


@pytest.mark.parametrize(
    ("operation", "expected_type", "expected_result"),
    [
        ("Add", Addition, 9),
        ("Sub", Subtraction, 3),
        ("Multiply", Multiplication, 18),
        ("Divide", Division, 2),
    ],
)
def test_factory_creates_binary_calculation(
    operation, expected_type, expected_result
):
    calculation = Calculation.create(
        operation,
        uuid4(),
        a=6,
        b=3,
    )

    assert isinstance(calculation, expected_type)
    assert calculation.a == 6
    assert calculation.b == 3
    assert calculation.inputs == [6, 3]
    assert calculation.result == expected_result


def test_factory_rejects_binary_division_by_zero():
    with pytest.raises(ValueError, match="Cannot divide by zero"):
        Calculation.create("Divide", uuid4(), a=6, b=0)


def test_factory_requires_both_binary_operands():
    with pytest.raises(ValueError, match="both a and b"):
        Calculation.create("Add", uuid4(), a=6)


def test_summarize_operand_counts_returns_total_and_average():
    summary = Calculation.summarize_operand_counts([2, 3, 4])

    assert summary == {
        "total_calculations": 3,
        "average_operands": 3.0,
    }


def test_summarize_operand_counts_handles_no_calculations():
    summary = Calculation.summarize_operand_counts([])

    assert summary == {
        "total_calculations": 0,
        "average_operands": 0.0,
    }
