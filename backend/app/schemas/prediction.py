from pydantic import BaseModel, ConfigDict, Field


class PredictionRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    season: int = Field(ge=1, le=100)
    race_num: int = Field(ge=1, le=30)
    driver: str = Field(min_length=1, max_length=100)
    team: str = Field(min_length=1, max_length=150)
    driver_experience: int = Field(ge=0)
    career_points: int = Field(ge=0)
    avg_finish: float = Field(gt=0, le=40)
    avg_grid: float = Field(gt=0, le=40)
    team_strength: float = Field(ge=0)
    season_progress: float = Field(ge=0, le=1)


class PredictionResponse(BaseModel):
    prediction: bool
    probability: float = Field(ge=0, le=1)
