from typing import Literal
from pydantic import BaseModel, Field, ValidationError


listening_table = [
    (39, 9.0), (37, 8.5), (35, 8.0), (32, 7.5), (30, 7.0),
    (26, 6.5), (23, 6.0), (18, 5.5), (16, 5.0), (13, 4.5),
    (10, 4.0), (8, 3.5), (6, 3.0), (4, 2.5), (2, 2.0),
    (1, 1.0), (0, 0.0)
]

reading_table = [
    (39, 9.0), (37, 8.5), (35, 8.0), (33, 7.5), (30, 7.0),
    (27, 6.5), (23, 6.0), (19, 5.5), (15, 5.0), (13, 4.5),
    (10, 4.0), (8, 3.5), (6, 3.0), (4, 2.5), (2, 2.0),
    (1, 1.0), (0, 0.0)
]

tables = {"Listening": listening_table, "Reading": reading_table}


class TestAnswer(BaseModel):
    section: Literal["Listening", "Reading"]
    correct: int = Field(ge=0, le=40)


class Scores(BaseModel):
    listening: float = Field(ge=0, le=9, multiple_of=0.5)
    reading: float = Field(ge=0, le=9, multiple_of=0.5)
    writing: float = Field(ge=0, le=9, multiple_of=0.5)
    speaking: float = Field(ge=0, le=9, multiple_of=0.5)


def get_band(answer):
    table = tables[answer.section]
    for need, band in table:
        if answer.correct >= need:
            return band


def get_overall(scores):
    average = (scores.listening + scores.reading + scores.writing + scores.speaking) / 4
    whole = int(average)
    rest = average - whole

    if rest < 0.25:
        return float(whole)
    elif rest < 0.75:
        return whole + 0.5
    else:
        return float(whole + 1)


def get_weakest(scores):
    results = scores.model_dump()
    return min(results.items(), key=lambda x: x[1])