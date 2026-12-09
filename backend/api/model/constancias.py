from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


# #130: lo que se muestra de una constancia sin el archivo. El archivo se pide aparte, con su ruta.
class ConstanciaResumen(BaseModel):
    subida_en: datetime
    motivo_rechazo: str | None = None  # el ADMIN pidió otra: el usuario ve este motivo

    @classmethod
    def desde(cls, resumen: tuple[datetime, str | None] | None) -> "ConstanciaResumen | None":
        if resumen is None:
            return None
        subida_en, motivo = resumen
        return cls(subida_en=subida_en, motivo_rechazo=motivo)


class PedirOtraRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")
    motivo: str = Field(max_length=300)
