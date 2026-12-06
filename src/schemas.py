from enum import Enum
from pydantic import BaseModel, ConfigDict, Field, field_validator


# Categorias permitidas para clasificar los tickets
class TicketCategory(str, Enum):
    BILLING = "billing"
    TECHNICAL = "technical"
    ACCOUNT = "account"
    OTHER = "other"


CATEGORIES = [category.value for category in TicketCategory]


# Prioridades permitidas para las acciones recomendadas
class ActionPriority(str, Enum):
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


# Modelo que representa cada accion recomendada
class ActionSchema(BaseModel):

    model_config = ConfigDict(extra="forbid")

    action: str = Field(
        min_length=1,
        description="Description of the recommended action"
    )

    priority: ActionPriority = Field(
        description="Priority level of the action"
    )


# Modelo principal de respuesta del sistema
class TriageResponse(BaseModel):

    model_config = ConfigDict(extra="forbid")

    answer: str = Field(
        min_length=1,
        description="Response explaining the ticket analysis"
    )

    confidence: float = Field(
        ge=0,
        le=1,
        description="Confidence score between 0 and 1"
    )

    category: TicketCategory = Field(
    description="Ticket category"
    )

    actions: list[ActionSchema] = Field(
        description="Recommended actions for the ticket"
    )

    
