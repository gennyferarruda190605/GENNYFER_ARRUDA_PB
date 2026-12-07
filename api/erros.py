import logging
import uuid
from fastapi import Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel


log = logging.getLogger('uvicorn.error')


class Erro(BaseModel):
    detail: str 


def erro(descricao: str) -> dict:
    return {'model': Erro, 'description': descricao}


def erro_inesperado(request: Request, excecao: Exception) -> JSONResponse:

    codigo = uuid.uuid4().hex[:8]
    log.error('Erro inesperado [%s] em %s %s: %s: %s',
              codigo, request.method, request.url.path, type(excecao).__name__, excecao)
    return JSONResponse(
        status_code=500,
        content={'detail': f'Erro interno na API (código {codigo})'},
    )
