from pydantic import BaseModel


class KBArticleRead(BaseModel):
    id: int
    title: str
    category: str
    keywords: str
    solution: str
    linked_team: str
    source: str

    model_config = {"from_attributes": True}
