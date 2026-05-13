from pydantic import BaseModel


class ChatbotRequest(BaseModel):
    message: str

    class Config:
        json_schema_extra = {
            "example": {"message": "3andi fuite fel cuisine"}
        }


class ChatbotResponse(BaseModel):
    message: str
    profession: str
    urgency: str
    detectedLanguage: str

    class Config:
        json_schema_extra = {
            "example": {
                "message": "Ydhher 3andek mochkel fi l'eau, lazem t3ayet plombier. Sakker robinet l'eau principal taht el sink bech teviter les dégâts. Attention, b3ed kol les appareils électriques 3la zone mte3 l'eau !",
                "profession": "Plumber",
                "urgency": "HIGH",
                "detectedLanguage": "Tunisian Arabizi"
            }
        }