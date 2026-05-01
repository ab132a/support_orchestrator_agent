from dataclasses import dataclass


@dataclass
class Team:
    id: int
    name: str
    description: str
    skills: list[str]
    business_hours: str
