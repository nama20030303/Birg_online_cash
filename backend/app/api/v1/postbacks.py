"""Safe failure until postback accounting is implemented and independently audited."""
from fastapi import APIRouter, HTTPException
router = APIRouter(prefix='/postbacks', tags=['postbacks'])
@router.api_route('/offerwallapi', methods=['GET', 'POST'])
def offerwallapi_postback():
    raise HTTPException(503, 'Postback accounting is not implemented; no rewards were credited')
