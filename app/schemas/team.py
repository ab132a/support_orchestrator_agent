from pydantic import BaseModel


class TeamRead(BaseModel):
    id: int
    name: str
    description: str
    skills: list[str]
    business_hours: str

    model_config = {"from_attributes": True}
