from pydantic import BaseModel


class ModelInfo(BaseModel):
    name: str
    size: int


class ModelsResponse(BaseModel):
    models: list[ModelInfo]
    default_model: str
